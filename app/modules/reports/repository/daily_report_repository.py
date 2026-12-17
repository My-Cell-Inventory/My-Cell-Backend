from datetime import date
from decimal import Decimal
from typing import Protocol

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.cash.models.cash import CashMovement
from app.modules.sales.models.sales import Sale, SaleLine
from app.shared.dates import local_day_range


class DailyReportRepository(Protocol):
    async def get_daily(self, store_id: int, day: date) -> dict[str, Decimal | int]: ...


class SqlAlchemyDailyReportRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_daily(self, store_id: int, day: date) -> dict[str, Decimal | int]:
        start, end = local_day_range(day)
        sales_row = (
            await self.session.execute(
                select(
                    func.count(func.distinct(Sale.sale_number)),
                    func.coalesce(func.sum(SaleLine.quantity), 0),
                    func.coalesce(func.sum(SaleLine.quantity * SaleLine.unit_price), 0),
                )
                .select_from(Sale)
                .outerjoin(SaleLine, SaleLine.sale_number == Sale.sale_number)
                .where(
                    Sale.store_id == store_id,
                    Sale.sold_at >= start,
                    Sale.sold_at < end,
                    Sale.voided_at.is_(None),
                )
            )
        ).one()
        cash_row = (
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
        return {
            "sales_count": int(sales_row[0]),
            "units_sold": int(sales_row[1]),
            "sales_total": Decimal(sales_row[2]),
            "cash_income": Decimal(cash_row[0]),
            "cash_expenses": Decimal(cash_row[1]),
        }
