from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ListingCard(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    category: str
    description: str
    price_amount: Decimal
    price_stars: Decimal | None = None
    price_usdt: Decimal | None = None
    currency: str
    image_urls: list[str] = Field(default_factory=list)
    cover_image_url: str | None = None
    is_featured: bool = False
    stock: int | None = None
    seller_wallet_network: str | None = None
    seller_wallet_address: str | None = None


class BootstrapUser(BaseModel):
    id: UUID
    telegram_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    language_code: str | None = None


class BootstrapResponse(BaseModel):
    user: BootstrapUser
    listings: list[ListingCard]
    server_time: datetime
