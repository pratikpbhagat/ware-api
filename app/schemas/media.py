from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.media import MediaType


class MediaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    media_type: MediaType
    url: str
    uploaded_by: int | None = None
    created_at: datetime
