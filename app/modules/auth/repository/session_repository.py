from datetime import UTC, datetime, timedelta
from typing import Protocol
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.modules.auth.models.identity import Session


class SessionRepository(Protocol):
    async def create(self, user_id: int) -> Session: ...
    async def close(self, session_id: UUID, reason: str) -> bool: ...
    async def get_active(self, session_id: UUID, user_id: int) -> Session | None: ...
    async def refresh(self, session_id: UUID, user_id: int) -> datetime: ...


class SqlAlchemySessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, user_id: int) -> Session:
        now = datetime.now(UTC)
        item = Session(
            session_id=uuid4(),
            user_id=user_id,
            last_activity_at=now,
            expires_at=now + timedelta(minutes=get_settings().jwt_expiration),
        )
        self.session.add(item)
        await self.session.flush()
        return item

    async def close(self, session_id: UUID, reason: str) -> bool:
        item = await self.session.scalar(
            select(Session)
            .where(Session.session_id == session_id, Session.deleted_at.is_(None))
            .with_for_update()
        )
        if item is not None and item.closed_at is None:
            item.closed_at = datetime.now(UTC)
            item.close_reason = reason
            return True
        return False

    async def get_active(self, session_id: UUID, user_id: int) -> Session | None:
        return await self.session.scalar(
            select(Session).where(
                Session.session_id == session_id,
                Session.user_id == user_id,
                Session.closed_at.is_(None),
                Session.expires_at > datetime.now(UTC),
                Session.deleted_at.is_(None),
            )
        )

    async def refresh(self, session_id: UUID, user_id: int) -> datetime:
        item = await self.session.scalar(
            select(Session)
            .where(
                Session.session_id == session_id,
                Session.user_id == user_id,
                Session.closed_at.is_(None),
                Session.deleted_at.is_(None),
            )
            .with_for_update()
        )
        if item is None:
            raise ValueError("Sesión inválida")
        now = datetime.now(UTC)
        item.last_activity_at = now
        item.expires_at = now + timedelta(minutes=get_settings().jwt_expiration)
        await self.session.flush()
        return item.expires_at
