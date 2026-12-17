from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.stores.repository.store_repository import SqlAlchemyStoreRepository
from app.modules.stores.service.impl.stores_service_impl import StoresServiceImpl
from app.shared.database import get_db_session


def get_stores_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> StoresServiceImpl:
    return StoresServiceImpl(SqlAlchemyStoreRepository(session))
