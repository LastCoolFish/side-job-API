from typing import TYPE_CHECKING

from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import Base

if TYPE_CHECKING:
    from .ResumeModel import ResumeModel
    from .TelegramSourceModel import TelegramSourceModel
    from .VacancyModel import VacancyModel


class ThemeModel(Base):
    __tablename__ = "themes"
    name: Mapped[str] = mapped_column(Text, primary_key=True)
    sources: Mapped[list["TelegramSourceModel"]] = relationship(
        back_populates="theme", lazy="raise", passive_deletes="all"
    )

    vacancies: Mapped[list["VacancyModel"]] = relationship(
        back_populates="theme", lazy="raise", passive_deletes="all"
    )
    resumes: Mapped[list["ResumeModel"]] = relationship(
        back_populates="theme", lazy="raise", passive_deletes="all"
    )
