import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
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
