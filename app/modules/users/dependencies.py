from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.audit.repository.audit_repository import SqlAlchemyAuditRepository
from app.modules.audit.service.impl.audit_service_impl import AuditServiceImpl
from app.modules.notifications.dependencies import get_email_service
from app.modules.notifications.service.impl.email_service_impl import SMTPEmailService
from app.modules.users.repository import SqlAlchemyUserManagementRepository
from app.modules.users.service_impl import UserManagementServiceImpl
from app.shared.database import get_db_session
from app.shared.unit_of_work import SqlAlchemyUnitOfWork


def get_user_management_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
    email: Annotated[SMTPEmailService, Depends(get_email_service)],
) -> UserManagementServiceImpl:
    return UserManagementServiceImpl(
        users=SqlAlchemyUserManagementRepository(session),
        audit=AuditServiceImpl(SqlAlchemyAuditRepository(session)),
        email=email,
        unit_of_work=SqlAlchemyUnitOfWork(session),
    )
