from pydantic import BaseModel, Field


class InventoryListRequest(BaseModel):
    store_id: int | None = Field(default=None, gt=0)
