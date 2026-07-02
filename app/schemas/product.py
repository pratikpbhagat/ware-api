from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.item import ItemRead
from app.schemas.media import MediaRead


class ProductCreate(BaseModel):
    name: str
    description: str | None = None
    category_id: int | None = None
    sku: str = Field(min_length=1, max_length=64)


class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    category_id: int | None = None
    sku: str | None = Field(default=None, min_length=1, max_length=64)


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None = None
    category_id: int | None = None
    sku: str
    created_at: datetime
    updated_at: datetime


class ProductDetailRead(ProductRead):
    media: list[MediaRead] = []
    items: list[ItemRead] = []
