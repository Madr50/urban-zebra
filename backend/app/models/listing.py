from __future__ import annotations

import enum
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import Boolean, Enum, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class ListingStatus(str, enum.Enum):
    draft = "draft"
    active = "active"
    reserved = "reserved"
    sold = "sold"
    hidden = "hidden"


class Listing(Base, TimestampMixin):
    __tablename__ = "listings"

    id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    seller_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    price_stars: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    price_usdt: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    currency: Mapped[str] = mapped_column(String(12), default="USD", nullable=False)
    asset_metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    image_urls: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    cover_image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    seller_wallet_address: Mapped[str | None] = mapped_column(String(128), nullable=True)
    seller_wallet_network: Mapped[str | None] = mapped_column(String(32), nullable=True)
    payment_config: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    status: Mapped[ListingStatus] = mapped_column(Enum(ListingStatus, name="listing_status"), default=ListingStatus.draft, nullable=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    stock: Mapped[int | None] = mapped_column(Integer, nullable=True)

    seller = relationship("User", back_populates="listings")
    orders = relationship("Order", back_populates="listing")
