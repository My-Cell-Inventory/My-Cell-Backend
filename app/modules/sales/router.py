from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.sales.dependencies import get_sales_service
from app.modules.sales.schemas.requests import DailySalesRequest
from app.modules.sales.schemas.responses import SaleSummaryResponse
from app.modules.sales.service.sales_service import SalesService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/ventas", tags=["Ventas"])


@router.get("/diarias", response_model=list[SaleSummaryResponse])
async def list_daily_sales(
    query: Annotated[DailySalesRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-5", "sales.view_daily"))],
    service: Annotated[SalesService, Depends(get_sales_service)],
) -> list[SaleSummaryResponse]:
    return await service.list_daily(context, query.store_id, query.fecha)
