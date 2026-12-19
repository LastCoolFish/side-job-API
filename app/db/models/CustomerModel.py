from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel

if TYPE_CHECKING:
    from .ContactModel import ContactModel
    from .VacancyModel import VacancyModel


class CustomerModel(BaseModel):
    __tablename__ = "customers"

    contact_id: Mapped[UUID] = mapped_column(
        ForeignKey("contacts.id", ondelete="CASCADE", onupdate="CASCADE")
    )
    name: Mapped[str | None] = mapped_column(Text)

    contact: Mapped["ContactModel"] = relationship(
        back_populates="customers", lazy="raise"
    )
    vacancies: Mapped[list["VacancyModel"]] = relationship(
        back_populates="customer", lazy="raise", passive_deletes="all"
    )
