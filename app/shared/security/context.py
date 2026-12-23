from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class UserContext:
    user_id: int
    role: str
    store_id: int | None
    modules: frozenset[str]
    permissions: frozenset[str]
    is_principal: bool = False
    document_number: str = ""
    name: str = ""
    email: str = ""
    session_id: UUID | None = None
    expires_at: datetime | None = None
