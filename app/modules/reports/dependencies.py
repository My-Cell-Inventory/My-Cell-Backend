from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.reports.repository.daily_report_repository import (
    SqlAlchemyDailyReportRepository,
)
from app.modules.reports.service.impl.daily_report_service_impl import (
    DailyReportServiceImpl,
)
from app.shared.database import get_db_session


def get_daily_report_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> DailyReportServiceImpl:
    return DailyReportServiceImpl(SqlAlchemyDailyReportRepository(session))
