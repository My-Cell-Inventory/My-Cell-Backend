from pydantic import BaseModel, Field


class NotificationListRequest(BaseModel):
    limit: int = Field(default=50, ge=1, le=200)
