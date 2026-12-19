from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel
from .enums import UserEventType, enum_type

if TYPE_CHECKING:
    from .UserModel import UserModel
    from .VacancyModel import VacancyModel


class UserEventModel(BaseModel):
    __tablename__ = "user_events"
    __table_args__ = (
        CheckConstraint(
            "duration_seconds IS NULL OR (event_type = 'vacancy_view_ended' AND duration_seconds >= 0)",
            name="duration_seconds",
        ),
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE")
    )
    vacancy_id: Mapped[UUID] = mapped_column(
        ForeignKey("vacancies.id", ondelete="CASCADE", onupdate="CASCADE")
    )
    event_type: Mapped[UserEventType] = mapped_column(enum_type(UserEventType))
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duration_seconds: Mapped[int | None] = mapped_column()

    user: Mapped["UserModel"] = relationship(back_populates="events", lazy="raise")
    vacancy: Mapped["VacancyModel"] = relationship(
        back_populates="events", lazy="raise"
    )
