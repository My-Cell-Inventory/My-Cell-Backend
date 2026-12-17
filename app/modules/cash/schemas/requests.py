from datetime import date

from pydantic import BaseModel, Field


class CashSummaryRequest(BaseModel):
    fecha: date
    store_id: int | None = Field(default=None, gt=0)
