from typing import Protocol
from uuid import UUID

from app.modules.auth.schemas.requests import LoginRequest
from app.modules.auth.schemas.responses import LoginResponse


class LoginService(Protocol):
    async def execute(self, body: LoginRequest) -> LoginResponse: ...


class LogoutService(Protocol):
    async def execute(self, session_id: UUID) -> None: ...
