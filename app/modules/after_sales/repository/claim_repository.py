from datetime import date
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.after_sales.models.claim import Claim
from app.modules.sales.models.sales import Sale
from app.shared.dates import local_day_range


class ClaimRepository(Protocol):
    async def list_by_store_and_date(self, store_id: int, day: date) -> list[Claim]: ...


class SqlAlchemyClaimRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_by_store_and_date(self, store_id: int, day: date) -> list[Claim]:
        start, end = local_day_range(day)
        query = (
            select(Claim)
            .join(Sale, Sale.sale_number == Claim.sale_number)
            .where(
                Sale.store_id == store_id,
                Claim.recorded_at >= start,
                Claim.recorded_at < end,
                Claim.deleted_at.is_(None),
            )
            .order_by(Claim.recorded_at.desc())
        )
        return list(await self.session.scalars(query))
