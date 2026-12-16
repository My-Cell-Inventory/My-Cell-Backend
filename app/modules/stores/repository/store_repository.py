from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.stores.models.stores import Seller, Store


class StoreRepository(Protocol):
    async def list_active(self, store_id: int | None = None) -> list[Store]: ...
    async def list_active_sellers(self, store_id: int) -> list[Seller]: ...


class SqlAlchemyStoreRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_active(self, store_id: int | None = None) -> list[Store]:
        query = select(Store).where(Store.is_active.is_(True), Store.deleted_at.is_(None))
        if store_id is not None:
            query = query.where(Store.store_id == store_id)
        return list(await self.session.scalars(query.order_by(Store.name)))

    async def list_active_sellers(self, store_id: int) -> list[Seller]:
        return list(
            await self.session.scalars(
                select(Seller)
                .where(
                    Seller.store_id == store_id,
                    Seller.is_active.is_(True),
                    Seller.deleted_at.is_(None),
                )
                .order_by(Seller.name)
            )
        )
