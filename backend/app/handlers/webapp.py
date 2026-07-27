from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo

from app.core.config import get_settings


router = Router()
settings = get_settings()


@router.message(Command("app"))
async def open_webapp(message: Message) -> None:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Launch Marketplace", web_app=WebAppInfo(url=settings.web_app_url))]]
    )
    await message.answer(
        "Open the Mini App below.",
        reply_markup=keyboard,
    )


@router.message(F.text == "Open App")
async def quick_open_app(message: Message) -> None:
    await open_webapp(message)
