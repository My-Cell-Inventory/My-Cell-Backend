from datetime import date
from typing import Protocol

from app.modules.cash.schemas.responses import CashSummaryResponse
from app.shared.security.context import UserContext


class CashService(Protocol):
    async def summarize(
        self, context: UserContext, requested_store_id: int | None, day: date
    ) -> list[CashSummaryResponse]: ...
