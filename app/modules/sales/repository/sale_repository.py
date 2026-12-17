from datetime import date
from decimal import Decimal
from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.sales.models.sales import Sale, SaleLine
from app.shared.dates import local_day_range


class SaleRepository(Protocol):
    async def list_daily(self, store_id: int | None, day: date) -> list[tuple[Sale, Decimal]]: ...


class SqlAlchemySaleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_daily(self, store_id: int | None, day: date) -> list[tuple[Sale, Decimal]]:
        start, end = local_day_range(day)
        query = (
            select(Sale, func.coalesce(func.sum(SaleLine.quantity * SaleLine.unit_price), 0))
            .outerjoin(SaleLine, SaleLine.sale_number == Sale.sale_number)
            .where(Sale.sold_at >= start, Sale.sold_at < end, Sale.voided_at.is_(None))
            .group_by(Sale.sale_number)
            .order_by(Sale.sold_at.desc())
        )
        if store_id is not None:
            query = query.where(Sale.store_id == store_id)
        return [(row[0], Decimal(str(row[1]))) for row in (await self.session.execute(query)).all()]
