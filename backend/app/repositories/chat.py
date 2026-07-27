from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.chat import ChatMessage, ChatMessageKind, ChatRoom, ChatRoomStatus, ChatSession
from app.models.order import Order


class ChatRepository:
    def __init__(self, session: AsyncSession, vault=None) -> None:
        self.session = session
        self.vault = vault

    async def get_room_by_order_id(self, order_id) -> ChatRoom | None:
        statement = select(ChatRoom).where(ChatRoom.order_id == order_id).options(selectinload(ChatRoom.buyer), selectinload(ChatRoom.seller))
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_room_by_id(self, room_id) -> ChatRoom | None:
        statement = select(ChatRoom).where(ChatRoom.id == room_id).options(selectinload(ChatRoom.buyer), selectinload(ChatRoom.seller))
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_order_by_id(self, order_id) -> Order | None:
        statement = select(Order).where(Order.id == order_id).options(
            selectinload(Order.buyer),
            selectinload(Order.seller),
            selectinload(Order.listing),
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_active_session(self, user_id) -> ChatSession | None:
        statement = select(ChatSession).where(ChatSession.user_id == user_id, ChatSession.is_active.is_(True))
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def upsert_active_session(self, user_id, room_id) -> ChatSession:
        session = await self.get_active_session(user_id)
        if session is None:
            session = ChatSession(user_id=user_id, room_id=room_id, is_active=True)
            self.session.add(session)
        else:
            session.room_id = room_id
            session.is_active = True
            session.expires_at = None
        await self.session.flush()
        return session

    async def close_session(self, user_id) -> None:
        session = await self.get_active_session(user_id)
        if session is None:
            return
        session.is_active = False
        session.expires_at = datetime.now(timezone.utc)
        await self.session.flush()

    async def create_room(self, *, order: Order, room_token: str | None = None) -> ChatRoom:
        token = room_token or uuid4().hex[:24]
        room = ChatRoom(
            order_id=order.id,
            buyer_id=order.buyer_id,
            seller_id=order.seller_id,
            room_token=token,
            buyer_alias=ChatRoom.build_alias(token, "buyer"),
            seller_alias=ChatRoom.build_alias(token, "seller"),
        )
        self.session.add(room)
        await self.session.flush()
        return room

    async def create_message(
        self,
        *,
        room: ChatRoom,
        sender_user_id,
        sender_role: str,
        body_text: str | None,
        kind: ChatMessageKind,
        payload: dict,
        telegram_message_id: int | None = None,
        delivered_to_user_id=None,
    ) -> ChatMessage:
        encrypted_body = self.vault.encrypt_text(body_text) if self.vault is not None and body_text is not None else body_text
        message = ChatMessage(
            room_id=room.id,
            sender_user_id=sender_user_id,
            sender_role=sender_role,
            kind=kind,
            encrypted_body=encrypted_body,
            payload=payload,
            telegram_message_id=telegram_message_id,
            delivered_to_user_id=delivered_to_user_id,
        )
        self.session.add(message)
        room.last_message_at = datetime.now(timezone.utc)
        room.status = ChatRoomStatus.active
        await self.session.flush()
        return message
