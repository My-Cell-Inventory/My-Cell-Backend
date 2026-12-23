from datetime import datetime
from uuid import UUID

from app.modules.audit.service.audit_service import AuditService
from app.modules.auth.exceptions import InvalidCredentials
from app.modules.auth.repository.session_repository import SessionRepository
from app.modules.auth.repository.user_repository import UserRepository
from app.modules.auth.schemas.requests import LoginRequest
from app.modules.auth.schemas.responses import LoginResponse, UserSummary
from app.shared.security.passwords import verify_password
from app.shared.security.tokens import create_access_token
from app.shared.unit_of_work import SqlAlchemyUnitOfWork


class LoginServiceImpl:
    def __init__(
        self,
        users: UserRepository,
        sessions: SessionRepository,
        audit: AuditService,
        unit_of_work: SqlAlchemyUnitOfWork,
    ) -> None:
        self.users = users
        self.sessions = sessions
        self.audit = audit
        self.unit_of_work = unit_of_work

    async def execute(self, body: LoginRequest) -> LoginResponse:
        async with self.unit_of_work.transaction():
            user = await self.users.get_by_document(body.numero_documento)
            if user is None:
                raise InvalidCredentials()
            try:
                password_matches = verify_password(
                    body.contrasena.get_secret_value(), user.password_hash
                )
            except (TypeError, ValueError):
                password_matches = False
            if not password_matches:
                raise InvalidCredentials()
            role_row = await self.users.get_role(user.user_id)
            if role_row is None:
                raise InvalidCredentials()
            role, user_role = role_row
            modules = await self.users.get_assigned_modules(user.user_id)
            if user_role.is_principal:
                modules = await self.users.get_all_modules()
            elif role.name == "manager":
                modules = await self.users.get_role_modules(role.role_id)
            session = await self.sessions.create(user.user_id)
            await self.audit.register(
                user.user_id,
                None,
                "identity.login",
                "Inicio de sesión exitoso",
            )

        token, expires_at = create_access_token(
            user.user_id,
            session.session_id,
            session.expires_at,
        )
        return LoginResponse(
            access_token=token,
            expires_at=expires_at,
            usuario=UserSummary(
                user_id=user.user_id,
                nombre=f"{user.first_names} {user.last_names}",
                correo=user.email,
                rol=role.name,
                is_principal=user_role.is_principal,
            ),
            modulos=sorted(modules),
        )


class LogoutServiceImpl:
    def __init__(
        self,
        sessions: SessionRepository,
        audit: AuditService,
        unit_of_work: SqlAlchemyUnitOfWork,
    ) -> None:
        self.sessions = sessions
        self.audit = audit
        self.unit_of_work = unit_of_work

    async def execute(self, session_id: UUID, user_id: int) -> None:
        async with self.unit_of_work.transaction():
            closed = await self.sessions.close(session_id, "logout")
            if closed:
                await self.audit.register(
                    user_id,
                    None,
                    "identity.logout",
                    "Sesión cerrada",
                )


class RefreshServiceImpl:
    def __init__(
        self,
        sessions: SessionRepository,
        unit_of_work: SqlAlchemyUnitOfWork,
    ) -> None:
        self.sessions = sessions
        self.unit_of_work = unit_of_work

    async def execute(self, session_id: UUID, user_id: int) -> datetime:
        async with self.unit_of_work.transaction():
            return await self.sessions.refresh(session_id, user_id)
