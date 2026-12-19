from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Text,
    UniqueConstraint,
)
from sqlalchemy import text as sql
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel
from .enums import RequestStatus, enum_type

if TYPE_CHECKING:
    from .TelegramMessageEventModel import TelegramMessageEventModel
    from .TelegramMessageModel import TelegramMessageModel


class OpenRouterRequestModel(BaseModel):
    __tablename__ = "openrouter_requests"
    __table_args__ = (
        UniqueConstraint(
            "chat_id", "message_id", "event_id", postgresql_nulls_not_distinct=True
        ),
        Index(None, "status", "created_at"),
        ForeignKeyConstraint(
            ["chat_id", "message_id"],
            ["telegram_messages.chat_id", "telegram_messages.message_id"],
        ),
        CheckConstraint("attempts >= 0", name="attempts"),
        CheckConstraint("input_tokens >= 0", name="input_tokens"),
        CheckConstraint("output_tokens >= 0", name="output_tokens"),
    )
    chat_id: Mapped[int] = mapped_column(BigInteger)
    message_id: Mapped[int] = mapped_column(BigInteger)
    event_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("telegram_message_events.id")
    )
    input_text: Mapped[str] = mapped_column(Text)
    model: Mapped[str] = mapped_column(Text)
    prompt_version: Mapped[str] = mapped_column(Text)
    status: Mapped[RequestStatus] = mapped_column(enum_type(RequestStatus))
    response: Mapped[dict[str, Any] | None] = mapped_column(JSONB(none_as_null=True))
    error: Mapped[str | None] = mapped_column(Text)
    attempts: Mapped[int] = mapped_column(server_default=sql("0"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    next_attempt_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    input_tokens: Mapped[int | None] = mapped_column()
    output_tokens: Mapped[int | None] = mapped_column()

    message: Mapped["TelegramMessageModel"] = relationship(
        back_populates="requests", lazy="raise"
    )
    event: Mapped["TelegramMessageEventModel | None"] = relationship(
        back_populates="requests", lazy="raise"
    )
