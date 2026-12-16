from datetime import date
from decimal import Decimal
from typing import Protocol

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.cash.models.cash import CashMovement
from app.shared.dates import local_day_range


class CashRepository(Protocol):
    async def summarize(self, store_id: int, day: date) -> tuple[Decimal, Decimal]: ...


class SqlAlchemyCashRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def summarize(self, store_id: int, day: date) -> tuple[Decimal, Decimal]:
        start, end = local_day_range(day)
        row = (
            await self.session.execute(
                select(
                    func.coalesce(
                        func.sum(
                            case(
                                (CashMovement.movement_type == "income", CashMovement.amount),
                                else_=0,
                            )
                        ),
                        0,
                    ),
                    func.coalesce(
                        func.sum(
                            case(
                                (CashMovement.movement_type == "expense", CashMovement.amount),
                                else_=0,
                            )
                        ),
                        0,
                    ),
                ).where(
                    CashMovement.store_id == store_id,
                    CashMovement.recorded_at >= start,
                    CashMovement.recorded_at < end,
                )
            )
        ).one()
        return Decimal(row[0]), Decimal(row[1])
