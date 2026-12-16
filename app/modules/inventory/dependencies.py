from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.inventory.repository.inventory_repository import (
    SqlAlchemyInventoryRepository,
)
from app.modules.inventory.service.impl.inventory_service_impl import InventoryServiceImpl
from app.shared.database import get_db_session


def get_inventory_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> InventoryServiceImpl:
    return InventoryServiceImpl(SqlAlchemyInventoryRepository(session))
