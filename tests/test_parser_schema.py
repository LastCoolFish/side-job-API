import os
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError

from app.core.config import Settings
from app.db.engine import open_database
from app.db.models import (
    OpenRouterRateLimitModel,
    OpenRouterRequestModel,
    TelegramMessageEventModel,
    TelegramMessageModel,
    TelegramSourceModel,
)
from app.db.models.enums import MessageEventKind, RequestStatus

pytestmark = [
    pytest.mark.asyncio,
    pytest.mark.skipif(
        not os.getenv("TEST_POSTGRES_DB"), reason="requires a migrated test database"
    ),
]


async def test_queue_versions():
    settings = Settings(_env_file=None, postgres_db=os.environ["TEST_POSTGRES_DB"])
    async with open_database(settings) as factory, factory() as session:
        now = datetime.now(UTC)
        session.add(TelegramSourceModel(chat_id=-900))
        await session.flush()
        session.add(
            TelegramMessageModel(
                chat_id=-900,
                message_id=1,
                sender_id=1,
                sent_at=now,
                text="original",
                text_hash=b"test",
            )
        )
        await session.flush()
        edits = [
            TelegramMessageEventModel(
                chat_id=-900,
                message_id=1,
                kind=MessageEventKind.EDITED,
                text=body,
                occurred_at=now,
            )
            for body in ("first", "second")
        ]
        session.add_all(edits)
        await session.flush()

        def request(event_id):
            return OpenRouterRequestModel(
                chat_id=-900,
                message_id=1,
                event_id=event_id,
                input_text="sample",
                model="test",
                prompt_version="v1",
                status=RequestStatus.PENDING,
                created_at=now,
                next_attempt_at=now,
            )

        session.add_all([request(None), request(edits[0].id), request(edits[1].id)])
        await session.flush()
        rows = (
            await session.scalars(
                select(OpenRouterRequestModel).where(
                    OpenRouterRequestModel.chat_id == -900
                )
            )
        ).all()
        assert {r.event_id for r in rows} == {None, edits[0].id, edits[1].id}
        assert all(r.next_attempt_at == now for r in rows)
        for event_id, code in [
            (None, "23505"),
            (edits[0].id, "23505"),
            (uuid4(), "23503"),
        ]:
            with pytest.raises(IntegrityError) as err:
                async with session.begin_nested():
                    session.add(request(event_id))
                    await session.flush()
            assert err.value.orig.sqlstate == code


async def test_shared_rate_limit():
    settings = Settings(_env_file=None, postgres_db=os.environ["TEST_POSTGRES_DB"])
    async with open_database(settings) as factory, factory() as session:
        row = (
            await session.scalars(select(OpenRouterRateLimitModel).with_for_update())
        ).one()
        assert row.singleton is True
        for statement, code in [
            ("INSERT INTO openrouter_rate_limit DEFAULT VALUES", "23505"),
            ("INSERT INTO openrouter_rate_limit (singleton) VALUES (false)", "23514"),
            ("UPDATE openrouter_rate_limit SET daily_count=-1", "23514"),
        ]:
            with pytest.raises(IntegrityError) as err:
                async with session.begin_nested():
                    await session.execute(text(statement))
            assert err.value.orig.sqlstate == code
        now = datetime.now(UTC)
        row.recent = [now]
        row.blocked_until = now
        await session.flush()
        await session.refresh(row)
        assert row.recent == [now] and row.blocked_until == now
