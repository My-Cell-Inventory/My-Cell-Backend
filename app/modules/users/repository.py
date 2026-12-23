from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models.identity import (
    Module,
    Role,
    User,
    UserModule,
    UserRole,
)
from app.modules.stores.models.stores import Store


class UserManagementRepository(Protocol):
    async def create(
        self,
        *,
        document_number: str,
        first_names: str,
        last_names: str,
        email: str,
        password_hash: str,
        role_name: str,
        is_principal: bool,
        store_id: int | None,
        module_codes: list[str],
        granted_by: int,
    ) -> int: ...

    async def list_users(self) -> list[tuple[User, Role, UserRole, Store | None]]: ...


class SqlAlchemyUserManagementRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
        self,
        *,
        document_number: str,
        first_names: str,
        last_names: str,
        email: str,
        password_hash: str,
        role_name: str,
        is_principal: bool,
        store_id: int | None,
        module_codes: list[str],
        granted_by: int,
    ) -> int:
        role = await self.session.scalar(
            select(Role).where(Role.name == role_name, Role.deleted_at.is_(None))
        )
        if role is None:
            raise ValueError("Rol inválido")
        user = User(
            document_number=document_number,
            first_names=first_names,
            last_names=last_names,
            email=email,
            password_hash=password_hash,
            store_id=store_id if role_name == "manager" else None,
            is_active=True,
        )
        self.session.add(user)
        await self.session.flush()
        self.session.add(
            UserRole(
                user_id=user.user_id,
                role_id=role.role_id,
                is_principal=is_principal,
            )
        )
        if module_codes:
            modules = list(
                await self.session.scalars(
                    select(Module).where(
                        Module.code.in_(module_codes),
                        Module.deleted_at.is_(None),
                    )
                )
            )
            found_codes = {module.code for module in modules}
            missing = set(module_codes) - found_codes
            if missing:
                raise ValueError("Módulo inválido")
            self.session.add_all(
                UserModule(
                    user_id=user.user_id,
                    module_id=module.module_id,
                    granted_by=granted_by,
                )
                for module in modules
            )
        await self.session.flush()
        return user.user_id

    async def list_users(self) -> list[tuple[User, Role, UserRole, Store | None]]:
        rows = await self.session.execute(
            select(User, Role, UserRole, Store)
            .join(UserRole, UserRole.user_id == User.user_id)
            .join(Role, Role.role_id == UserRole.role_id)
            .outerjoin(Store, Store.store_id == User.manager_store_id)
            .where(
                User.deleted_at.is_(None),
                UserRole.deleted_at.is_(None),
                Role.deleted_at.is_(None),
            )
            .order_by(User.user_id)
        )
        return [(row[0], row[1], row[2], row[3]) for row in rows.all()]
