from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.modules.auth.exceptions import InvalidCredentials
from app.modules.auth.schemas.requests import LoginRequest
from app.modules.auth.service.impl.login_service_impl import LoginServiceImpl
from app.shared.security.passwords import hash_password, verify_password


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
    def transaction(self):
        class Transaction:
            async def __aenter__(self):
                return None

            async def __aexit__(self, exc_type, exc, traceback):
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
    def __init__(self):
        self.created = False

    async def create(self, user_id):
        self.created = True
        return SimpleNamespace(
            session_id=uuid4(),
            expires_at=datetime.now(UTC) + timedelta(minutes=30),
        )


class FakeAudit:
    def __init__(self):
        self.user_id = None

    async def record_login(self, user_id):
        self.user_id = user_id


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
