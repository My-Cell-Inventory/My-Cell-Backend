from typing import Protocol

from app.modules.users.schemas import CreateUserRequest, ManagedUserResponse


class UserManagementService(Protocol):
    async def create(
        self,
        body: CreateUserRequest,
        granted_by: int,
    ) -> int: ...

    async def list_users(self) -> list[ManagedUserResponse]: ...
