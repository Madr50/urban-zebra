from __future__ import annotations

import enum
from decimal import Decimal
from uuid import uuid4

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class OrderStatus(str, enum.Enum):
    pending = "pending"
    funded = "funded"
    escrow_active = "escrow_active"
    dispute_open = "dispute_open"
    released = "released"
    cancelled = "cancelled"
    refunded = "refunded"


class Order(Base, TimestampMixin):
    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    listing_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("listings.id", ondelete="CASCADE"), index=True)
    buyer_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    seller_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus, name="order_status"), default=OrderStatus.pending, nullable=False)
    escrow_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    platform_fee_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal("0.00"), nullable=False)
    buyer_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    external_reference: Mapped[str | None] = mapped_column(String(128), nullable=True, unique=True)
    delivery_payload: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    delivery_status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    dispute_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    listing = relationship("Listing", back_populates="orders")
    buyer = relationship("User", back_populates="buy_orders", foreign_keys=[buyer_id])
    seller = relationship("User", back_populates="sell_orders", foreign_keys=[seller_id])
    room = relationship("ChatRoom", back_populates="order", uselist=False)
    dispute = relationship("Dispute", back_populates="order", uselist=False)
