from pydantic import BaseModel, Field


class AuditLogListRequest(BaseModel):
    store_id: int | None = Field(default=None, gt=0)
    limit: int = Field(default=100, ge=1, le=500)
    offset: int = Field(default=0, ge=0)
