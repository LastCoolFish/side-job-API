from sqlalchemy.types import UserDefinedType


class Point(UserDefinedType[tuple[float, float]]):
    """PostgreSQL POINT, передаваемый asyncpg как пара (долгота, широта)."""

    cache_ok = True

    def get_col_spec(self, **kw) -> str:
        return "POINT"
