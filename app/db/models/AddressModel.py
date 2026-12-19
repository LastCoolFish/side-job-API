from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel
from .types import Point

if TYPE_CHECKING:
    from .ProfileModel import ProfileModel
    from .VacancySlotModel import VacancySlotModel


class AddressModel(BaseModel):
    __tablename__ = "addresses"
    __table_args__ = (
        CheckConstraint(
            "location IS NULL OR (location[0] BETWEEN -180 AND 180 AND location[1] BETWEEN -90 AND 90)",
            name="location",
        ),
    )
    formatted_address: Mapped[str] = mapped_column(Text)
    location: Mapped[tuple[float, float] | None] = mapped_column(Point())

    slots: Mapped[list["VacancySlotModel"]] = relationship(
        back_populates="address", lazy="raise", passive_deletes="all"
    )
    profiles: Mapped["ProfileModel | None"] = relationship(
        back_populates="home", lazy="raise", passive_deletes="all"
    )
