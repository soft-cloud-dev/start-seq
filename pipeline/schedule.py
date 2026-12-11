"""Timezone-aware scheduling and missed-publication recovery helpers."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover - Python < 3.9 fallback
    from backports.zoneinfo import ZoneInfo  # type: ignore


DEFAULT_TIMEZONE = "Europe/Warsaw"
DEFAULT_PUBLISH_TIME = "07:30:00"
RECOVERY_WINDOW_HOURS = 18


def resolve_publish_datetime(date_str: str, time_str: str = DEFAULT_PUBLISH_TIME, timezone_name: str = DEFAULT_TIMEZONE) -> datetime:
    """Resolve an aware datetime in the edition's target timezone."""
    naive = datetime.fromisoformat(f"{date_str}T{time_str}")
    return naive.replace(tzinfo=ZoneInfo(timezone_name))


def is_due_for_dispatch(
    publish_at: datetime,
    now: Optional[datetime] = None,
    recovery_window_hours: int = RECOVERY_WINDOW_HOURS,
) -> bool:
    """Return True when current time is within [publish_at, publish_at + recovery_window]."""
    current = now or datetime.now(publish_at.tzinfo)
    window_end = publish_at + timedelta(hours=recovery_window_hours)
    return publish_at <= current <= window_end
