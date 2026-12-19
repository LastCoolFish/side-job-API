from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKeyConstraint,
    Index,
    Text,
    UniqueConstraint,
)
from sqlalchemy import text as sql
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel
from .enums import MessageEventKind, enum_type

if TYPE_CHECKING:
    from .OpenRouterRequestModel import OpenRouterRequestModel
    from .TelegramMessageModel import TelegramMessageModel


class TelegramMessageEventModel(BaseModel):
    __tablename__ = "telegram_message_events"
    __table_args__ = (
        UniqueConstraint(
            "chat_id",
            "event_message_id",
            name="telegram_message_events_chat_id_event_message_id_key",
        ),
        Index("ix_event_history", "chat_id", "message_id", "occurred_at"),
        Index(
            "uq_deleted_message",
            "chat_id",
            "message_id",
            unique=True,
            postgresql_where=sql("kind = 'deleted'"),
        ),
        ForeignKeyConstraint(
            ["chat_id", "message_id"],
            ["telegram_messages.chat_id", "telegram_messages.message_id"],
        ),
        CheckConstraint(
            "(kind = 'reply') = (event_message_id IS NOT NULL)", name="reply_id"
        ),
        CheckConstraint("kind = 'deleted' OR text IS NOT NULL", name="event_text"),
    )
    chat_id: Mapped[int] = mapped_column(BigInteger)
    message_id: Mapped[int] = mapped_column(BigInteger)
    kind: Mapped[MessageEventKind] = mapped_column(enum_type(MessageEventKind))
    event_message_id: Mapped[int | None] = mapped_column(BigInteger)
    actor_id: Mapped[int | None] = mapped_column(BigInteger)
    text: Mapped[str | None] = mapped_column(Text)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=sql("clock_timestamp()")
    )
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    message: Mapped["TelegramMessageModel"] = relationship(
        back_populates="events", lazy="raise"
    )
    requests: Mapped[list["OpenRouterRequestModel"]] = relationship(
        back_populates="event", lazy="raise", passive_deletes="all"
    )
