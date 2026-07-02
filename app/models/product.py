from datetime import datetime

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.mixins import TimestampMixin, UpdatedAtMixin


class Product(TimestampMixin, UpdatedAtMixin, Base):
    __tablename__ = "products"
    __table_args__ = (
        Index("ix_products_name", "name"),
        Index("ix_products_category_id", "category_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"), nullable=True
    )
    sku: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)

    category: Mapped["Category | None"] = relationship(back_populates="products")
    items: Mapped[list["Item"]] = relationship(back_populates="product")
    media: Mapped[list["Media"]] = relationship(back_populates="product")
