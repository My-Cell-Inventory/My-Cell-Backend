from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class SaleSummaryResponse(BaseModel):
    sale_number: int
    store_id: int
    sold_at: datetime
    payment_method_id: int
    total: Decimal
