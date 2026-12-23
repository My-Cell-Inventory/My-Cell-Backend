from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.exc import SQLAlchemyError

from app.main import app
from app.modules.audit.exceptions import AuditActionNotFound
from app.modules.auth.dependencies import get_logout_service
from app.modules.auth.exceptions import InvalidCredentials
from app.modules.auth.schemas.requests import LoginRequest
from app.modules.auth.service.impl.login_service_impl import (
    LoginServiceImpl,
    LogoutServiceImpl,
)
from app.shared.security.context import UserContext
from app.shared.security.dependencies import get_logout_user
from app.shared.security.passwords import hash_password, verify_password
from app.shared.security.tokens import create_access_token


@pytest.mark.asyncio
async def test_catalog_route_requires_authentication() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/catalog/products")

    assert response.status_code == 401


def test_password_hash_verifies_plaintext_without_revealing_it() -> None:
    password = "mycell-password"
    password_hash = hash_password(password)

    assert password_hash != password
    assert verify_password(password, password_hash)
    assert not verify_password("incorrect-password", password_hash)


@pytest.mark.asyncio
async def test_login_request_rejects_invalid_document_and_password() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/auth/login",
            json={"numero_documento": "12345", "contrasena": "short"},
        )

    assert response.status_code == 422


class FakeUnitOfWork:
    def __init__(self):
        self.rollback_exception = None

    def transaction(self):
        unit_of_work = self

        class Transaction:
            async def __aenter__(self):
                return None

            async def __aexit__(self, exc_type, exc, traceback):
                unit_of_work.rollback_exception = exc
                return False

        return Transaction()


class FakeUsers:
    def __init__(self, user):
        self.user = user
        self.role = SimpleNamespace(role_id=1, name="owner")
        self.user_role = SimpleNamespace(is_principal=True)

    async def get_by_document(self, document):
        return self.user

    async def get_role(self, user_id):
        return self.role, self.user_role

    async def get_all_modules(self):
        return {"inventory", "sales"}

    async def get_assigned_modules(self, user_id):
        return set()

    async def get_role_modules(self, role_id):
        return set()


class FakeSessions:
    def __init__(self, close_result=True):
        self.created = False
        self.close_result = close_result
        self.closed = False

    async def create(self, user_id):
        self.created = True
        return SimpleNamespace(
            session_id=uuid4(),
            expires_at=datetime.now(UTC) + timedelta(minutes=30),
        )

    async def close(self, session_id, reason):
        self.closed = True
        return self.close_result


class FakeAudit:
    def __init__(self):
        self.user_id = None
        self.logout_user_id = None
        self.action_codes: list[str] = []
        self.error: Exception | None = None

    async def register(self, user_id, store_id, action_code, detail):
        if self.error:
            raise self.error
        self.action_codes.append(action_code)
        if action_code == "identity.login":
            self.user_id = user_id
        elif action_code == "identity.logout":
            self.logout_user_id = user_id


@pytest.mark.asyncio
async def test_login_service_creates_session_and_audit_for_principal() -> None:
    password = "mycell-password"
    user = SimpleNamespace(
        user_id=12,
        document_number="123456",
        first_names="Ana",
        last_names="Perez",
        email="ana@example.test",
        password_hash=hash_password(password),
    )
    sessions = FakeSessions()
    audit = FakeAudit()
    service = LoginServiceImpl(
        users=FakeUsers(user),
        sessions=sessions,
        audit=audit,
        unit_of_work=FakeUnitOfWork(),
    )

    response = await service.execute(
        LoginRequest(numero_documento="123456", contrasena=password)
    )

    assert sessions.created
    assert audit.user_id == user.user_id
    assert response.usuario.is_principal
    assert response.usuario.rol == "owner"
    assert response.modulos == ["inventory", "sales"]


@pytest.mark.asyncio
async def test_login_service_rejects_invalid_password_without_writing() -> None:
    user = SimpleNamespace(
        user_id=12,
        document_number="123456",
        first_names="Ana",
        last_names="Perez",
        email="ana@example.test",
        password_hash=hash_password("mycell-password"),
    )
    sessions = FakeSessions()
    audit = FakeAudit()
    service = LoginServiceImpl(
        users=FakeUsers(user),
        sessions=sessions,
        audit=audit,
        unit_of_work=FakeUnitOfWork(),
    )

    with pytest.raises(InvalidCredentials):
        await service.execute(
            LoginRequest(numero_documento="123456", contrasena="wrong-password")
        )

    assert not sessions.created
    assert audit.user_id is None


@pytest.mark.asyncio
async def test_login_service_rolls_back_when_audit_action_is_missing() -> None:
    password = "mycell-password"
    user = SimpleNamespace(
        user_id=12,
        document_number="123456",
        first_names="Ana",
        last_names="Perez",
        email="ana@example.test",
        password_hash=hash_password(password),
    )
    sessions = FakeSessions()
    audit = FakeAudit()
    audit.error = AuditActionNotFound("identity.not_configured")
    unit_of_work = FakeUnitOfWork()
    service = LoginServiceImpl(
        users=FakeUsers(user),
        sessions=sessions,
        audit=audit,
        unit_of_work=unit_of_work,
    )

    with pytest.raises(AuditActionNotFound):
        await service.execute(
            LoginRequest(numero_documento="123456", contrasena=password)
        )

    assert isinstance(unit_of_work.rollback_exception, AuditActionNotFound)


@pytest.mark.asyncio
async def test_logout_service_closes_session_and_records_audit() -> None:
    session_id = uuid4()
    sessions = FakeSessions()
    audit = FakeAudit()
    service = LogoutServiceImpl(
        sessions=sessions,
        audit=audit,
        unit_of_work=FakeUnitOfWork(),
    )

    await service.execute(session_id, 12)

    assert sessions.closed
    assert audit.logout_user_id == 12


@pytest.mark.asyncio
async def test_logout_service_is_idempotent_without_audit() -> None:
    session_id = uuid4()
    sessions = FakeSessions(close_result=False)
    audit = FakeAudit()
    service = LogoutServiceImpl(
        sessions=sessions,
        audit=audit,
        unit_of_work=FakeUnitOfWork(),
    )

    await service.execute(session_id, 12)

    assert sessions.closed
    assert audit.logout_user_id is None


class FakeLogoutService:
    def __init__(self, error: Exception | None = None):
        self.error = error

    async def execute(self, session_id, user_id):
        if self.error:
            raise self.error


def override_logout_dependencies(service: FakeLogoutService) -> UserContext:
    context = UserContext(
        user_id=12,
        role="owner",
        store_id=None,
        modules=frozenset(),
        permissions=frozenset(),
        is_principal=True,
    )
    app.dependency_overrides[get_logout_user] = lambda: context
    app.dependency_overrides[get_logout_service] = lambda: service
    return context


@pytest.mark.asyncio
async def test_logout_endpoint_returns_contract_and_200() -> None:
    session_id = uuid4()
    expires_at = datetime.now(UTC) + timedelta(minutes=30)
    token, _ = create_access_token(12, session_id, expires_at)
    service = FakeLogoutService()
    override_logout_dependencies(service)
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.post(
                "/api/auth/logout",
                headers={"Authorization": f"Bearer {token}"},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {"message": "Sesión cerrada"}


@pytest.mark.asyncio
async def test_logout_endpoint_returns_controlled_500_on_database_failure() -> None:
    session_id = uuid4()
    expires_at = datetime.now(UTC) + timedelta(minutes=30)
    token, _ = create_access_token(12, session_id, expires_at)
    service = FakeLogoutService(SQLAlchemyError("database unavailable"))
    override_logout_dependencies(service)
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.post(
                "/api/auth/logout",
                headers={"Authorization": f"Bearer {token}"},
            )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 500
    assert response.json() == {"detail": {"message": "Error interno del servidor"}}
