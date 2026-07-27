from __future__ import annotations

from datetime import datetime, timezone

from aiogram import Bot
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.dispute import Dispute, DisputeStatus
from app.models.order import OrderStatus
from app.repositories.chat import ChatRepository


class DisputeError(Exception):
    pass


class DisputeService:
    def __init__(self, session: AsyncSession, bot: Bot) -> None:
        self.session = session
        self.bot = bot
        self.repo = ChatRepository(session, vault=None)
        self.settings = get_settings()

    async def open_dispute(self, *, order_id, opened_by_user_id: int, reason: str, evidence: dict | None = None) -> Dispute:
        order = await self.repo.get_order_by_id(order_id)
        if order is None:
            raise DisputeError("Order not found")
        if opened_by_user_id not in {order.buyer.telegram_id, order.seller.telegram_id}:
            raise DisputeError("You are not a participant in this order")

        statement = select(Dispute).where(Dispute.order_id == order.id)
        result = await self.session.execute(statement)
        dispute = result.scalar_one_or_none()
        if dispute is None:
            dispute = Dispute(order_id=order.id, opened_by_user_id=opened_by_user_id, reason=reason, evidence=evidence or {})
            self.session.add(dispute)
        else:
            dispute.status = DisputeStatus.open
            dispute.reason = reason
            dispute.evidence = evidence or dispute.evidence

        order.status = OrderStatus.dispute_open
        order.dispute_reason = reason
        await self.session.flush()
        await self._notify_admins(f"Dispute opened for order {order.id}\nReason: {reason}")
        await self.session.commit()
        return dispute

    async def resolve_dispute(self, *, dispute_id, admin_user_id: int, decision: str, notes: str) -> Dispute:
        statement = select(Dispute).where(Dispute.id == dispute_id)
        result = await self.session.execute(statement)
        dispute = result.scalar_one_or_none()
        if dispute is None:
            raise DisputeError("Dispute not found")

        order = await self.repo.get_order_by_id(dispute.order_id)
        if order is None:
            raise DisputeError("Related order not found")

        dispute.assigned_admin_id = admin_user_id
        dispute.resolution_notes = notes
        dispute.status = DisputeStatus.resolved if decision.lower() in {"release", "refund", "resolve"} else DisputeStatus.rejected
        order.status = OrderStatus.released if decision.lower() == "release" else OrderStatus.refunded if decision.lower() == "refund" else OrderStatus.dispute_open
        if order.status in {OrderStatus.released, OrderStatus.refunded}:
            order.released_at = datetime.now(timezone.utc)

        await self._notify_parties(order, decision, notes)
        await self.session.commit()
        return dispute

    async def _notify_admins(self, text: str) -> None:
        admin_ids = list(self.settings.admin_id_set)
        for admin_id in admin_ids:
            try:
                await self.bot.send_message(admin_id, text)
            except Exception:
                continue

    async def _notify_parties(self, order, decision: str, notes: str) -> None:
        message = (
            f"Dispute update for order {order.id}\n"
            f"Decision: {decision}\n"
            f"Notes: {notes}"
        )
        for telegram_id in (order.buyer.telegram_id, order.seller.telegram_id):
            try:
                await self.bot.send_message(telegram_id, message)
            except Exception:
                continue
