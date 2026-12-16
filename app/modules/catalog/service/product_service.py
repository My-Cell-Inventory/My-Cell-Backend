from typing import Protocol

from app.modules.catalog.schemas.responses import ProductResponse


class ProductService(Protocol):
    async def list_active(self, limit: int, offset: int) -> list[ProductResponse]: ...
