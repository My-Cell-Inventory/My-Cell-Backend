from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.inventory.dependencies import get_inventory_service
from app.modules.inventory.schemas.requests import InventoryListRequest
from app.modules.inventory.schemas.responses import InventoryItemResponse
from app.modules.inventory.service.inventory_service import InventoryService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/inventory", tags=["Inventario"])


@router.get("/stock", response_model=list[InventoryItemResponse])
async def list_stock(
    query: Annotated[InventoryListRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-4", "inventory.view"))],
    service: Annotated[InventoryService, Depends(get_inventory_service)],
) -> list[InventoryItemResponse]:
    return await service.list_stock(context, query.store_id)
