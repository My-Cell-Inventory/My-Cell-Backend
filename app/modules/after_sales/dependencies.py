from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.after_sales.repository.claim_repository import SqlAlchemyClaimRepository
from app.modules.after_sales.service.impl.claims_service_impl import ClaimsServiceImpl
from app.shared.database import get_db_session


def get_claims_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> ClaimsServiceImpl:
    return ClaimsServiceImpl(SqlAlchemyClaimRepository(session))
