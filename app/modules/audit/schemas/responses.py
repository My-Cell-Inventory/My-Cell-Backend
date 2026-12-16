from datetime import datetime

from pydantic import BaseModel


class AuditLogResponse(BaseModel):
    audit_log_id: int
    user_id: int
    store_id: int | None
    action_code: str
    detail: str
    recorded_at: datetime
