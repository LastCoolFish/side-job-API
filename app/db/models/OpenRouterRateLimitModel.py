from datetime import date, datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, text, true
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from .BaseModels import Base


class OpenRouterRateLimitModel(Base):
    __tablename__ = "openrouter_rate_limit"
    __table_args__ = (
        CheckConstraint("singleton = true", name="singleton"),
        CheckConstraint("daily_count >= 0", name="daily_count"),
    )

    singleton: Mapped[bool] = mapped_column(primary_key=True, server_default=true())
    day_utc: Mapped[date | None] = mapped_column()
    daily_count: Mapped[int] = mapped_column(BigInteger, server_default=text("0"))
    recent: Mapped[list[datetime]] = mapped_column(
        ARRAY(DateTime(timezone=True)), server_default=text("'{}'::timestamptz[]")
    )
    blocked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
