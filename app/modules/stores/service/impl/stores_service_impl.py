from app.modules.stores.repository.store_repository import StoreRepository
from app.modules.stores.schemas.responses import SellerResponse, StoreResponse
from app.shared.security.context import UserContext
from app.shared.security.dependencies import resolve_store_scope


class StoresServiceImpl:
    def __init__(self, repository: StoreRepository) -> None:
        self.repository = repository

    async def list_stores(self, context: UserContext) -> list[StoreResponse]:
        store_id = resolve_store_scope(context, None)
        stores = await self.repository.list_active(store_id)
        return [
            StoreResponse(
                store_id=item.store_id,
                name=item.name,
                address=item.address,
                is_active=item.is_active,
            )
            for item in stores
        ]

    async def list_sellers(
        self, context: UserContext, requested_store_id: int | None
    ) -> list[SellerResponse]:
        store_id = resolve_store_scope(context, requested_store_id)
        if store_id is None:
            return []
        sellers = await self.repository.list_active_sellers(store_id)
        return [
            SellerResponse(seller_id=item.seller_id, name=item.name, store_id=item.store_id)
            for item in sellers
        ]
