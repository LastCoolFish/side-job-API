from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, SmallInteger, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .BaseModels import Base

if TYPE_CHECKING:
    from .AddressModel import AddressModel
    from .UserModel import UserModel


class ProfileModel(Base):
    __tablename__ = "profiles"
    __table_args__ = (CheckConstraint("age > 0", name="age"),)
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), primary_key=True
    )
    full_name: Mapped[str | None] = mapped_column(Text)
    age: Mapped[int | None] = mapped_column(SmallInteger)
    phone: Mapped[str | None] = mapped_column(Text)
    home_id: Mapped[UUID | None] = mapped_column(ForeignKey("addresses.id"))

    user: Mapped["UserModel"] = relationship(back_populates="profile", lazy="raise")
    home: Mapped["AddressModel | None"] = relationship(
        back_populates="profiles", lazy="raise"
    )
