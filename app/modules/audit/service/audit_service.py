from typing import Protocol

from app.modules.audit.schemas.responses import AuditLogResponse
from app.shared.security.context import UserContext


class AuditService(Protocol):
    async def list_entries(
        self, context: UserContext, store_id: int | None, limit: int, offset: int
    ) -> list[AuditLogResponse]: ...

    async def register(
        self,
        user_id: int,
        store_id: int | None,
        action_code: str,
        detail: str,
    ) -> None: ...
