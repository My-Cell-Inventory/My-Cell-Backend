from decimal import Decimal

from pydantic import BaseModel


class InventoryItemResponse(BaseModel):
    store_id: int
    product_id: int
    product_name: str
    quantity_on_hand: int
    average_cost: Decimal | None
    inventory_value: Decimal | None
