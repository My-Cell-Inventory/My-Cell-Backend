from app.modules.inventory.repository.inventory_repository import InventoryRepository
from app.modules.inventory.schemas.responses import InventoryItemResponse
from app.shared.security.context import UserContext
from app.shared.security.dependencies import resolve_store_scope


class InventoryServiceImpl:
    def __init__(self, repository: InventoryRepository) -> None:
        self.repository = repository

    async def list_stock(
        self, context: UserContext, requested_store_id: int | None
    ) -> list[InventoryItemResponse]:
        store_id = resolve_store_scope(context, requested_store_id)
        rows = await self.repository.list_operating_inventory(store_id)
        return [
            InventoryItemResponse(
                store_id=row.store_id,
                product_id=row.product_id,
                product_name=row.product_name,
                quantity_on_hand=int(row.quantity_on_hand),
                average_cost=row.average_cost,
                inventory_value=row.inventory_value,
            )
            for row in rows
        ]
