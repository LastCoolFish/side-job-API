from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    SmallInteger,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel, TimestampMixin
from .enums import VacancyStatus, enum_type

if TYPE_CHECKING:
    from .CustomerModel import CustomerModel
    from .TelegramMessageModel import TelegramMessageModel
    from .ThemeModel import ThemeModel
    from .UserEventModel import UserEventModel
    from .VacancyApplicationRequirementModel import VacancyApplicationRequirementModel
    from .VacancyContactModel import VacancyContactModel
    from .VacancySlotModel import VacancySlotModel


class VacancyModel(TimestampMixin, BaseModel):
    __tablename__ = "vacancies"
    __table_args__ = (
        ForeignKeyConstraint(
            ["source_chat_id", "source_message_id"],
            ["telegram_messages.chat_id", "telegram_messages.message_id"],
        ),
        CheckConstraint(
            "(source_chat_id IS NULL) = (source_message_id IS NULL)",
            name="source_chat_id",
        ),
        CheckConstraint(
            "age_min > 0 AND age_max > 0 AND age_max >= age_min", name="age_min"
        ),
        CheckConstraint(
            "height_min_cm > 0 AND height_max_cm > 0 AND height_max_cm >= height_min_cm",
            name="height_min_cm",
        ),
        CheckConstraint(
            "clothing_size_min > 0 AND clothing_size_max > 0 AND clothing_size_max >= clothing_size_min",
            name="clothing_size_min",
        ),
    )
    source_chat_id: Mapped[int | None] = mapped_column(BigInteger)
    source_message_id: Mapped[int | None] = mapped_column(BigInteger)
    customer_id: Mapped[UUID] = mapped_column(
        ForeignKey("customers.id", ondelete="CASCADE", onupdate="CASCADE")
    )
    theme_name: Mapped[str | None] = mapped_column(
        Text, ForeignKey("themes.name", ondelete="RESTRICT", onupdate="RESTRICT")
    )
    status: Mapped[VacancyStatus] = mapped_column(enum_type(VacancyStatus))
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text)
    age_min: Mapped[int | None] = mapped_column(SmallInteger)
    age_max: Mapped[int | None] = mapped_column(SmallInteger)
    height_min_cm: Mapped[int | None] = mapped_column(SmallInteger)
    height_max_cm: Mapped[int | None] = mapped_column(SmallInteger)
    clothing_size_min: Mapped[int | None] = mapped_column()
    clothing_size_max: Mapped[int | None] = mapped_column()
    gender_requirement: Mapped[str | None] = mapped_column(Text)
    dress_code: Mapped[str | None] = mapped_column(Text)
    conditions: Mapped[str | None] = mapped_column(Text)
    medical_book_required: Mapped[bool | None] = mapped_column()

    source: Mapped["TelegramMessageModel | None"] = relationship(
        back_populates="vacancies", lazy="raise"
    )
    customer: Mapped["CustomerModel"] = relationship(
        back_populates="vacancies", lazy="raise"
    )
    theme: Mapped["ThemeModel | None"] = relationship(
        back_populates="vacancies", lazy="raise"
    )
    slots: Mapped[list["VacancySlotModel"]] = relationship(
        back_populates="vacancy", lazy="raise", passive_deletes="all"
    )
    contact_links: Mapped[list["VacancyContactModel"]] = relationship(
        back_populates="vacancy", lazy="raise", passive_deletes="all"
    )
    requirements: Mapped["VacancyApplicationRequirementModel | None"] = relationship(
        back_populates="vacancy", lazy="raise", passive_deletes="all"
    )
    events: Mapped[list["UserEventModel"]] = relationship(
        back_populates="vacancy", lazy="raise", passive_deletes="all"
    )
