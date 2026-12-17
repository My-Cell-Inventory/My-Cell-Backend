from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.inventory.models.inventory import OperatingInventory


class InventoryRepository(Protocol):
    async def list_operating_inventory(self, store_id: int | None) -> list[OperatingInventory]: ...


class SqlAlchemyInventoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_operating_inventory(self, store_id: int | None) -> list[OperatingInventory]:
        query = select(OperatingInventory)
        if store_id is not None:
            query = query.where(OperatingInventory.store_id == store_id)
        return list(
            await self.session.scalars(
                query.order_by(OperatingInventory.store_id, OperatingInventory.product_name)
            )
        )
