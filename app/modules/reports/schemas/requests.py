from datetime import date

from pydantic import BaseModel, Field


class DailyReportRequest(BaseModel):
    fecha: date
    store_id: int | None = Field(default=None, gt=0)
