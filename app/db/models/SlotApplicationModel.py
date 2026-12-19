from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import Base, TimestampMixin

if TYPE_CHECKING:
    from .UserModel import UserModel
    from .VacancySlotModel import VacancySlotModel


class SlotApplicationModel(TimestampMixin, Base):
    __tablename__ = "slot_applications"

    slot_id: Mapped[UUID] = mapped_column(
        ForeignKey("vacancy_slots.id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True,
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True
    )
    status: Mapped[str] = mapped_column(Text)

    slot: Mapped["VacancySlotModel"] = relationship(
        back_populates="applications", lazy="raise"
    )
    user: Mapped["UserModel"] = relationship(
        back_populates="applications", lazy="raise"
    )
