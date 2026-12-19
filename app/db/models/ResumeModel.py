from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import BaseModel

if TYPE_CHECKING:
    from .ResumePhotoModel import ResumePhotoModel
    from .ThemeModel import ThemeModel
    from .UserModel import UserModel


class ResumeModel(BaseModel):
    __tablename__ = "resumes"
    __table_args__ = (UniqueConstraint("id", "user_id"),)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE")
    )
    theme_name: Mapped[str | None] = mapped_column(
        Text, ForeignKey("themes.name", ondelete="RESTRICT", onupdate="RESTRICT")
    )
    experience: Mapped[str | None] = mapped_column(Text)

    user: Mapped["UserModel"] = relationship(back_populates="resumes", lazy="raise")
    theme: Mapped["ThemeModel | None"] = relationship(
        back_populates="resumes", lazy="raise"
    )
    photo_links: Mapped[list["ResumePhotoModel"]] = relationship(
        back_populates="resume", lazy="raise", passive_deletes="all"
    )
