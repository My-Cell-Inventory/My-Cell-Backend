from app.modules.audit.repository.audit_repository import AuditRepository
from app.modules.audit.schemas.responses import AuditLogResponse
from app.shared.security.context import UserContext
from app.shared.security.dependencies import resolve_store_scope


class AuditServiceImpl:
    def __init__(self, repository: AuditRepository) -> None:
        self.repository = repository

    async def list_entries(
        self, context: UserContext, requested_store_id: int | None, limit: int, offset: int
    ) -> list[AuditLogResponse]:
        store_id = resolve_store_scope(context, requested_store_id)
        rows = await self.repository.list_entries(store_id, limit, offset)
        return [
            AuditLogResponse(
                audit_log_id=entry.audit_log_id,
                user_id=entry.user_id,
                store_id=entry.store_id,
                action_code=action.code,
                detail=entry.detail,
                recorded_at=entry.recorded_at,
            )
            for entry, action in rows
        ]
