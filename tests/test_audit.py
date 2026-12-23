import pytest

from app.modules.audit.exceptions import AuditActionNotFound
from app.modules.audit.repository.audit_repository import SqlAlchemyAuditRepository


class FakeSession:
    async def scalar(self, query):
        return None


@pytest.mark.asyncio
async def test_missing_audit_action_is_rejected() -> None:
    repository = SqlAlchemyAuditRepository(FakeSession())

    with pytest.raises(AuditActionNotFound):
        await repository.record(
            user_id=7,
            store_id=None,
            action_code="identity.not_configured",
            detail="Prueba",
        )
