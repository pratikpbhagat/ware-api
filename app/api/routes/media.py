import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.config import get_settings
from app.database import get_db
from app.models.media import Media, MediaType
from app.models.product import Product
from app.models.user import User, UserRole
from app.schemas.media import MediaRead
from app.storage import get_storage

router = APIRouter(prefix="/products", tags=["media"])

_ALLOWED_IMAGE_TYPES = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
_ALLOWED_VIDEO_TYPES = {"video/mp4": "mp4"}


@router.post(
    "/{product_id}/media",
    response_model=MediaRead,
    status_code=status.HTTP_201_CREATED,
)
def upload_media(
    product_id: int,
    file: UploadFile,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.warehouse_staff)),
) -> Media:
    product = db.query(Product).filter(Product.id == product_id, Product.deleted_at.is_(None)).first()
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    if file.content_type in _ALLOWED_IMAGE_TYPES:
        media_type = MediaType.photo
        extension = _ALLOWED_IMAGE_TYPES[file.content_type]
    elif file.content_type in _ALLOWED_VIDEO_TYPES:
        media_type = MediaType.video
        extension = _ALLOWED_VIDEO_TYPES[file.content_type]
    else:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported file type. Allowed: jpg, png, webp images or mp4 video.",
        )

    settings = get_settings()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024

    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    if size > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the {settings.max_upload_size_mb}MB upload limit.",
        )

    storage_key = f"products/{product_id}/{uuid.uuid4().hex}.{extension}"
    storage = get_storage()
    storage.upload(file.file, storage_key, file.content_type)
    url = storage.get_url(storage_key)

    media = Media(
        product_id=product_id,
        media_type=media_type,
        storage_key=storage_key,
        url=url,
        uploaded_by=current_user.id,
    )
    db.add(media)
    db.commit()
    db.refresh(media)
    return media
