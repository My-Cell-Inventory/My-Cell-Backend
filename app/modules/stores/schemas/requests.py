from pydantic import BaseModel, Field


class SellerListRequest(BaseModel):
    store_id: int | None = Field(default=None, gt=0)
