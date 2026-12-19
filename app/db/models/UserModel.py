from typing import TYPE_CHECKING

from sqlalchemy import BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel

if TYPE_CHECKING:
    from .PhotoModel import PhotoModel
    from .ProfileModel import ProfileModel
    from .ResumeModel import ResumeModel
    from .SlotApplicationModel import SlotApplicationModel
    from .UserEventModel import UserEventModel


class UserModel(BaseModel):
    __tablename__ = "users"

    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True)

    profile: Mapped["ProfileModel | None"] = relationship(
        back_populates="user", lazy="raise", passive_deletes="all"
    )
    resumes: Mapped[list["ResumeModel"]] = relationship(
        back_populates="user", lazy="raise", passive_deletes="all"
    )
    photos: Mapped[list["PhotoModel"]] = relationship(
        back_populates="user", lazy="raise", passive_deletes="all"
    )
    applications: Mapped[list["SlotApplicationModel"]] = relationship(
        back_populates="user", lazy="raise", passive_deletes="all"
    )
    events: Mapped[list["UserEventModel"]] = relationship(
        back_populates="user", lazy="raise", passive_deletes="all"
    )
