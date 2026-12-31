"""Prepares pictures for the web. Saving them again also drops metadata such as GPS positions."""

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from .errors import BlogError

MAX_BYTES = 4_000_000  # Vercel accepts little more per request
LARGE_PNG = 500_000
MAX_SIDE = 2000
SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def prepare(file: Path) -> tuple[bytes, str]:
    """Return the picture and its content type."""
    if file.suffix.lower() not in SUFFIXES:
        raise BlogError(f"{file.name}: use a PNG, JPEG, GIF or WebP picture.")
    try:
        with Image.open(file) as picture:
            kind = picture.format
            if kind not in {"PNG", "JPEG", "GIF", "WEBP"}:
                raise BlogError(f"{file.name}: use a PNG, JPEG, GIF or WebP picture.")
            if getattr(picture, "is_animated", False):
                data = file.read_bytes()
                if len(data) > MAX_BYTES:
                    raise BlogError(f"{file.name}: an animation can have at most 4 MB.")
                return data, Image.MIME[kind]
            profile = picture.info.get("icc_profile")
            still = ImageOps.exif_transpose(picture)
            still.thumbnail((MAX_SIDE, MAX_SIDE))
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise BlogError(f"{file.name} is not a readable picture.") from error

    def encode(target: str, **options) -> bytes:
        out = BytesIO()
        still.info.clear()
        still.save(out, target, icc_profile=profile, **options)
        return out.getvalue()

    if kind == "JPEG":
        data = encode("JPEG", quality=85, optimize=True)
    elif kind == "WEBP":
        data = encode("WEBP", quality=85)
    else:
        kind = "PNG"
        data = encode("PNG", optimize=True)
        if len(data) > LARGE_PNG:
            if still.mode not in {"RGB", "RGBA"}:
                still = still.convert("RGBA")
            smaller = encode("WEBP", quality=85)
            if len(smaller) < len(data):
                kind, data = "WEBP", smaller
    if len(data) > MAX_BYTES:
        raise BlogError(f"{file.name} is too large, even after shrinking it.")
    return data, Image.MIME[kind]
