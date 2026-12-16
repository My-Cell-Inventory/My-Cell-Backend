from datetime import UTC, datetime
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.notifications.models.notifications import (
    Notification,
    NotificationRecipient,
    NotificationType,
)


class NotificationRepository(Protocol):
    async def list_for_user(
        self, user_id: int, limit: int
    ) -> list[tuple[Notification, NotificationType, datetime | None]]: ...
    async def mark_read(self, user_id: int, notification_id: int) -> bool: ...


class SqlAlchemyNotificationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_for_user(
        self, user_id: int, limit: int
    ) -> list[tuple[Notification, NotificationType, datetime | None]]:
        rows = await self.session.execute(
            select(Notification, NotificationType, NotificationRecipient.read_at)
            .join(
                NotificationRecipient,
                NotificationRecipient.notification_id == Notification.notification_id,
            )
            .join(
                NotificationType,
                NotificationType.notification_type_id == Notification.notification_type_id,
            )
            .where(
                NotificationRecipient.user_id == user_id,
                Notification.deleted_at.is_(None),
            )
            .order_by(Notification.created_at.desc())
            .limit(limit)
        )
        return [(row[0], row[1], row[2]) for row in rows.all()]

    async def mark_read(self, user_id: int, notification_id: int) -> bool:
        recipient = await self.session.scalar(
            select(NotificationRecipient)
            .where(
                NotificationRecipient.user_id == user_id,
                NotificationRecipient.notification_id == notification_id,
            )
            .with_for_update()
        )
        if recipient is None:
            return False
        if recipient.read_at is None:
            recipient.read_at = datetime.now(UTC)
        return True
