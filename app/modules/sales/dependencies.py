from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.sales.repository.sale_repository import SqlAlchemySaleRepository
from app.modules.sales.service.impl.sales_service_impl import SalesServiceImpl
from app.shared.database import get_db_session


def get_sales_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> SalesServiceImpl:
    return SalesServiceImpl(SqlAlchemySaleRepository(session))
