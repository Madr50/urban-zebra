from __future__ import annotations

from uuid import UUID

from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import MessageVault
from app.services.escrow_chat import ChatAccessError, EscrowChatService


router = Router()
settings = get_settings()


@router.callback_query(F.data.startswith("chat:open:"))
async def open_secure_chat(callback: CallbackQuery, session: AsyncSession, bot) -> None:
    if callback.from_user is None:
        return
    order_id = UUID(callback.data.split(":", 2)[2])
    service = EscrowChatService(session, bot, MessageVault(settings.message_encryption_key))
    try:
        room = await service.open_room_for_order(order_id=order_id, user_id=callback.from_user.id)
        await callback.message.answer(
            f"Secure room active.\nBuyer alias: {room.buyer_alias}\nSeller alias: {room.seller_alias}\n\nSend messages here and the bot will relay them anonymously."
        )
        await callback.answer()
    except ChatAccessError as exc:
        await callback.answer(str(exc), show_alert=True)


@router.message(F.chat.type == ChatType.PRIVATE)
async def relay_private_message(message: Message, session: AsyncSession, bot) -> None:
    if message.from_user is None:
        return
    if message.text and message.text.startswith("/"):
        return
    service = EscrowChatService(session, bot, MessageVault(settings.message_encryption_key))
    try:
        result = await service.relay_incoming_message(message=message)
        await message.answer(f"Delivered securely to the other participant in room {result.room_id}.")
    except ChatAccessError as exc:
        await message.answer(f"Secure chat is not active yet: {exc}")


@router.message(Command("closechat"))
async def close_chat(message: Message, session: AsyncSession, bot) -> None:
    if message.from_user is None:
        return
    service = EscrowChatService(session, bot, MessageVault(settings.message_encryption_key))
    try:
        await service.close_room(user_id=message.from_user.id)
        await message.answer("Secure room closed.")
    except ChatAccessError as exc:
        await message.answer(str(exc))
