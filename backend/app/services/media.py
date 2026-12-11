from io import BytesIO
from pathlib import Path
import uuid

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError

from app.config import settings

_FORMAT_TO_EXT: dict[str, str] = {
    "JPEG": "jpg",
    "PNG": "png",
    "WEBP": "webp",
}

THUMBNAIL_SIZE = (400, 700)
THUMBNAIL_QUALITY = 85
AVATAR_SIZE = (320, 320)
AVATAR_QUALITY = 88
AVATAR_MAX_UPLOAD_SIZE_MB = 5


def ensure_storage_dirs() -> Path:
    """Ensure storage root and item/thumbnail/avatar directories exist."""
    root = settings.storage_path
    (root / "items" / "thumbnails").mkdir(parents=True, exist_ok=True)
    (root / "avatars").mkdir(parents=True, exist_ok=True)
    return root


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
        raise HTTPException(
            status_code=400, detail=f"Invalid image file: {exc}"
        ) from exc

    return fmt, rgb_img


def _process_and_store_bytes(data: bytes) -> tuple[str, str]:
    """Validate image bytes, save original and 400x700 JPEG thumbnail."""
    fmt, rgb_img = _validate_and_decode_rgb(data, settings.MAX_UPLOAD_SIZE_MB)
    thumb = ImageOps.fit(
        rgb_img, THUMBNAIL_SIZE, method=Image.Resampling.LANCZOS
    )

    storage_root = ensure_storage_dirs()
    file_id = str(uuid.uuid4())
    ext = _FORMAT_TO_EXT[fmt]

    rel_original = f"items/{file_id}.{ext}"
    rel_thumb = f"items/thumbnails/{file_id}.jpg"

    orig_path = storage_root / rel_original
    thumb_path = storage_root / rel_thumb

    orig_path.write_bytes(data)
    try:
        thumb.save(thumb_path, format="JPEG", quality=THUMBNAIL_QUALITY, optimize=True)
    except Exception:
        orig_path.unlink(missing_ok=True)
        raise

    return rel_original, rel_thumb


async def save_uploaded_photo(upload: UploadFile) -> tuple[str, str]:
    """Stream-read with size cap, validate, and store an uploaded image + its 400x700 thumbnail."""
    data = await _read_upload_bytes(upload, settings.MAX_UPLOAD_SIZE_MB)
    return _process_and_store_bytes(data)


async def save_avatar_image(upload: UploadFile) -> str:
    """Validate, center-crop to 320x320 RGB JPEG, store under storage/avatars/, and return public URL."""
    data = await _read_upload_bytes(upload, AVATAR_MAX_UPLOAD_SIZE_MB)
    _, rgb_img = _validate_and_decode_rgb(data, AVATAR_MAX_UPLOAD_SIZE_MB)
    avatar = ImageOps.fit(
        rgb_img, AVATAR_SIZE, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5)
    )

    storage_root = ensure_storage_dirs()
    file_id = str(uuid.uuid4())
    rel_avatar = f"avatars/{file_id}.jpg"
    avatar_path = storage_root / rel_avatar

    avatar.save(avatar_path, format="JPEG", quality=AVATAR_QUALITY, optimize=True)
    return f"/storage/{rel_avatar}"


def delete_avatar_file(avatar_url: str | None) -> None:
    """Safely delete a stored avatar file inside `storage/avatars/`."""
    if not avatar_url:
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


def import_seed_image(source_path: Path) -> tuple[str, str]:
    """Import a seed poster image into managed storage with a 400x700 thumbnail."""
    if not source_path.is_file():
        raise FileNotFoundError(f"Seed image not found: {source_path}")
    data = source_path.read_bytes()
    return _process_and_store_bytes(data)


def delete_photo_files(
    path: str | None = None, thumbnail_path: str | None = None
) -> None:
    """Remove stored original and thumbnail files from disk if present."""
    storage_root = settings.storage_path
    for rel in (path, thumbnail_path):
        if rel:
            target = storage_root / rel
            target.unlink(missing_ok=True)
