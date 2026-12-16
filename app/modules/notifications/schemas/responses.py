from datetime import datetime

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    notification_id: int
    type_code: str
    name: str
    message: str
    created_at: datetime
    read_at: datetime | None
