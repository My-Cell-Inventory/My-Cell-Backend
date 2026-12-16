from datetime import date
from typing import Protocol

from app.modules.reports.schemas.responses import DailyReportResponse
from app.shared.security.context import UserContext


class DailyReportService(Protocol):
    async def execute(
        self, context: UserContext, requested_store_id: int | None, day: date
    ) -> list[DailyReportResponse]: ...
