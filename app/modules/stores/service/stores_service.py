from typing import Protocol

from app.modules.stores.schemas.responses import SellerResponse, StoreResponse
from app.shared.security.context import UserContext


class StoresService(Protocol):
    async def list_stores(self, context: UserContext) -> list[StoreResponse]: ...
    async def list_sellers(
        self, context: UserContext, requested_store_id: int | None
    ) -> list[SellerResponse]: ...
