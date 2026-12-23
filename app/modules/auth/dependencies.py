from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.repository.audit_repository import SqlAlchemyAuditRepository
from app.modules.audit.service.impl.audit_service_impl import AuditServiceImpl
from app.modules.auth.repository.session_repository import SqlAlchemySessionRepository
from app.modules.auth.repository.user_repository import SqlAlchemyUserRepository
from app.modules.auth.service.impl.login_service_impl import (
    LoginServiceImpl,
    LogoutServiceImpl,
    RefreshServiceImpl,
)
from app.shared.database import get_db_session
from app.shared.unit_of_work import SqlAlchemyUnitOfWork


def get_login_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> LoginServiceImpl:
    return LoginServiceImpl(
        users=SqlAlchemyUserRepository(session),
        sessions=SqlAlchemySessionRepository(session),
        audit=AuditServiceImpl(SqlAlchemyAuditRepository(session)),
        unit_of_work=SqlAlchemyUnitOfWork(session),
    )


def get_logout_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> LogoutServiceImpl:
    return LogoutServiceImpl(
        sessions=SqlAlchemySessionRepository(session),
        audit=AuditServiceImpl(SqlAlchemyAuditRepository(session)),
        unit_of_work=SqlAlchemyUnitOfWork(session),
    )


def get_refresh_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> RefreshServiceImpl:
    return RefreshServiceImpl(
        sessions=SqlAlchemySessionRepository(session),
        unit_of_work=SqlAlchemyUnitOfWork(session),
    )
