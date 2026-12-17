from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.cash.repository.cash_repository import SqlAlchemyCashRepository
from app.modules.cash.service.impl.cash_service_impl import CashServiceImpl
from app.shared.database import get_db_session


def get_cash_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> CashServiceImpl:
    return CashServiceImpl(SqlAlchemyCashRepository(session))
