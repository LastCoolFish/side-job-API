from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, CheckConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel

if TYPE_CHECKING:
    from .CustomerModel import CustomerModel
    from .VacancyContactModel import VacancyContactModel


class ContactModel(BaseModel):
    __tablename__ = "contacts"
    __table_args__ = (
        CheckConstraint(
            "NULLIF(btrim(phone), '') IS NOT NULL OR NULLIF(btrim(email), '') IS NOT NULL OR telegram_user_id IS NOT NULL OR telegram_username IS NOT NULL",
            name="contact_method",
        ),
        CheckConstraint("telegram_username LIKE '@_%'", name="telegram_username"),
    )
    display_name: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(Text)
    email: Mapped[str | None] = mapped_column(Text)
    telegram_user_id: Mapped[int | None] = mapped_column(BigInteger)
    telegram_username: Mapped[str | None] = mapped_column(Text)

    customers: Mapped[list["CustomerModel"]] = relationship(
        back_populates="contact", lazy="raise", passive_deletes="all"
    )
    vacancy_links: Mapped[list["VacancyContactModel"]] = relationship(
        back_populates="contact", lazy="raise", passive_deletes="all"
    )
