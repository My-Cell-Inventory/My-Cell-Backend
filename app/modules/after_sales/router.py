from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.after_sales.dependencies import get_claims_service
from app.modules.after_sales.schemas.requests import ClaimsHistoryRequest
from app.modules.after_sales.schemas.responses import ClaimResponse
from app.modules.after_sales.service.claims_service import ClaimsService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/postventas", tags=["Cambios y garantías"])


@router.get("/reclamos", response_model=list[ClaimResponse])
async def claims_history(
    query: Annotated[ClaimsHistoryRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-6", "after_sales.view_history"))],
    service: Annotated[ClaimsService, Depends(get_claims_service)],
) -> list[ClaimResponse]:
    return await service.history(context, query.store_id, query.fecha)
