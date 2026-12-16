from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncEngine

from app.modules.health.repository.health_repository import SqlAlchemyHealthRepository
from app.modules.health.service.impl.health_service_impl import HealthServiceImpl
from app.shared.database import get_engine


def get_health_service(
    engine: Annotated[AsyncEngine, Depends(get_engine)],
) -> HealthServiceImpl:
    return HealthServiceImpl(SqlAlchemyHealthRepository(engine))
