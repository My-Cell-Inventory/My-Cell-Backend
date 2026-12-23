from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.modules.audit.exceptions import AuditActionNotFound
from app.modules.notifications.exceptions import EmailDeliveryError
from app.modules.users.dependencies import get_user_management_service
from app.modules.users.schemas import (
    CreateUserRequest,
    CreateUserResponse,
    ManagedUserListResponse,
)
from app.modules.users.service import UserManagementService
from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module

router = APIRouter(prefix="/api/usuarios", tags=["Usuarios"])


@router.post("", response_model=CreateUserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    body: CreateUserRequest,
    context: Annotated[
        UserContext,
        Depends(require_module("RF-1", "identity.manage_users")),
    ],
    service: Annotated[UserManagementService, Depends(get_user_management_service)],
) -> CreateUserResponse:
    try:
        user_id = await service.create(body, context.user_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    except IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"message": "Documento/email ya registrado"},
        ) from error
    except (SQLAlchemyError, AuditActionNotFound):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"message": "Error interno del servidor"},
        ) from None
    except EmailDeliveryError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"message": "No fue posible enviar el correo de bienvenida"},
        ) from error
    return CreateUserResponse(id_usuario=user_id)


@router.get("", response_model=ManagedUserListResponse)
async def list_users(
    _: Annotated[
        UserContext,
        Depends(require_module("RF-1", "identity.manage_users")),
    ],
    service: Annotated[UserManagementService, Depends(get_user_management_service)],
) -> ManagedUserListResponse:
    return ManagedUserListResponse(usuarios=await service.list_users())
