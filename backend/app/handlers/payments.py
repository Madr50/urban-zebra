from __future__ import annotations

from uuid import UUID

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.services.fulfillment import FulfillmentError, OrderFulfillmentService


router = Router()
settings = get_settings()


def _is_admin(message: Message) -> bool:
    user = message.from_user
    if user is None:
        return False
    return user.id in settings.admin_id_set or (user.username and user.username.lower() in settings.admin_username_set)


@router.message(Command("confirmpayment"))
async def confirm_payment(message: Message, session: AsyncSession, bot) -> None:
    if not _is_admin(message):
        await message.answer("Access denied.")
        return
    if message.text is None:
        await message.answer("Usage: /confirmpayment <order_id> [reference]")
        return

    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        await message.answer("Usage: /confirmpayment <order_id> [reference]")
        return

    order_id = UUID(parts[1])
    reference = parts[2] if len(parts) > 2 else None
    service = OrderFulfillmentService(session, bot)
    try:
        result = await service.confirm_payment_and_deliver(order_id=order_id, payment_reference=reference)
        await message.answer(f"Payment confirmed and delivery result: {result}")
    except FulfillmentError as exc:
        await message.answer(str(exc))
