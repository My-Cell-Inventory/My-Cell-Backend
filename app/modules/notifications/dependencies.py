from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.modules.notifications.repository.notification_repository import (
    SqlAlchemyNotificationRepository,
)
from app.modules.notifications.service.impl.email_service_impl import SMTPEmailService
from app.modules.notifications.service.impl.notification_service_impl import (
    NotificationServiceImpl,
)
from app.shared.database import get_db_session
from app.shared.unit_of_work import SqlAlchemyUnitOfWork


def get_notification_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> NotificationServiceImpl:
    return NotificationServiceImpl(
        SqlAlchemyNotificationRepository(session),
        SqlAlchemyUnitOfWork(session),
    )


def get_email_service() -> SMTPEmailService:
    return SMTPEmailService(get_settings())
