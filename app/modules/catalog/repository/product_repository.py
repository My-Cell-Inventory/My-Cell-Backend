from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.catalog.models.catalog import Product


class ProductRepository(Protocol):
    async def list_active(self, limit: int, offset: int) -> list[Product]: ...


class SqlAlchemyProductRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_active(self, limit: int, offset: int) -> list[Product]:
        query = (
            select(Product)
            .where(Product.is_active.is_(True), Product.deleted_at.is_(None))
            .order_by(Product.name)
            .limit(limit)
            .offset(offset)
        )
        return list(await self.session.scalars(query))
