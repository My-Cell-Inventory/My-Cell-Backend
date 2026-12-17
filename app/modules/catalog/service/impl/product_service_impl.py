from app.modules.catalog.repository.product_repository import ProductRepository
from app.modules.catalog.schemas.responses import ProductResponse


class ProductServiceImpl:
    def __init__(self, repository: ProductRepository) -> None:
        self.repository = repository

    async def list_active(self, limit: int, offset: int) -> list[ProductResponse]:
        products = await self.repository.list_active(limit, offset)
        return [
            ProductResponse(
                product_id=item.product_id,
                name=item.name,
                category_id=item.category_id,
                sale_price=item.sale_price,
                warranty_days=item.warranty_days,
                is_active=item.is_active,
            )
            for item in products
        ]
