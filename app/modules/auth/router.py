import logging
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.exc import SQLAlchemyError

from app.modules.auth.dependencies import get_login_service, get_logout_service
from app.modules.auth.exceptions import InvalidCredentials
from app.modules.auth.schemas.requests import LoginRequest
from app.modules.auth.schemas.responses import LoginResponse
from app.modules.auth.service.login_service import LoginService, LogoutService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import bearer_scheme, get_current_user
from app.shared.security.tokens import decode_access_token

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
    except SQLAlchemyError:
        logger.exception("Database failure during login")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        ) from None


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    context: Annotated[UserContext, Depends(get_current_user)],
    service: Annotated[LogoutService, Depends(get_logout_service)],
) -> Response:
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
    await service.execute(session_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
