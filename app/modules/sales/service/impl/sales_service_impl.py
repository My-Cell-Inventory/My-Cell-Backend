from datetime import date

from app.modules.sales.repository.sale_repository import SaleRepository
from app.modules.sales.schemas.responses import SaleSummaryResponse
from app.shared.security.context import UserContext
from app.shared.security.dependencies import resolve_store_scope


class SalesServiceImpl:
    def __init__(self, repository: SaleRepository) -> None:
        self.repository = repository

    async def list_daily(
        self, context: UserContext, requested_store_id: int | None, day: date
    ) -> list[SaleSummaryResponse]:
        store_id = resolve_store_scope(context, requested_store_id)
        rows = await self.repository.list_daily(store_id, day)
        return [
            SaleSummaryResponse(
                sale_number=sale.sale_number,
                store_id=sale.store_id,
                sold_at=sale.sold_at,
                payment_method_id=sale.payment_method_id,
                total=total,
            )
            for sale, total in rows
        ]
