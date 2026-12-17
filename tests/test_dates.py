from datetime import date

from app.shared.dates import local_day_range


def test_local_day_range_uses_configured_business_timezone() -> None:
    start, end = local_day_range(date(2026, 1, 15))

    assert start.isoformat() == "2026-01-15T05:00:00+00:00"
    assert end.isoformat() == "2026-01-16T05:00:00+00:00"
