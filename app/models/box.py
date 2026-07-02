from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin


class Box(TimestampMixin, Base):
    __tablename__ = "boxes"

    id: Mapped[int] = mapped_column(primary_key=True)
    warehouse_id: Mapped[int] = mapped_column(
        ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False, index=True
    )
    label: Mapped[str] = mapped_column(String(255), nullable=False)
    location_note: Mapped[str | None] = mapped_column(String(255), nullable=True)

    warehouse: Mapped["Warehouse"] = relationship(back_populates="boxes")
    items: Mapped[list["Item"]] = relationship(back_populates="box")
