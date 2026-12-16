from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel


class DamageResponse(BaseModel):
    damage_id: int
    store_id: int
    product_id: int
    seller_id: int
    quantity: int
    unit_cost: Decimal
    damage_date: date
    recorded_at: datetime
