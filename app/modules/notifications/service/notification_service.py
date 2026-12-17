from typing import Protocol

from app.modules.notifications.schemas.responses import NotificationResponse
from app.shared.security.context import UserContext


class NotificationService(Protocol):
    async def list_for_user(
        self, context: UserContext, limit: int
    ) -> list[NotificationResponse]: ...
    async def mark_read(self, context: UserContext, notification_id: int) -> None: ...
