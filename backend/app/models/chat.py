from __future__ import annotations

import enum
import hashlib
from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class ChatRoomStatus(str, enum.Enum):
    active = "active"
    paused = "paused"
    closed = "closed"


class ChatMessageKind(str, enum.Enum):
    text = "text"
    media = "media"
    service = "service"


class ChatSession(Base, TimestampMixin):
    __tablename__ = "chat_sessions"

    id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    room_id: Mapped[str | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("chat_rooms.id", ondelete="SET NULL"), index=True, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user = relationship("User")
    room = relationship("ChatRoom")


class ChatRoom(Base, TimestampMixin):
    __tablename__ = "chat_rooms"
    __table_args__ = (
        UniqueConstraint("order_id", name="uq_chat_room_order"),
        Index("ix_chat_room_token", "room_token"),
    )

    id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    order_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    buyer_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    seller_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    room_token: Mapped[str] = mapped_column(String(48), unique=True, index=True, nullable=False)
    buyer_alias: Mapped[str] = mapped_column(String(64), nullable=False)
    seller_alias: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[ChatRoomStatus] = mapped_column(Enum(ChatRoomStatus, name="chat_room_status"), default=ChatRoomStatus.active, nullable=False)
    last_message_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    room_metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    order = relationship("Order", back_populates="room")
    messages = relationship("ChatMessage", back_populates="room", cascade="all, delete-orphan")
    buyer = relationship("User", foreign_keys=[buyer_id])
    seller = relationship("User", foreign_keys=[seller_id])

    @staticmethod
    def build_alias(room_token: str, role_prefix: str) -> str:
        words = (
            "Atlas",
            "Cipher",
            "Nova",
            "Echo",
            "Falcon",
            "Vertex",
            "Halo",
            "Orbit",
            "Prime",
            "Vector",
            "Pulse",
            "Zenith",
        )
        digest = hashlib.sha256(f"{room_token}:{role_prefix}".encode("utf-8")).digest()
        return f"{role_prefix.title()} {words[digest[0] % len(words)]}"


class ChatMessage(Base, TimestampMixin):
    __tablename__ = "chat_messages"

    id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    room_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("chat_rooms.id", ondelete="CASCADE"), index=True, nullable=False)
    sender_user_id: Mapped[str] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    sender_role: Mapped[str] = mapped_column(String(16), nullable=False)
    kind: Mapped[ChatMessageKind] = mapped_column(Enum(ChatMessageKind, name="chat_message_kind"), default=ChatMessageKind.text, nullable=False)
    encrypted_body: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    telegram_message_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    delivered_to_user_id: Mapped[str | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    room = relationship("ChatRoom", back_populates="messages")
    sender = relationship("User", foreign_keys=[sender_user_id])
