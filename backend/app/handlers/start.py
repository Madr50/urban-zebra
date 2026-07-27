from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from aiogram.filters import CommandStart
from aiogram import Router
from aiogram.types import Message

from app.core.config import get_settings


router = Router()
settings = get_settings()


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Launch Marketplace", web_app=WebAppInfo(url=settings.web_app_url))]]
    )
    await message.answer(
        "Welcome to the P2P marketplace.\n\n"
        "Use the marketplace to open an order, then tap Secure Chat to start an anonymous escrow conversation.",
        reply_markup=keyboard,
    )
