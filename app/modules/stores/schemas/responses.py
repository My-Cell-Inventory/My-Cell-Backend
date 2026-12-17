from pydantic import BaseModel


class StoreResponse(BaseModel):
    store_id: int
    name: str
    address: str | None
    is_active: bool


class SellerResponse(BaseModel):
    seller_id: int
    name: str
    store_id: int
