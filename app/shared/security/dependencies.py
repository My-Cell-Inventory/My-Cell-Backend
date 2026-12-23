from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from logging import getLogger
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.modules.audit.exceptions import AuditActionNotFound
from app.modules.audit.repository.audit_repository import SqlAlchemyAuditRepository
from app.modules.audit.service.impl.audit_service_impl import AuditServiceImpl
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
logger = getLogger(__name__)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: DbSession,
) -> UserContext:
    return await _get_user(credentials, db, allow_closed_session=False)


async def get_logout_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: DbSession,
) -> UserContext:
    return await _get_user(credentials, db, allow_closed_session=True)


async def _get_user(
    credentials: HTTPAuthorizationCredentials | None,
    db: AsyncSession,
    *,
    allow_closed_session: bool,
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

    try:
        row = await db.execute(
            select(User, Session, Role, UserRole)
            .join(Session, Session.user_id == User.user_id)
            .join(UserRole, UserRole.user_id == User.user_id)
            .join(Role, Role.role_id == UserRole.role_id)
            .where(
                User.user_id == user_id,
                Session.session_id == session_id,
                Session.deleted_at.is_(None),
                User.is_active.is_(True),
                User.deleted_at.is_(None),
                UserRole.deleted_at.is_(None),
                Role.deleted_at.is_(None),
            )
        )
    except (SQLAlchemyError, AuditActionNotFound):
        logger.exception("Database failure while validating session")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        ) from None
    user_row = row.first()
    if user_row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Sesión inválida o expirada"},
        )

    user, session, role, user_role = user_row
    now = datetime.now(UTC)
    inactivity_timeout = get_settings().inactivity_timeout_minutes
    session_expired = (
        session.expires_at <= now
        or (now - session.last_activity_at).total_seconds()
        >= inactivity_timeout * 60
    )
    try:
        if session_expired and session.closed_at is None:
            session.closed_at = now
            session.close_reason = "expiracion"
            await db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"message": "Sesión inválida o expirada"},
            )
        if session.closed_at is not None and not allow_closed_session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"message": "Sesión inválida o expirada"},
            )
        if session.closed_at is None:
            session.last_activity_at = now
            await db.commit()
    except (SQLAlchemyError, AuditActionNotFound):
        logger.exception("Database failure while updating session activity")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        ) from None
    try:
        permissions = frozenset(
            await db.scalars(
                select(Permission.code)
                .join(
                    RolePermission,
                    RolePermission.permission_id == Permission.permission_id,
                )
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
        await db.commit()
    except (SQLAlchemyError, AuditActionNotFound):
        logger.exception("Database failure while loading session permissions")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        ) from None
    return UserContext(
        user_id=user.user_id,
        role=role.name,
        store_id=user.manager_store_id if role.name == "manager" else user.store_id,
        modules=frozenset(modules),
        permissions=permissions,
        is_principal=is_principal,
        document_number=user.document_number,
        name=f"{user.first_names} {user.last_names}",
        email=user.email,
        session_id=session.session_id,
        expires_at=session.expires_at,
    )


def require_module(
    module_code: str, permission: str | None = None
) -> Callable[[UserContext], Awaitable[UserContext]]:
    async def dependency(
        ctx: Annotated[UserContext, Depends(get_current_user)],
        db: DbSession = None,
    ) -> UserContext:
        if ctx.is_principal:
            return ctx
        if module_code not in ctx.modules or (permission and permission not in ctx.permissions):
            try:
                if db is None:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail={"message": "No autorizado para este recurso"},
                    )
                await AuditServiceImpl(SqlAlchemyAuditRepository(db)).register(
                    ctx.user_id,
                    ctx.store_id,
                    "identity.access_denied",
                    f"Acceso denegado: módulo {module_code}"
                    + (f", permiso {permission}" if permission else ""),
                )
                await db.commit()
            except (SQLAlchemyError, AuditActionNotFound):
                logger.exception("Database failure while recording denied access")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail={"message": "Error interno del servidor"},
                ) from None
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"message": "No autorizado para este recurso"},
            )
        return ctx

    return dependency


async def require_owner(
    ctx: Annotated[UserContext, Depends(get_current_user)],
    db: DbSession = None,
) -> UserContext:
    if ctx.role != "owner" or not ctx.is_principal:
        try:
            if db is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={"message": "No autorizado para este recurso"},
                )
            await AuditServiceImpl(SqlAlchemyAuditRepository(db)).register(
                ctx.user_id,
                ctx.store_id,
                "identity.access_denied",
                "Acceso denegado: recurso exclusivo del dueño principal",
            )
            await db.commit()
        except SQLAlchemyError:
            logger.exception("Database failure while recording denied owner access")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"message": "Error interno del servidor"},
            ) from None
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"message": "No autorizado para este recurso"},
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
