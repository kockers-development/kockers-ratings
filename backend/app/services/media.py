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


def ensure_storage_dirs() -> Path:
    """Ensure storage root and item/thumbnail directories exist."""
    root = settings.storage_path
    (root / "items" / "thumbnails").mkdir(parents=True, exist_ok=True)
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


def _process_and_store_bytes(data: bytes) -> tuple[str, str]:
    """Validate image bytes, save original and 400x700 JPEG thumbnail."""
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty")

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Image exceeds maximum upload size of {settings.MAX_UPLOAD_SIZE_MB} MB",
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
            thumb = ImageOps.fit(
                rgb_img, THUMBNAIL_SIZE, method=Image.Resampling.LANCZOS
            )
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
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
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
                detail=f"Image exceeds maximum upload size of {settings.MAX_UPLOAD_SIZE_MB} MB",
            )
    return _process_and_store_bytes(bytes(buffer))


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
