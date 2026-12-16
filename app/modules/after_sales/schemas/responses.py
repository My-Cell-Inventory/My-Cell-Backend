from datetime import datetime

from pydantic import BaseModel


class ClaimResponse(BaseModel):
    after_sales_id: int
    claim_type: str
    sale_number: int
    returned_product_id: int
    quantity: int
    recorded_at: datetime
