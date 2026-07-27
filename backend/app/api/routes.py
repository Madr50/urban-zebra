from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import fetch_featured_listings, get_bootstrap_user, get_db_session
from app.api.schemas import BootstrapResponse, BootstrapUser, ListingCard


router = APIRouter(prefix="/api")


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/listings", response_model=list[ListingCard])
async def listings(session: AsyncSession = Depends(get_db_session)) -> list[ListingCard]:
    items = await fetch_featured_listings(session)
    return [ListingCard.model_validate(item) for item in items]


@router.get("/webapp/bootstrap", response_model=BootstrapResponse)
async def webapp_bootstrap(
    session: AsyncSession = Depends(get_db_session),
    user=Depends(get_bootstrap_user),
) -> BootstrapResponse:
    listings = await fetch_featured_listings(session)
    await session.commit()
    return BootstrapResponse(
        user=BootstrapUser(
            id=user.id,
            telegram_id=user.telegram_id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            language_code=None,
        ),
        listings=[ListingCard.model_validate(item) for item in listings],
        server_time=datetime.now(timezone.utc),
    )
