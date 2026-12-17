from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.cash.dependencies import get_cash_service
from app.modules.cash.schemas.requests import CashSummaryRequest
from app.modules.cash.schemas.responses import CashSummaryResponse
from app.modules.cash.service.cash_service import CashService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/caja", tags=["Caja"])


@router.get("/resumen", response_model=list[CashSummaryResponse])
async def summarize_cash(
    query: Annotated[CashSummaryRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-5", "sales.view_history"))],
    service: Annotated[CashService, Depends(get_cash_service)],
) -> list[CashSummaryResponse]:
    return await service.summarize(context, query.store_id, query.fecha)
