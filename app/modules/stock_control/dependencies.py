from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.stock_control.repository.damage_repository import (
    SqlAlchemyDamageRepository,
)
from app.modules.stock_control.service.impl.damage_service_impl import DamageServiceImpl
from app.shared.database import get_db_session


def get_damage_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> DamageServiceImpl:
    return DamageServiceImpl(SqlAlchemyDamageRepository(session))
