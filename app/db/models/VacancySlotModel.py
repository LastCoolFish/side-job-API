from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    CHAR,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel

if TYPE_CHECKING:
    from .AddressModel import AddressModel
    from .SlotApplicationModel import SlotApplicationModel
    from .VacancyModel import VacancyModel


class VacancySlotModel(BaseModel):
    __tablename__ = "vacancy_slots"
    __table_args__ = (
        CheckConstraint("ends_at > starts_at", name="ends_at"),
        CheckConstraint("capacity > 0", name="capacity"),
        CheckConstraint("hourly_rate >= 0", name="hourly_rate"),
        CheckConstraint("shift_rate >= 0", name="shift_rate"),
        CheckConstraint("overtime_rate >= 0", name="overtime_rate"),
    )
    vacancy_id: Mapped[UUID] = mapped_column(
        ForeignKey("vacancies.id", ondelete="CASCADE", onupdate="CASCADE")
    )
    address_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("addresses.id", ondelete="RESTRICT", onupdate="RESTRICT")
    )
    work_date: Mapped[date | None] = mapped_column()
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    capacity: Mapped[int | None] = mapped_column()
    hourly_rate: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    shift_rate: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    overtime_rate: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    currency: Mapped[str | None] = mapped_column(CHAR(3))
    payment_details: Mapped[str | None] = mapped_column(Text)
    payment_type: Mapped[str | None] = mapped_column(Text)
    details: Mapped[str | None] = mapped_column(Text)

    vacancy: Mapped["VacancyModel"] = relationship(back_populates="slots", lazy="raise")
    address: Mapped["AddressModel | None"] = relationship(
        back_populates="slots", lazy="raise"
    )
    applications: Mapped[list["SlotApplicationModel"]] = relationship(
        back_populates="slot", lazy="raise", passive_deletes="all"
    )
