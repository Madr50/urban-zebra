from __future__ import annotations

from datetime import datetime, timezone

from aiogram import Bot


class PromotionService:
    def __init__(self, bot: Bot, promo_channel_id: str | None) -> None:
        self.bot = bot
        self.promo_channel_id = promo_channel_id

    def build_listing_promo(self, title: str, price_text: str, url: str | None = None) -> str:
        stamp = datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC")
        body = (
            f"New featured listing: {title}\n"
            f"Price: {price_text}\n"
            f"Updated: {stamp}\n"
            "Anonymous escrow, secure delivery, admin-backed dispute support."
        )
        if url:
            body = f"{body}\n\nOpen: {url}"
        return body

    def build_hype_message(self) -> str:
        return (
            "The premium P2P marketplace is live.\n"
            "New digital assets, secure anonymous chat, and multi-language support are rolling out.\n"
            "Trade confidently with escrow, flexible pricing, and premium UX."
        )

    async def broadcast_channel_promo(self, text: str) -> None:
        if not self.promo_channel_id:
            return
        await self.bot.send_message(self.promo_channel_id, text, disable_web_page_preview=False)
