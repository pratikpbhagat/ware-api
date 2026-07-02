from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ItemCreate(BaseModel):
    product_id: int
    box_id: int
    quantity: int = Field(ge=0, default=0)


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    box_id: int
    quantity: int
    created_at: datetime
    updated_at: datetime


class QuantityAdjustRequest(BaseModel):
    new_quantity: int = Field(ge=0, description="The item's quantity after this adjustment.")
    change_reason: str | None = Field(
        default=None, description='Optional free-text reason, e.g. "damaged", "restock", "correction".'
    )


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    changed_by: int | None = None
    old_quantity: int
    new_quantity: int
    change_reason: str | None = None
    changed_at: datetime
