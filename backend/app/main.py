from __future__ import annotations

import asyncio

from aiogram import Bot, Dispatcher

from app.core.config import get_settings
from app.core.database import engine
from app.middlewares.db import DbSessionMiddleware
from app.models import Base
from app.routers import routers


async def on_startup() -> None:
    settings = get_settings()
    if not settings.auto_create_schema:
        return

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def main() -> None:
    settings = get_settings()
    bot = Bot(token=settings.bot_token)
    dispatcher = Dispatcher()
    dispatcher.update.middleware(DbSessionMiddleware())

    for router in routers:
        dispatcher.include_router(router)

    await on_startup()
    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
