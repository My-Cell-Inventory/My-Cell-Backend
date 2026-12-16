from datetime import date

from app.modules.cash.repository.cash_repository import CashRepository
from app.modules.cash.schemas.responses import CashSummaryResponse
from app.shared.security.context import UserContext
from app.shared.security.dependencies import resolve_store_scope


class CashServiceImpl:
    def __init__(self, repository: CashRepository) -> None:
        self.repository = repository

    async def summarize(
        self, context: UserContext, requested_store_id: int | None, day: date
    ) -> list[CashSummaryResponse]:
        store_id = resolve_store_scope(context, requested_store_id)
        if store_id is None:
            return []
        income, expenses = await self.repository.summarize(store_id, day)
        return [
            CashSummaryResponse(
                fecha=day,
                store_id=store_id,
                ingresos=income,
                egresos=expenses,
                saldo_esperado=income - expenses,
            )
        ]
