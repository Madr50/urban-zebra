from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.i18n.catalog import SUPPORTED_LOCALES
from app.services.localization import LocalizationService


router = Router()
localization = LocalizationService()


@router.message(Command("lang"))
async def choose_language(message: Message) -> None:
    if message.from_user is None:
        return
    current = localization.get_locale(message.from_user.language_code)
    lines = [
        "Choose your language / اختر لغتك / Selecciona tu idioma",
        f"Current: {current}",
        "Supported: " + ", ".join(SUPPORTED_LOCALES),
    ]
    await message.answer("\n".join(lines))


@router.message(Command("payments"))
async def payment_methods(message: Message) -> None:
    if message.from_user is None:
        return
    text = localization.text(message.from_user.language_code, "payment")
    await message.answer(
        f"{text}\n\n"
        "Supported flows:\n"
        "• Telegram Stars checkout\n"
        "• USDT wallet-based settlement\n"
        "• Adjustable price snapshots per listing\n"
        "• Seller wallet and network metadata"
    )
