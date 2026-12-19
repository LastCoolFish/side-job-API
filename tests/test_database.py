import os
from datetime import UTC, datetime

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from app.core.config import Settings
from app.db.engine import open_database
from app.db.models import (
    AddressModel,
    PhotoModel,
    ResumeModel,
    ResumePhotoModel,
    TelegramMessageModel,
    TelegramSourceModel,
    ThemeModel,
    UserModel,
)


@pytest.mark.skipif(
    not os.getenv("TEST_POSTGRES_DB"), reason="requires a migrated test database"
)
@pytest.mark.asyncio
async def test_constraints():
    settings = Settings(_env_file=None, postgres_db=os.environ["TEST_POSTGRES_DB"])
    async with open_database(settings) as factory, factory() as session:
        address = AddressModel(formatted_address="test", location=(37.5, 55.75))
        resume = ResumeModel(user=UserModel(telegram_id=101))
        photo = PhotoModel(user=UserModel(telegram_id=102), data=b"test")
        session.add_all([address, resume, photo])
        await session.flush()
        assert (
            tuple(
                await session.scalar(
                    select(AddressModel.location).where(AddressModel.id == address.id)
                )
            )
            == address.location
        )
        session.add(ResumePhotoModel(resume=resume, photo=photo, position=0))
        with pytest.raises(IntegrityError) as error:
            await session.flush()
        assert error.value.orig.sqlstate == "23503"
        await session.rollback()


@pytest.mark.skipif(
    not os.getenv("TEST_POSTGRES_DB"), reason="requires a migrated test database"
)
@pytest.mark.asyncio
async def test_topic_source():
    settings = Settings(_env_file=None, postgres_db=os.environ["TEST_POSTGRES_DB"])
    async with open_database(settings) as factory, factory() as session:
        chat = TelegramSourceModel(chat_id=-500)
        topic = TelegramSourceModel(
            chat_id=-500, topic_id=7, theme=ThemeModel(name="test-topic")
        )
        session.add_all([chat, topic])
        await session.flush()
        assert (chat.topic_key, topic.topic_key) == (0, 7)

        def message(number, topic_id):
            return TelegramMessageModel(
                chat_id=-500,
                message_id=number,
                topic_id=topic_id,
                sender_id=999,
                sent_at=datetime.now(UTC),
                text="sample",
                text_hash=b"sample",
            )

        session.add_all([message(1, None), message(2, 7)])
        await session.flush()
        rows = await session.scalars(
            select(TelegramMessageModel)
            .options(joinedload(TelegramMessageModel.source))
            .where(TelegramMessageModel.chat_id == -500)
            .order_by(TelegramMessageModel.message_id)
        )
        assert [row.source for row in rows] == [chat, topic]
        session.add(message(3, 8))
        with pytest.raises(IntegrityError) as error:
            await session.flush()
        assert error.value.orig.sqlstate == "23503"
        await session.rollback()
