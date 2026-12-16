from datetime import date
from typing import Protocol

from app.modules.after_sales.schemas.responses import ClaimResponse
from app.shared.security.context import UserContext


class ClaimsService(Protocol):
    async def history(
        self, context: UserContext, requested_store_id: int | None, day: date
    ) -> list[ClaimResponse]: ...
