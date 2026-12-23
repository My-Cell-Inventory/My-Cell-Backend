import logging
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.exc import SQLAlchemyError

from app.modules.audit.exceptions import AuditActionNotFound
from app.modules.auth.dependencies import (
    get_login_service,
    get_logout_service,
    get_refresh_service,
)
from app.modules.auth.exceptions import InvalidCredentials
from app.modules.auth.schemas.requests import LoginRequest
from app.modules.auth.schemas.responses import (
    CurrentUserResponse,
    LoginResponse,
    LogoutResponse,
    RefreshResponse,
    UserSummary,
)
from app.modules.auth.service.login_service import (
    LoginService,
    LogoutService,
    RefreshService,
)
from app.shared.security.context import UserContext
from app.shared.security.dependencies import bearer_scheme, get_current_user, get_logout_user
from app.shared.security.tokens import create_access_token, decode_access_token

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/auth", tags=["Autenticación"])


@router.post("/login", response_model=LoginResponse)
async def login(
    body: LoginRequest,
    service: Annotated[LoginService, Depends(get_login_service)],
) -> LoginResponse:
    try:
        return await service.execute(body)
    except InvalidCredentials as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
            headers={"WWW-Authenticate": "Bearer"},
        ) from error
    except (SQLAlchemyError, AuditActionNotFound):
        logger.exception("Database failure during login")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        ) from None


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    context: Annotated[UserContext, Depends(get_logout_user)],
    service: Annotated[LogoutService, Depends(get_logout_service)],
) -> LogoutResponse:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Autenticación requerida"
        )
    try:
        user_id, session_id = decode_access_token(credentials.credentials)
    except (ValueError, jwt.InvalidTokenError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido"
        ) from error
    if user_id != context.user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")
    try:
        await service.execute(session_id, context.user_id)
    except (SQLAlchemyError, AuditActionNotFound):
        logger.exception("Database failure during logout")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        ) from None
    return LogoutResponse()


@router.get("/me", response_model=CurrentUserResponse)
async def current_user(
    context: Annotated[UserContext, Depends(get_current_user)],
) -> CurrentUserResponse:
    if context.expires_at is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        )
    return CurrentUserResponse(
        usuario=UserSummary(
            user_id=context.user_id,
            nombre=context.name,
            correo=context.email,
            rol=context.role,
            is_principal=context.is_principal,
        ),
        modulos=sorted(context.modules),
        expires_at=context.expires_at,
    )


@router.post("/refresh", response_model=RefreshResponse)
async def refresh(
    context: Annotated[UserContext, Depends(get_current_user)],
    service: Annotated[RefreshService, Depends(get_refresh_service)],
) -> RefreshResponse:
    if context.session_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Sesión inválida o expirada"},
        )
    try:
        expires_at = await service.execute(context.session_id, context.user_id)
    except (SQLAlchemyError, ValueError):
        logger.exception("Database failure during session refresh")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        ) from None
    token, expires_at = create_access_token(context.user_id, context.session_id, expires_at)
    return RefreshResponse(access_token=token, expires_at=expires_at)
