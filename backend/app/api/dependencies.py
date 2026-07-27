from __future__ import annotations

import json
from collections.abc import AsyncGenerator

from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import async_session_factory
from app.models.listing import Listing, ListingStatus
from app.models.user import User
from app.services.webapp_auth import WebAppAuthError, validate_init_data


settings = get_settings()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session


async def get_bootstrap_user(
    session: AsyncSession = Depends(get_db_session),
    x_telegram_init_data: str | None = Header(default=None, alias="X-Telegram-Init-Data"),
) -> User:
    if not x_telegram_init_data:
        raise HTTPException(status_code=401, detail="Missing Telegram init data")

    try:
        payload = validate_init_data(x_telegram_init_data, settings.bot_token)
    except WebAppAuthError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc

    user_payload = payload.get("user")
    if not user_payload:
        raise HTTPException(status_code=401, detail="Missing user payload")

    user_data = json.loads(user_payload)
    telegram_id = int(user_data["id"])

    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(
            telegram_id=telegram_id,
            username=user_data.get("username"),
            first_name=user_data.get("first_name"),
            last_name=user_data.get("last_name"),
        )
        session.add(user)
        await session.flush()
    else:
        user.username = user_data.get("username")
        user.first_name = user_data.get("first_name")
        user.last_name = user_data.get("last_name")

    return user


async def fetch_featured_listings(session: AsyncSession) -> list[Listing]:
    statement = (
        select(Listing)
        .where(Listing.status == ListingStatus.active)
        .order_by(Listing.is_featured.desc(), Listing.created_at.desc())
        .limit(24)
    )
    result = await session.execute(statement)
    return list(result.scalars().all())
