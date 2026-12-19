import asyncio

from sqlalchemy import pool
from sqlalchemy.dialects.postgresql.base import ischema_names
from sqlalchemy.ext.asyncio import create_async_engine

from alembic import context
from app.core.config import get_settings
from app.db.models import Base
from app.db.models.types import Point

ischema_names["point"] = Point
url = get_settings().database_url


def include_object(obj, name, type_, reflected, compare_to):
    if type_ == "table":
        return name in Base.metadata.tables
    return True


def render_item(type_, obj, autogen_context):
    if type_ == "type" and isinstance(obj, Point):
        autogen_context.imports.add("from app.db.models.types import Point")
        return "Point()"
    return False


def migrate(**options):
    context.configure(
        target_metadata=Base.metadata,
        compare_type=True,
        include_object=include_object,
        render_item=render_item,
        **options,
    )
    with context.begin_transaction():
        context.run_migrations()


async def online():
    engine = create_async_engine(url, poolclass=pool.NullPool, hide_parameters=True)
    try:
        async with engine.connect() as connection:
            await connection.run_sync(lambda conn: migrate(connection=conn))
    finally:
        await engine.dispose()


if context.is_offline_mode():
    migrate(url=url, literal_binds=True)
else:
    asyncio.run(online())
