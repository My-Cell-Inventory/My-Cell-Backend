from datetime import date

from pydantic import BaseModel, Field


class DamageListRequest(BaseModel):
    fecha: date | None = None
    store_id: int | None = Field(default=None, gt=0)
