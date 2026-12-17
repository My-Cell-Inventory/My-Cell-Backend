from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models.identity import (
    Module,
    Permission,
    Role,
    RolePermission,
    Session,
    User,
    UserModule,
    UserRole,
)
from app.shared.database import get_db_session
from app.shared.security.context import UserContext
from app.shared.security.tokens import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)
DbSession = Annotated[AsyncSession, Depends(get_db_session)]


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: DbSession,
) -> UserContext:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Autenticación requerida"
        )
    try:
        user_id, session_id = decode_access_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido"
        ) from None

    row = await db.execute(
        select(User, Session, Role, UserRole)
        .join(Session, Session.user_id == User.user_id)
        .join(UserRole, UserRole.user_id == User.user_id)
        .join(Role, Role.role_id == UserRole.role_id)
        .where(
            User.user_id == user_id,
            Session.session_id == session_id,
            Session.closed_at.is_(None),
            Session.expires_at > datetime.now(UTC),
            Session.deleted_at.is_(None),
            User.is_active.is_(True),
            User.deleted_at.is_(None),
            UserRole.deleted_at.is_(None),
            Role.deleted_at.is_(None),
        )
    )
    user_row = row.first()
    if user_row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Sesión expirada o revocada"
        )

    user, _, role, user_role = user_row
    permissions = frozenset(
        await db.scalars(
            select(Permission.code)
            .join(RolePermission, RolePermission.permission_id == Permission.permission_id)
            .where(
                RolePermission.role_id == role.role_id,
                RolePermission.deleted_at.is_(None),
                Permission.deleted_at.is_(None),
            )
        )
    )
    is_principal = bool(user_role.is_principal)
    if is_principal:
        modules = set(await db.scalars(select(Module.code)))
    elif role.name == "manager":
        modules = set(
            await db.scalars(
                select(Module.code)
                .join(Permission, Permission.module_id == Module.module_id)
                .join(
                    RolePermission,
                    RolePermission.permission_id == Permission.permission_id,
                )
                .where(
                    RolePermission.role_id == role.role_id,
                    RolePermission.deleted_at.is_(None),
                    Permission.deleted_at.is_(None),
                    Module.deleted_at.is_(None),
                )
            )
        )
    else:
        modules = set(
            await db.scalars(
                select(Module.code)
                .join(UserModule, UserModule.module_id == Module.module_id)
                .where(
                    UserModule.user_id == user_id,
                    UserModule.deleted_at.is_(None),
                    Module.deleted_at.is_(None),
                )
            )
        )
    return UserContext(
        user_id=user.user_id,
        role=role.name,
        store_id=user.manager_store_id if role.name == "manager" else user.store_id,
        modules=frozenset(modules),
        permissions=permissions,
        is_principal=is_principal,
    )


def require_module(
    module_code: str, permission: str | None = None
) -> Callable[[UserContext], Awaitable[UserContext]]:
    async def dependency(ctx: Annotated[UserContext, Depends(get_current_user)]) -> UserContext:
        if ctx.is_principal:
            return ctx
        if module_code not in ctx.modules or (permission and permission not in ctx.permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Permiso insuficiente"
            )
        return ctx

    return dependency


def require_owner(ctx: Annotated[UserContext, Depends(get_current_user)]) -> UserContext:
    if ctx.role != "owner" or not ctx.is_principal:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Acción exclusiva del Dueño"
        )
    return ctx


def resolve_store_scope(context: UserContext, requested_store_id: int | None) -> int | None:
    if context.role == "manager":
        if context.store_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="El usuario no tiene un local asignado",
            )
        return context.store_id
    return requested_store_id
