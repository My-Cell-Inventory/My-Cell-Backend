import pytest
from fastapi import HTTPException

from app.shared.security.context import UserContext
from app.shared.security.dependencies import require_module, resolve_store_scope


@pytest.mark.asyncio
async def test_module_permission_requires_both_delegation_and_permission() -> None:
    dependency = require_module("RF-3", "catalog.view_sale_prices")
    context = UserContext(
        user_id=7,
        role="owner",
        store_id=None,
        modules=frozenset({"RF-2"}),
        permissions=frozenset({"catalog.view_sale_prices"}),
    )

    with pytest.raises(HTTPException) as error:
        await dependency(context)

    assert error.value.status_code == 403


def test_manager_store_scope_cannot_be_overridden() -> None:
    manager = UserContext(
        user_id=8,
        role="manager",
        store_id=17,
        modules=frozenset({"RF-4"}),
        permissions=frozenset({"inventory.view"}),
    )

    assert resolve_store_scope(manager, requested_store_id=23) == 17


def test_manager_without_assigned_store_is_forbidden() -> None:
    manager = UserContext(
        user_id=8,
        role="manager",
        store_id=None,
        modules=frozenset({"RF-4"}),
        permissions=frozenset({"inventory.view"}),
    )

    with pytest.raises(HTTPException) as error:
        resolve_store_scope(manager, requested_store_id=None)

    assert error.value.status_code == 403
