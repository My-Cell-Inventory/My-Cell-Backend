from datetime import date
from typing import Protocol

from app.modules.sales.schemas.responses import SaleSummaryResponse
from app.shared.security.context import UserContext


class SalesService(Protocol):
    async def list_daily(
        self, context: UserContext, requested_store_id: int | None, day: date
    ) -> list[SaleSummaryResponse]: ...
