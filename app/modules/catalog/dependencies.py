from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.catalog.repository.product_repository import SqlAlchemyProductRepository
from app.modules.catalog.service.impl.product_service_impl import ProductServiceImpl
from app.shared.database import get_db_session


def get_product_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> ProductServiceImpl:
    return ProductServiceImpl(SqlAlchemyProductRepository(session))
