from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin, UpdatedAtMixin


class Item(TimestampMixin, UpdatedAtMixin, Base):
    __tablename__ = "items"
    __table_args__ = (
        Index("ix_items_product_id_box_id", "product_id", "box_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    box_id: Mapped[int] = mapped_column(ForeignKey("boxes.id", ondelete="CASCADE"), nullable=False, index=True)
    quantity: Mapped[int] = mapped_column(nullable=False, default=0)

    product: Mapped["Product"] = relationship(back_populates="items")
    box: Mapped["Box"] = relationship(back_populates="items")
    audit_logs: Mapped[list["AuditLog"]] = relationship(back_populates="item")
