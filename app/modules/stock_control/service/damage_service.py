from datetime import date
from typing import Protocol

from app.modules.stock_control.schemas.responses import DamageResponse
from app.shared.security.context import UserContext


class DamageService(Protocol):
    async def list_damages(
        self,
        context: UserContext,
        requested_store_id: int | None,
        day: date | None,
    ) -> list[DamageResponse]: ...
