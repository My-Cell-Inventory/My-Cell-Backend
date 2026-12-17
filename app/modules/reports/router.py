from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.reports.dependencies import get_daily_report_service
from app.modules.reports.schemas.requests import DailyReportRequest
from app.modules.reports.schemas.responses import DailyReportResponse
from app.modules.reports.service.daily_report_service import DailyReportService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/reportes", tags=["Reportes"])


@router.get("/diario", response_model=list[DailyReportResponse])
async def daily_report(
    query: Annotated[DailyReportRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-8", "reporting.view_daily"))],
    service: Annotated[DailyReportService, Depends(get_daily_report_service)],
) -> list[DailyReportResponse]:
    return await service.execute(context, query.store_id, query.fecha)
