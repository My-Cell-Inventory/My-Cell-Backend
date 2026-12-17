from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.modules.notifications.dependencies import get_notification_service
from app.modules.notifications.exceptions import NotificationNotFound
from app.modules.notifications.schemas.requests import NotificationListRequest
from app.modules.notifications.schemas.responses import NotificationResponse
from app.modules.notifications.service.notification_service import NotificationService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/notificaciones", tags=["Notificaciones"])


@router.get("", response_model=list[NotificationResponse])
async def list_notifications(
    query: Annotated[NotificationListRequest, Depends()],
    context: Annotated[UserContext, Depends(require_module("RF-9", "audit.view_notifications"))],
    service: Annotated[NotificationService, Depends(get_notification_service)],
) -> list[NotificationResponse]:
    return await service.list_for_user(context, query.limit)


@router.patch("/{notification_id}/read", status_code=status.HTTP_204_NO_CONTENT)
async def mark_notification_read(
    notification_id: int,
    context: Annotated[UserContext, Depends(require_module("RF-9", "audit.view_notifications"))],
    service: Annotated[NotificationService, Depends(get_notification_service)],
) -> Response:
    try:
        await service.mark_read(context, notification_id)
    except NotificationNotFound as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
