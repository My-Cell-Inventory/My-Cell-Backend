from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.catalog.dependencies import get_product_service
from app.modules.catalog.schemas.requests import ProductListRequest
from app.modules.catalog.schemas.responses import ProductResponse
from app.modules.catalog.service.product_service import ProductService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/catalog", tags=["Catálogo"])


@router.get("/products", response_model=list[ProductResponse])
async def list_products(
    query: Annotated[ProductListRequest, Depends()],
    _: Annotated[UserContext, Depends(require_module("RF-3", "catalog.view_sale_prices"))],
    service: Annotated[ProductService, Depends(get_product_service)],
) -> list[ProductResponse]:
    return await service.list_active(query.limit, query.offset)
