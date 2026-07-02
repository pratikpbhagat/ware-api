from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BoxCreate(BaseModel):
    warehouse_id: int
    label: str
    location_note: str | None = None


class BoxRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    warehouse_id: int
    label: str
    location_note: str | None = None
    created_at: datetime
