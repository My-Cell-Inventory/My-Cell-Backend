from typing import Protocol

from app.modules.inventory.schemas.responses import InventoryItemResponse
from app.shared.security.context import UserContext


class InventoryService(Protocol):
    async def list_stock(
        self, context: UserContext, requested_store_id: int | None
    ) -> list[InventoryItemResponse]: ...
