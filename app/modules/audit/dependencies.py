from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.repository.audit_repository import SqlAlchemyAuditRepository
from app.modules.audit.service.impl.audit_service_impl import AuditServiceImpl
from app.shared.database import get_db_session


def get_audit_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> AuditServiceImpl:
    return AuditServiceImpl(SqlAlchemyAuditRepository(session))
