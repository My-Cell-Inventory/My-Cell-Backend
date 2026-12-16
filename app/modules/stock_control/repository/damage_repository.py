from datetime import date
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.stock_control.models.damage import Damage


class DamageRepository(Protocol):
    async def list_by_store(self, store_id: int | None, day: date | None) -> list[Damage]: ...


class SqlAlchemyDamageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_by_store(self, store_id: int | None, day: date | None) -> list[Damage]:
        query = select(Damage).where(Damage.deleted_at.is_(None))
        if store_id is not None:
            query = query.where(Damage.store_id == store_id)
        if day is not None:
            query = query.where(Damage.damage_date == day)
        return list(await self.session.scalars(query.order_by(Damage.recorded_at.desc())))
