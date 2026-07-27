from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from aiogram import Bot
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import MessageVault
from app.models.chat import ChatMessageKind, ChatRoom, ChatRoomStatus
from app.repositories.chat import ChatRepository


class ChatAccessError(Exception):
    pass


@dataclass(slots=True)
class ChatDeliveryResult:
    room_id: str
    delivered: bool
    peer_telegram_id: int | None
    message_id: int | None


class EscrowChatService:
    def __init__(self, session: AsyncSession, bot: Bot, vault: MessageVault) -> None:
        self.session = session
        self.bot = bot
        self.vault = vault
        self.repo = ChatRepository(session, vault)

    async def open_room_for_order(self, *, order_id, user_id) -> ChatRoom:
        order = await self.repo.get_order_by_id(order_id)
        if order is None:
            raise ChatAccessError("Order not found")
        if user_id not in {order.buyer_id, order.seller_id}:
            raise ChatAccessError("You are not a participant in this order")

        room = await self.repo.get_room_by_order_id(order.id)
        if room is None:
            room = await self.repo.create_room(order=order)

        await self.repo.upsert_active_session(user_id, room.id)
        await self.session.commit()
        await self.session.refresh(room)
        return room

    async def get_active_room(self, *, user_id) -> ChatRoom:
        active_session = await self.repo.get_active_session(user_id)
        if active_session is None or active_session.room_id is None:
            raise ChatAccessError("No active secure chat session")
        room = await self.repo.get_room_by_id(active_session.room_id)
        if room is None or room.status == ChatRoomStatus.closed:
            raise ChatAccessError("The secure room is no longer available")
        return room

    async def relay_incoming_message(self, *, message: Message) -> ChatDeliveryResult:
        if message.from_user is None:
            raise ChatAccessError("Missing Telegram sender")

        room = await self.get_active_room(user_id=message.from_user.id)
        sender_is_buyer = message.from_user.id == room.buyer.telegram_id
        sender_is_seller = message.from_user.id == room.seller.telegram_id
        if not sender_is_buyer and not sender_is_seller:
            raise ChatAccessError("Sender is not a room participant")

        peer = room.seller if sender_is_buyer else room.buyer
        sender_role = "buyer" if sender_is_buyer else "seller"
        sender_alias = room.buyer_alias if sender_is_buyer else room.seller_alias
        peer_alias = room.seller_alias if sender_is_buyer else room.buyer_alias

        body_text = message.text or message.caption
        payload = self._serialize_payload(message)
        kind = ChatMessageKind.text if message.text and not message.caption else ChatMessageKind.media

        await self.repo.create_message(
            room=room,
            sender_user_id=message.from_user.id,
            sender_role=sender_role,
            body_text=body_text,
            kind=kind,
            payload=payload,
            telegram_message_id=message.message_id,
            delivered_to_user_id=peer.id,
        )

        await self._deliver_to_peer(peer_telegram_id=peer.telegram_id, peer_alias=peer_alias, sender_alias=sender_alias, message=message)
        await self.session.commit()
        return ChatDeliveryResult(room_id=str(room.id), delivered=True, peer_telegram_id=peer.telegram_id, message_id=message.message_id)

    async def close_room(self, *, user_id) -> None:
        room = await self.get_active_room(user_id=user_id)
        if room.buyer.telegram_id != user_id and room.seller.telegram_id != user_id:
            raise ChatAccessError("You are not allowed to close this room")
        room.status = ChatRoomStatus.closed
        await self.repo.close_session(user_id)
        await self.session.commit()

    async def _deliver_to_peer(self, *, peer_telegram_id: int, peer_alias: str, sender_alias: str, message: Message) -> None:
        header = f"Anonymous secure chat update from {sender_alias} to {peer_alias}"
        if message.text:
            await self.bot.send_message(peer_telegram_id, f"{header}\n\n{message.text}", protect_content=True)
            return

        await self.bot.send_message(peer_telegram_id, header, protect_content=True)
        await self.bot.copy_message(
            chat_id=peer_telegram_id,
            from_chat_id=message.chat.id,
            message_id=message.message_id,
            protect_content=True,
        )

    def _serialize_payload(self, message: Message) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "content_type": message.content_type,
            "text": message.text,
            "caption": message.caption,
        }
        if message.photo:
            payload["file_id"] = message.photo[-1].file_id
        if message.document:
            payload["file_id"] = message.document.file_id
        if message.voice:
            payload["file_id"] = message.voice.file_id
        if message.video:
            payload["file_id"] = message.video.file_id
        if message.audio:
            payload["file_id"] = message.audio.file_id
        if message.sticker:
            payload["file_id"] = message.sticker.file_id
        return payload
