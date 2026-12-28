import sys
from datetime import date, timedelta

import pytest

from dayctl.cli import resolve_date


def test_resolve_date_aliases():
    today = date.today()
    assert resolve_date("-0") == today.isoformat()
    assert resolve_date("-1") == (today - timedelta(days=1)).isoformat()
    weekdays = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
    for days_ago in range(7):
        day = today - timedelta(days=days_ago)
        name = weekdays[day.weekday()]
        assert resolve_date(name) == day.isoformat()
        assert resolve_date(name[:3]) == day.isoformat()


@pytest.mark.parametrize("raw", ["", "../x", "😀", "-99999999", "-²", "20260317", "2026-W12-2"])
def test_resolve_date_rejects_or_normalizes(raw):
    # Python 3.11 added compact and week dates to date.fromisoformat.
    if raw in ("20260317", "2026-W12-2") and sys.version_info >= (3, 11):
        assert resolve_date(raw) == "2026-03-17"
        return

    with pytest.raises((SystemExit, ValueError, OverflowError)) as exc:
        resolve_date(raw)
    assert isinstance(exc.value, SystemExit)
    assert "Invalid date" in str(exc.value)
