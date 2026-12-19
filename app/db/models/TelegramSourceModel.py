from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Computed,
    DateTime,
    ForeignKey,
    Text,
)
from sqlalchemy import text as sql
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.schema import conv

from .BaseModels import Base

if TYPE_CHECKING:
    from .TelegramMessageModel import TelegramMessageModel
    from .ThemeModel import ThemeModel


class TelegramSourceModel(Base):
    __tablename__ = "telegram_sources"

    chat_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    __table_args__ = (
        CheckConstraint(
            "topic_id IS NULL OR topic_id > 0", name=conv("ck_source_topic_id")
        ),
    )
    topic_id: Mapped[int | None] = mapped_column(BigInteger)
    topic_key: Mapped[int] = mapped_column(
        BigInteger,
        Computed("COALESCE(topic_id, (0)::bigint)", persisted=True),
        primary_key=True,
    )
    theme_name: Mapped[str | None] = mapped_column(
        Text, ForeignKey("themes.name", name="telegram_sources_theme_name_fkey")
    )
    name: Mapped[str | None] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(Text)
    channel_type: Mapped[str | None] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(server_default=sql("true"))
    is_accessible: Mapped[bool | None] = mapped_column()
    access_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    theme: Mapped["ThemeModel | None"] = relationship(
        back_populates="sources", lazy="raise"
    )
    messages: Mapped[list["TelegramMessageModel"]] = relationship(
        back_populates="source", lazy="raise", viewonly=True
    )
