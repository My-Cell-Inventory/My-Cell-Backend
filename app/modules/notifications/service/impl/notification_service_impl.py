from app.modules.notifications.exceptions import NotificationNotFound
from app.modules.notifications.repository.notification_repository import (
    NotificationRepository,
)
from app.modules.notifications.schemas.responses import NotificationResponse
from app.shared.security.context import UserContext
from app.shared.unit_of_work import SqlAlchemyUnitOfWork


class NotificationServiceImpl:
    def __init__(
        self,
        repository: NotificationRepository,
        unit_of_work: SqlAlchemyUnitOfWork,
    ) -> None:
        self.repository = repository
        self.unit_of_work = unit_of_work

    async def list_for_user(self, context: UserContext, limit: int) -> list[NotificationResponse]:
        rows = await self.repository.list_for_user(context.user_id, limit)
        return [
            NotificationResponse(
                notification_id=item.notification_id,
                type_code=notification_type.code,
                name=notification_type.name,
                message=item.message,
                created_at=item.created_at,
                read_at=read_at,
            )
            for item, notification_type, read_at in rows
        ]

    async def mark_read(self, context: UserContext, notification_id: int) -> None:
        async with self.unit_of_work.transaction():
            found = await self.repository.mark_read(context.user_id, notification_id)
            if not found:
                raise NotificationNotFound(notification_id)
