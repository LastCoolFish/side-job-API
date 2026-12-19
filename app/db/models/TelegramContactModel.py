from sqlalchemy import BigInteger, CheckConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column

from .BaseModels import Base


class TelegramContactModel(Base):
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    __tablename__ = "telegram_contacts"
    __table_args__ = (
        CheckConstraint("btrim(first_name) <> ''", name="first_name"),
        CheckConstraint(
            "NULLIF(btrim(phone), '') IS NOT NULL OR username IS NOT NULL",
            name="phone_or_username",
        ),
        CheckConstraint(
            "username LIKE '@_%' AND username = btrim(username)",
            name="username",
        ),
    )

    first_name: Mapped[str] = mapped_column(Text)
    last_name: Mapped[str | None] = mapped_column(Text)
    phone: Mapped[str | None] = mapped_column(Text)
    username: Mapped[str | None] = mapped_column(Text)
