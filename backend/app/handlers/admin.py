from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.core.config import get_settings
from app.services.promotions import PromotionService


router = Router()
settings = get_settings()


def _is_admin(message: Message) -> bool:
    user = message.from_user
    if user is None:
        return False
    if user.id in settings.admin_id_set:
        return True
    if user.username and user.username.lower() in settings.admin_username_set:
        return True
    return False


@router.message(Command("promo"))
async def send_promo(message: Message, bot) -> None:
    if not _is_admin(message):
        await message.answer("Access denied.")
        return
    service = PromotionService(bot, settings.promo_channel_id)
    hype = service.build_hype_message()
    await message.answer(hype)
    await service.broadcast_channel_promo(hype)


@router.message(Command("featured"))
async def featured_listing_promo(message: Message, bot) -> None:
    if not _is_admin(message):
        await message.answer("Access denied.")
        return
    service = PromotionService(bot, settings.promo_channel_id)
    text = service.build_listing_promo("Featured digital asset", "Flexible pricing", settings.web_app_url)
    await message.answer(text)
    await service.broadcast_channel_promo(text)
