from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.config.settings import get_settings


def local_day_range(day: date) -> tuple[datetime, datetime]:
    timezone = ZoneInfo(get_settings().timezone)
    start = datetime.combine(day, time.min, tzinfo=timezone).astimezone(UTC)
    end = datetime.combine(day + timedelta(days=1), time.min, tzinfo=timezone)
    return start, end.astimezone(UTC)
