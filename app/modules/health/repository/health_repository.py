from typing import Protocol

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


class HealthRepository(Protocol):
    async def check_database(self) -> None: ...


class SqlAlchemyHealthRepository:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

    async def check_database(self) -> None:
        async with self.engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
