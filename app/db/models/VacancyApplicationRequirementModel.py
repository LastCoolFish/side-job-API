from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import Base

if TYPE_CHECKING:
    from .VacancyModel import VacancyModel


class VacancyApplicationRequirementModel(Base):
    __tablename__ = "vacancy_application_requirements"

    vacancy_id: Mapped[UUID] = mapped_column(
        ForeignKey("vacancies.id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True,
    )
    full_name_required: Mapped[bool | None] = mapped_column()
    age_required: Mapped[bool | None] = mapped_column()
    phone_required: Mapped[bool | None] = mapped_column()
    photos_required: Mapped[bool | None] = mapped_column()
    experience_required: Mapped[bool | None] = mapped_column()
    keyword: Mapped[str | None] = mapped_column(Text)
    height_required: Mapped[bool | None] = mapped_column()
    clothing_size_required: Mapped[bool | None] = mapped_column()
    details: Mapped[str | None] = mapped_column(Text)

    vacancy: Mapped["VacancyModel"] = relationship(
        back_populates="requirements", lazy="raise"
    )
