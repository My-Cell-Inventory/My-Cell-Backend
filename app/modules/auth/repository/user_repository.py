from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models.identity import (
    Module,
    Permission,
    Role,
    RolePermission,
    User,
    UserModule,
    UserRole,
)


class UserRepository(Protocol):
    async def get_by_document(self, document: str) -> User | None: ...
    async def get_role(self, user_id: int) -> tuple[Role, UserRole] | None: ...
    async def get_permissions(self, role_id: int) -> set[str]: ...
    async def get_assigned_modules(self, user_id: int) -> set[str]: ...
    async def get_role_modules(self, role_id: int) -> set[str]: ...
    async def get_all_modules(self) -> set[str]: ...


class SqlAlchemyUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_document(self, document: str) -> User | None:
        return await self.session.scalar(
            select(User).where(
                User.document_number == document,
                User.is_active.is_(True),
                User.deleted_at.is_(None),
            )
        )

    async def get_role(self, user_id: int) -> tuple[Role, UserRole] | None:
        row = (
            await self.session.execute(
                select(Role, UserRole)
                .join(UserRole, UserRole.role_id == Role.role_id)
                .where(UserRole.user_id == user_id, UserRole.deleted_at.is_(None))
            )
        ).first()
        return (row[0], row[1]) if row else None

    async def get_permissions(self, role_id: int) -> set[str]:
        values = await self.session.scalars(
            select(Permission.code)
            .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
            .where(
                RolePermission.role_id == role_id,
                RolePermission.deleted_at.is_(None),
                Permission.deleted_at.is_(None),
            )
        )
        return set(values)

    async def get_assigned_modules(self, user_id: int) -> set[str]:
        values = await self.session.scalars(
            select(Module.code)
            .join(UserModule, UserModule.module_id == Module.module_id)
            .where(
                UserModule.user_id == user_id,
                UserModule.deleted_at.is_(None),
                Module.deleted_at.is_(None),
            )
        )
        return set(values)

    async def get_role_modules(self, role_id: int) -> set[str]:
        values = await self.session.scalars(
            select(Module.code)
            .join(Permission, Permission.module_id == Module.module_id)
            .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
            .where(
                RolePermission.role_id == role_id,
                RolePermission.deleted_at.is_(None),
                Permission.deleted_at.is_(None),
                Module.deleted_at.is_(None),
            )
        )
        return set(values)

    async def get_all_modules(self) -> set[str]:
        return set(
            await self.session.scalars(select(Module.code).where(Module.deleted_at.is_(None)))
        )
