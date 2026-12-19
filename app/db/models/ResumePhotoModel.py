from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import Base

if TYPE_CHECKING:
    from .PhotoModel import PhotoModel
    from .ResumeModel import ResumeModel


class ResumePhotoModel(Base):
    __tablename__ = "resume_photos"
    __table_args__ = (
        UniqueConstraint("resume_id", "position"),
        ForeignKeyConstraint(
            ["resume_id", "user_id"],
            ["resumes.id", "resumes.user_id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        ForeignKeyConstraint(
            ["photo_id", "user_id"],
            ["photos.id", "photos.user_id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        CheckConstraint("position >= 0", name="position"),
    )
    resume_id: Mapped[UUID] = mapped_column(primary_key=True)
    photo_id: Mapped[UUID] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column()
    position: Mapped[int] = mapped_column()

    resume: Mapped["ResumeModel"] = relationship(
        back_populates="photo_links", lazy="raise"
    )
    photo: Mapped["PhotoModel"] = relationship(
        back_populates="resume_links",
        lazy="raise",
        primaryjoin="and_(foreign(ResumePhotoModel.photo_id) == PhotoModel.id, ResumePhotoModel.user_id == PhotoModel.user_id)",
    )
