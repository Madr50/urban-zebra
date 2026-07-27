from __future__ import annotations

from datetime import datetime, timezone

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import OrderStatus
from app.repositories.chat import ChatRepository


class FulfillmentError(Exception):
    pass


class OrderFulfillmentService:
    def __init__(self, session: AsyncSession, bot: Bot) -> None:
        self.session = session
        self.bot = bot
        self.repo = ChatRepository(session, vault=None)  # vault not needed for fulfillment reads

    async def confirm_payment_and_deliver(self, *, order_id, payment_reference: str | None = None) -> str:
        order = await self.repo.get_order_by_id(order_id)
        if order is None:
            raise FulfillmentError("Order not found")

        if order.delivered_at is not None:
            return "already_delivered"

        delivery_payload = self._resolve_delivery_payload(order)
        buyer_message = self._build_buyer_message(order, delivery_payload)
        seller_message = self._build_seller_message(order, payment_reference)

        await self._send_delivery_to_buyer(order, buyer_message, delivery_payload)
        await self.bot.send_message(order.seller.telegram_id, seller_message, protect_content=True)

        order.delivery_payload = delivery_payload
        order.delivered_at = datetime.now(timezone.utc)
        order.delivery_status = "delivered"
        order.status = OrderStatus.escrow_active
        order.external_reference = payment_reference or order.external_reference
        await self.session.commit()
        return "delivered"

    def _resolve_delivery_payload(self, order) -> dict:
        listing = order.listing
        payload = dict(listing.asset_metadata or {})
        payload.setdefault("title", listing.title)
        payload.setdefault("description", listing.description)
        payload.setdefault("category", listing.category)
        payload.setdefault("price_amount", str(listing.price_amount))
        payload.setdefault("currency", listing.currency)
        payload.setdefault("price_stars", str(listing.price_stars) if listing.price_stars is not None else None)
        payload.setdefault("price_usdt", str(listing.price_usdt) if listing.price_usdt is not None else None)
        payload.setdefault("cover_image_url", listing.cover_image_url)
        payload.setdefault("image_urls", list(listing.image_urls or []))
        payload.setdefault("seller_wallet_address", listing.seller_wallet_address)
        payload.setdefault("seller_wallet_network", listing.seller_wallet_network)
        return payload

    def _build_buyer_message(self, order, payload: dict) -> str:
        lines = [
            "Payment confirmed and your product information is ready.",
            f"Order: {order.id}",
            f"Listing: {payload.get('title', order.listing.title)}",
        ]
        details = payload.get("delivery", payload)
        for label, key in (
            ("Access username", "access_username"),
            ("Access email", "access_email"),
            ("Access password", "access_password"),
            ("License key", "license_key"),
            ("Recovery email", "recovery_email"),
            ("Product URL", "product_url"),
            ("Delivery note", "delivery_note"),
            ("Instructions", "instructions"),
        ):
            value = details.get(key)
            if value:
                lines.append(f"{label}: {value}")

        if payload.get("seller_wallet_address"):
            lines.append(f"Seller wallet: {payload['seller_wallet_address']} ({payload.get('seller_wallet_network') or 'network not specified'})")

        if payload.get("image_urls"):
            lines.append("Images are attached in the Mini App listing view and preserved in the order record.")

        return "\n".join(lines)

    def _build_seller_message(self, order, payment_reference: str | None) -> str:
        reference_line = f"Reference: {payment_reference}" if payment_reference else "Reference: unavailable"
        return (
            "Payment confirmed.\n"
            f"Order: {order.id}\n"
            f"Buyer: {order.buyer.telegram_id}\n"
            f"{reference_line}\n"
            "The buyer has received the delivery package immediately."
        )

    async def _send_delivery_to_buyer(self, order, text: str, payload: dict) -> None:
        cover_image_url = payload.get("cover_image_url")
        if cover_image_url:
            await self.bot.send_photo(order.buyer.telegram_id, photo=cover_image_url, caption="Product delivered.", protect_content=True)
            await self.bot.send_message(order.buyer.telegram_id, text, protect_content=True)
            return
        await self.bot.send_message(order.buyer.telegram_id, text, protect_content=True)
