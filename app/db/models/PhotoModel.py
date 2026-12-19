from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel

if TYPE_CHECKING:
    from .ResumePhotoModel import ResumePhotoModel
    from .UserModel import UserModel


class PhotoModel(BaseModel):
    __tablename__ = "photos"
    __table_args__ = (UniqueConstraint("id", "user_id"),)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE")
    )
    data: Mapped[bytes] = mapped_column()

    user: Mapped["UserModel"] = relationship(back_populates="photos", lazy="raise")
    resume_links: Mapped[list["ResumePhotoModel"]] = relationship(
        back_populates="photo",
        lazy="raise",
        passive_deletes="all",
        primaryjoin="and_(foreign(ResumePhotoModel.photo_id) == PhotoModel.id, ResumePhotoModel.user_id == PhotoModel.user_id)",
    )
