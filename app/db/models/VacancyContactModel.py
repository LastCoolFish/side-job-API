from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import Base
from .enums import ContactRole, enum_type

if TYPE_CHECKING:
    from .ContactModel import ContactModel
    from .VacancyModel import VacancyModel


class VacancyContactModel(Base):
    __tablename__ = "vacancy_contacts"

    vacancy_id: Mapped[UUID] = mapped_column(
        ForeignKey("vacancies.id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True,
    )
    contact_id: Mapped[UUID] = mapped_column(
        ForeignKey("contacts.id", ondelete="CASCADE", onupdate="CASCADE"),
        primary_key=True,
    )
    role: Mapped[ContactRole | None] = mapped_column(enum_type(ContactRole))

    vacancy: Mapped["VacancyModel"] = relationship(
        back_populates="contact_links", lazy="raise"
    )
    contact: Mapped["ContactModel"] = relationship(
        back_populates="vacancy_links", lazy="raise"
    )
