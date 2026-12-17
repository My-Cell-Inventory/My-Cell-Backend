from decimal import Decimal

from pydantic import BaseModel


class ProductResponse(BaseModel):
    product_id: int
    name: str
    category_id: int | None
    sale_price: Decimal | None
    warranty_days: int
    is_active: bool
