from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.audit.dependencies import get_audit_service
from app.modules.audit.schemas.requests import AuditLogListRequest
from app.modules.audit.schemas.responses import AuditLogResponse
from app.modules.audit.service.audit_service import AuditService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/bitacora", tags=["Bitácora"])


@router.get("", response_model=list[AuditLogResponse])
async def list_audit_entries(
    query: Annotated[AuditLogListRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-9", "audit.view_log"))],
    service: Annotated[AuditService, Depends(get_audit_service)],
) -> list[AuditLogResponse]:
    return await service.list_entries(context, query.store_id, query.limit, query.offset)
