from io import BytesIO
import logging
import os
from pathlib import Path
import tempfile
import uuid

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError

from app.config import settings

logger = logging.getLogger(__name__)

_FORMAT_TO_EXT: dict[str, str] = {
    "JPEG": "jpg",
    "PNG": "png",
    "WEBP": "webp",
}

_FORMAT_TO_MIME: dict[str, str] = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}

THUMBNAIL_SIZE = (600, 800)
THUMBNAIL_QUALITY = 86
ORIGINAL_MAX_SIDE = 1600
ORIGINAL_QUALITY = 90
AVATAR_SIZE = (320, 320)
AVATAR_QUALITY = 86
AVATAR_MAX_UPLOAD_SIZE_MB = 5


def resolve_media_url(path_or_url: str | None) -> str | None:
    """Resolve a stored relative media path or external Blob URL into a public URL."""
    if not path_or_url:
        return None
    cleaned = path_or_url.strip()
    if not cleaned:
        return None
    if cleaned.startswith(("http://", "https://", "/storage/")):
        return cleaned
    stripped = cleaned.lstrip("/")
    if not stripped:
        return None
    return f"/storage/{stripped}"


def _get_blob_token() -> str:
    return (
        (settings.BLOB_READ_WRITE_TOKEN or "").strip()
        or os.environ.get("BLOB_READ_WRITE_TOKEN", "").strip()
    )


def _put_blob(pathname: str, data: bytes, content_type: str) -> str:
    from vercel.blob import sync as vercel_blob

    token = _get_blob_token()
    prev_token = os.environ.get("BLOB_READ_WRITE_TOKEN")
    pushed = False
    if token and prev_token != token:
        os.environ["BLOB_READ_WRITE_TOKEN"] = token
        pushed = True
    try:
        result = vercel_blob.put_blob(
            pathname,
            data,
            access="public",
            content_type=content_type,
        )
        return result.url
    finally:
        if pushed:
            if prev_token is None:
                os.environ.pop("BLOB_READ_WRITE_TOKEN", None)
            else:
                os.environ["BLOB_READ_WRITE_TOKEN"] = prev_token


def _delete_blob_safe(url: str) -> None:
    token = _get_blob_token()
    if not token:
        return
    prev_token = os.environ.get("BLOB_READ_WRITE_TOKEN")
    pushed = False
    if prev_token != token:
        os.environ["BLOB_READ_WRITE_TOKEN"] = token
        pushed = True
    try:
        from vercel.blob import sync as vercel_blob

        vercel_blob.delete_blob(url)
    except Exception as exc:
        logger.warning("Failed to delete Vercel Blob asset %s: %s", url, exc)
    finally:
        if pushed:
            if prev_token is None:
                os.environ.pop("BLOB_READ_WRITE_TOKEN", None)
            else:
                os.environ["BLOB_READ_WRITE_TOKEN"] = prev_token


def ensure_storage_dirs() -> Path:
    """Ensure storage root and item/thumbnail/avatar directories exist."""
    root = settings.storage_path
    try:
        (root / "items" / "thumbnails").mkdir(parents=True, exist_ok=True)
        (root / "avatars").mkdir(parents=True, exist_ok=True)
        return root
    except OSError as exc:
        fallback = Path(tempfile.gettempdir()) / "kockers_storage"
        logger.warning(
            "Storage directory %s is not writable (%s); falling back to %s",
            root,
            exc,
            fallback,
        )
        try:
            (fallback / "items" / "thumbnails").mkdir(parents=True, exist_ok=True)
            (fallback / "avatars").mkdir(parents=True, exist_ok=True)
        except OSError as fallback_exc:
            logger.warning(
                "Fallback storage directory %s is unavailable: %s",
                fallback,
                fallback_exc,
            )
        return fallback


def _to_rgb(img: Image.Image) -> Image.Image:
    """Normalize EXIF orientation and convert image to RGB safely."""
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA") or (
        img.mode == "P" and "transparency" in img.info
    ):
        rgba = img.convert("RGBA")
        background = Image.new("RGB", rgba.size, (24, 24, 27))
        background.paste(rgba, mask=rgba.split()[3])
        return background
    if img.mode != "RGB":
        return img.convert("RGB")
    return img


async def _read_upload_bytes(upload: UploadFile, max_mb: int) -> bytes:
    """Stream-read an uploaded file with a hard byte limit."""
    max_bytes = max_mb * 1024 * 1024
    chunk_size = 256 * 1024
    buffer = bytearray()
    while True:
        chunk = await upload.read(chunk_size)
        if not chunk:
            break
        buffer.extend(chunk)
        if len(buffer) > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"Image exceeds maximum upload size of {max_mb} MB",
            )
    return bytes(buffer)


def _validate_and_decode_rgb(data: bytes, max_mb: int) -> tuple[str, Image.Image]:
    """Validate uploaded image bytes, protect against bombs, and return (format, RGB image)."""
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty")

    max_bytes = max_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Image exceeds maximum upload size of {max_mb} MB",
        )

    try:
        with Image.open(BytesIO(data)) as verify_img:
            fmt = verify_img.format
            if fmt not in _FORMAT_TO_EXT:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported image format. Allowed: JPEG, PNG, WEBP",
                )
            verify_img.verify()

        with Image.open(BytesIO(data)) as img:
            img.load()
            rgb_img = _to_rgb(img)
    except HTTPException:
        raise
    except Image.DecompressionBombError as exc:
        raise HTTPException(
            status_code=413, detail="Image resolution exceeds safe processing limits"
        ) from exc
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        logger.warning("Invalid image file upload (%s): %s", type(exc).__name__, exc)
        raise HTTPException(status_code=400, detail="Invalid image file") from exc

    return fmt, rgb_img


def _process_and_store_bytes(data: bytes) -> tuple[str, str]:
    """Validate image bytes, save optimized WebP original (<=1600px) and 600x800 WebP thumbnail."""
    _, rgb_img = _validate_and_decode_rgb(data, settings.MAX_UPLOAD_SIZE_MB)

    # Optimize original: cap max side at 1600px and encode as high-quality WebP
    orig_img = rgb_img.copy()
    orig_img.thumbnail((ORIGINAL_MAX_SIDE, ORIGINAL_MAX_SIDE), Image.Resampling.LANCZOS)
    orig_buf = BytesIO()
    orig_img.save(orig_buf, format="WEBP", quality=ORIGINAL_QUALITY, method=4)
    orig_bytes = orig_buf.getvalue()

    # Crisp 3:4 Retina thumbnail in WebP
    thumb = ImageOps.fit(
        rgb_img, THUMBNAIL_SIZE, method=Image.Resampling.LANCZOS
    )
    thumb_buf = BytesIO()
    thumb.save(thumb_buf, format="WEBP", quality=THUMBNAIL_QUALITY, method=4)
    thumb_bytes = thumb_buf.getvalue()

    file_id = str(uuid.uuid4())
    rel_original = f"items/{file_id}.webp"
    rel_thumb = f"items/thumbnails/{file_id}.webp"

    if _get_blob_token():
        orig_url = _put_blob(rel_original, orig_bytes, content_type="image/webp")
        try:
            thumb_url = _put_blob(rel_thumb, thumb_bytes, content_type="image/webp")
        except Exception:
            _delete_blob_safe(orig_url)
            raise
        return orig_url, thumb_url

    storage_root = ensure_storage_dirs()
    orig_path = storage_root / rel_original
    thumb_path = storage_root / rel_thumb

    orig_path.write_bytes(orig_bytes)
    try:
        thumb_path.write_bytes(thumb_bytes)
    except Exception:
        orig_path.unlink(missing_ok=True)
        raise

    return rel_original, rel_thumb


async def save_uploaded_photo(upload: UploadFile) -> tuple[str, str]:
    """Stream-read with size cap, validate, and store an uploaded image + its 400x700 thumbnail."""
    data = await _read_upload_bytes(upload, settings.MAX_UPLOAD_SIZE_MB)
    return _process_and_store_bytes(data)


async def save_avatar_image(upload: UploadFile) -> str:
    """Validate, center-crop to 320x320 RGB JPEG, store in Vercel Blob or local storage, and return public URL."""
    data = await _read_upload_bytes(upload, AVATAR_MAX_UPLOAD_SIZE_MB)
    _, rgb_img = _validate_and_decode_rgb(data, AVATAR_MAX_UPLOAD_SIZE_MB)
    avatar = ImageOps.fit(
        rgb_img, AVATAR_SIZE, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5)
    )

    file_id = str(uuid.uuid4())
    rel_avatar = f"avatars/{file_id}.webp"

    if _get_blob_token():
        avatar_buf = BytesIO()
        avatar.save(avatar_buf, format="WEBP", quality=AVATAR_QUALITY, method=4)
        return _put_blob(rel_avatar, avatar_buf.getvalue(), content_type="image/webp")

    storage_root = ensure_storage_dirs()
    avatar_path = storage_root / rel_avatar
    avatar.save(avatar_path, format="WEBP", quality=AVATAR_QUALITY, method=4)
    return f"/storage/{rel_avatar}"


def delete_avatar_file(avatar_url: str | None) -> None:
    """Safely delete a stored avatar from Vercel Blob or `storage/avatars/`."""
    if not avatar_url:
        return

    if avatar_url.startswith(("http://", "https://")):
        _delete_blob_safe(avatar_url)
        return

    prefix = "/storage/avatars/"
    if not avatar_url.startswith(prefix):
        return

    rel_name = avatar_url[len(prefix) :]
    if not rel_name or "/" in rel_name or "\\" in rel_name:
        return

    avatars_dir = (settings.storage_path / "avatars").resolve()
    candidate = (avatars_dir / rel_name).resolve()
    if candidate == avatars_dir or not candidate.is_relative_to(avatars_dir):
        return

    if candidate.is_file():
        candidate.unlink(missing_ok=True)


def delete_photo_files(
    path: str | None = None, thumbnail_path: str | None = None
) -> None:
    """Remove stored original and thumbnail assets from Vercel Blob or disk if present."""
    storage_root = settings.storage_path.resolve()
    for rel in (path, thumbnail_path):
        if not rel:
            continue
        if rel.startswith(("http://", "https://")):
            _delete_blob_safe(rel)
            continue
        target = (storage_root / rel).resolve()
        if target != storage_root and target.is_relative_to(storage_root):
            target.unlink(missing_ok=True)
