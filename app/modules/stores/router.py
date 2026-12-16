from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.stores.dependencies import get_stores_service
from app.modules.stores.schemas.requests import SellerListRequest
from app.modules.stores.schemas.responses import SellerResponse, StoreResponse
from app.modules.stores.service.stores_service import StoresService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/stores", tags=["Locales y vendedores"])


@router.get("", response_model=list[StoreResponse])
async def list_stores(
    context: Annotated[UserContext, Depends(require_module("RF-2"))],
    service: Annotated[StoresService, Depends(get_stores_service)],
) -> list[StoreResponse]:
    return await service.list_stores(context)


@router.get("/sellers", response_model=list[SellerResponse])
async def list_sellers(
    query: Annotated[SellerListRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-2", "stores.list_active_sellers"))],
    service: Annotated[StoresService, Depends(get_stores_service)],
) -> list[SellerResponse]:
    return await service.list_sellers(context, query.store_id)
