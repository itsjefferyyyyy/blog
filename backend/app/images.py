import hashlib

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .auth import current_author
from .db import get_db
from .models import Image
from .schemas import ImageOut

router = APIRouter(tags=["images"])
MAX_BYTES = 4 * 1024 * 1024


def detect(data: bytes) -> tuple[str, str] | None:
    """Trust the first bytes, not what the sender says. SVG is left out: it can run scripts."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png", "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg", "image/jpeg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "gif", "image/gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp", "image/webp"
    return None


async def read_body(request: Request) -> bytes:
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > MAX_BYTES:
            raise HTTPException(413, "The image is larger than 4 MB.")
    return bytes(data)


@router.post("/api/admin/images", status_code=201, dependencies=[Depends(current_author)])
def upload(data: bytes = Depends(read_body), db: Session = Depends(get_db)) -> ImageOut:
    kind = detect(data)
    if kind is None:
        raise HTTPException(415, "Use a PNG, JPEG, GIF or WebP image.")
    extension, content_type = kind
    name = f"{hashlib.sha256(data).hexdigest()}.{extension}"
    if db.get(Image, name) is None:
        db.add(Image(name=name, content_type=content_type, data=data))
        try:
            db.commit()
        except IntegrityError:  # the same image arrived twice at once
            db.rollback()
    return ImageOut(url=f"/images/{name}")


@router.get("/api/images/{name}")
def show(name: str, db: Session = Depends(get_db)) -> Response:
    image = db.get(Image, name)
    if image is None:
        raise HTTPException(404, "Image not found.")
    return Response(
        image.data,
        media_type=image.content_type,
        headers={
            "Cache-Control": "public, max-age=31536000, s-maxage=31536000, immutable",
            "X-Content-Type-Options": "nosniff",
        },
    )
