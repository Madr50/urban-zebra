from __future__ import annotations

from uuid import UUID

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.services.disputes import DisputeError, DisputeService


router = Router()
settings = get_settings()


def _is_admin(message: Message) -> bool:
    user = message.from_user
    if user is None:
        return False
    return user.id in settings.admin_id_set or (user.username and user.username.lower() in settings.admin_username_set)


@router.message(Command("dispute"))
async def open_dispute(message: Message, session: AsyncSession, bot) -> None:
    if message.from_user is None or message.text is None:
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("Usage: /dispute <order_id> <reason>")
        return
    service = DisputeService(session, bot)
    try:
        dispute = await service.open_dispute(order_id=UUID(parts[1]), opened_by_user_id=message.from_user.id, reason=parts[2])
        await message.answer(f"Dispute opened: {dispute.id}")
    except DisputeError as exc:
        await message.answer(str(exc))


@router.message(Command("resolvedispute"))
async def resolve_dispute(message: Message, session: AsyncSession, bot) -> None:
    if not _is_admin(message) or message.from_user is None or message.text is None:
        return
    parts = message.text.split(maxsplit=3)
    if len(parts) < 4:
        await message.answer("Usage: /resolvedispute <dispute_id> <release|refund|reject> <notes>")
        return
    service = DisputeService(session, bot)
    try:
        dispute = await service.resolve_dispute(dispute_id=UUID(parts[1]), admin_user_id=message.from_user.id, decision=parts[2], notes=parts[3])
        await message.answer(f"Dispute resolved: {dispute.id} -> {dispute.status.value}")
    except DisputeError as exc:
        await message.answer(str(exc))
