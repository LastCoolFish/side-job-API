import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from asyncpg import PostgresError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import Settings
from app.core.exceptions import DatabaseUnavailableError

logger = logging.getLogger(__name__)


@asynccontextmanager
async def open_database(
    settings: Settings,
) -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    engine = create_async_engine(
        settings.database_url,
        hide_parameters=True,
        pool_pre_ping=True,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_timeout=settings.db_pool_timeout,
        echo=settings.db_echo,
    )
    try:
        try:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
        except (SQLAlchemyError, PostgresError, OSError) as exc:
            logger.error("PostgreSQL connection failed (%s)", type(exc).__name__)
            raise DatabaseUnavailableError("PostgreSQL unavailable") from None
        yield async_sessionmaker(engine, expire_on_commit=False)
    finally:
        await engine.dispose()
