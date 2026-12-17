from datetime import date

from app.modules.reports.repository.daily_report_repository import DailyReportRepository
from app.modules.reports.schemas.responses import DailyReportResponse
from app.shared.security.context import UserContext
from app.shared.security.dependencies import resolve_store_scope


class DailyReportServiceImpl:
    def __init__(self, repository: DailyReportRepository) -> None:
        self.repository = repository

    async def execute(
        self, context: UserContext, requested_store_id: int | None, day: date
    ) -> list[DailyReportResponse]:
        store_id = resolve_store_scope(context, requested_store_id)
        if store_id is None:
            return []
        totals = await self.repository.get_daily(store_id, day)
        return [
            DailyReportResponse(
                fecha=day,
                store_id=store_id,
                ventas=int(totals["sales_count"]),
                unidades_vendidas=int(totals["units_sold"]),
                total_ventas=totals["sales_total"],
                ingresos_caja=totals["cash_income"],
                egresos_caja=totals["cash_expenses"],
            )
        ]
