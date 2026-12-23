from datetime import UTC, datetime
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.exceptions import AuditActionNotFound
from app.modules.audit.models.audit_log import ActionType, AuditLog


class AuditRepository(Protocol):
    async def list_entries(
        self, store_id: int | None, limit: int, offset: int
    ) -> list[tuple[AuditLog, ActionType]]: ...
    async def record(
        self,
        user_id: int,
        store_id: int | None,
        action_code: str,
        detail: str,
    ) -> None: ...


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

    async def record(
        self,
        user_id: int,
        store_id: int | None,
        action_code: str,
        detail: str,
    ) -> None:
        action_type_id = await self.session.scalar(
            select(ActionType.action_type_id).where(ActionType.code == action_code)
        )
        if action_type_id is None:
            raise AuditActionNotFound(action_code)

        self.session.add(
            AuditLog(
                user_id=user_id,
                store_id=store_id,
                action_type_id=action_type_id,
                detail=detail,
                recorded_at=datetime.now(UTC),
            )
        )
        await self.session.flush()
