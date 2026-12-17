from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.models.audit_log import ActionType, AuditLog


class AuditRepository(Protocol):
    async def list_entries(
        self, store_id: int | None, limit: int, offset: int
    ) -> list[tuple[AuditLog, ActionType]]: ...


class SqlAlchemyAuditRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_entries(
        self, store_id: int | None, limit: int, offset: int
    ) -> list[tuple[AuditLog, ActionType]]:
        query = (
            select(AuditLog, ActionType)
            .join(ActionType, ActionType.action_type_id == AuditLog.action_type_id)
            .order_by(AuditLog.recorded_at.desc())
            .limit(limit)
            .offset(offset)
        )
        if store_id is not None:
            query = query.where(AuditLog.store_id == store_id)
        rows = await self.session.execute(query)
        return [(row[0], row[1]) for row in rows.all()]
