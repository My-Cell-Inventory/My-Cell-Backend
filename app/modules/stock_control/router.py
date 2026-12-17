from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.stock_control.dependencies import get_damage_service
from app.modules.stock_control.schemas.requests import DamageListRequest
from app.modules.stock_control.schemas.responses import DamageResponse
from app.modules.stock_control.service.damage_service import DamageService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/control-inventario", tags=["Control de inventario"])


@router.get("/danados", response_model=list[DamageResponse])
async def list_damages(
    query: Annotated[DamageListRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-7", "stock_control.view_damage"))],
    service: Annotated[DamageService, Depends(get_damage_service)],
) -> list[DamageResponse]:
    return await service.list_damages(context, query.store_id, query.fecha)
