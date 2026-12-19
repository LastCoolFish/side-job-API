from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Computed,
    DateTime,
    ForeignKeyConstraint,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import Base

if TYPE_CHECKING:
    from .OpenRouterRequestModel import OpenRouterRequestModel
    from .TelegramMessageEventModel import TelegramMessageEventModel
    from .TelegramSourceModel import TelegramSourceModel
    from .VacancyModel import VacancyModel


class TelegramMessageModel(Base):
    __tablename__ = "telegram_messages"
    __table_args__ = (
        ForeignKeyConstraint(
            ["chat_id", "topic_key"],
            ["telegram_sources.chat_id", "telegram_sources.topic_key"],
            name="fk_message_source",
        ),
        CheckConstraint("sender_id IS NOT NULL AND sender_id > 0", name="sender_id"),
    )

    chat_id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=False,
    )
    message_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    topic_id: Mapped[int | None] = mapped_column(BigInteger)
    topic_key: Mapped[int] = mapped_column(
        BigInteger,
        Computed("COALESCE(topic_id, (0)::bigint)", persisted=True),
        nullable=True,
    )
    sender_id: Mapped[int] = mapped_column(
        BigInteger,
    )
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    text: Mapped[str] = mapped_column(Text)
    text_hash: Mapped[bytes] = mapped_column(index=True)

    source: Mapped["TelegramSourceModel"] = relationship(
        back_populates="messages", lazy="raise", viewonly=True
    )
    events: Mapped[list["TelegramMessageEventModel"]] = relationship(
        back_populates="message", lazy="raise", passive_deletes="all"
    )
    requests: Mapped[list["OpenRouterRequestModel"]] = relationship(
        back_populates="message", lazy="raise", passive_deletes="all"
    )
    vacancies: Mapped[list["VacancyModel"]] = relationship(
        back_populates="source", lazy="raise", passive_deletes="all"
    )
