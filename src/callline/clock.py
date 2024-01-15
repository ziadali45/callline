"""The single wall-clock seam.

Domain code never reads the clock directly; it asks here. Tests patch
``now``/``today`` to pin time, and a guard test fails if any other module
imports ``datetime.now``/``date.today`` behind this seam's back.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone


def now() -> datetime:
    return datetime.now(timezone.utc)


def today() -> date:
    return now().date()


def stamp() -> str:
    """ISO-8601 UTC timestamp for audit and record columns."""
    return now().isoformat(timespec="seconds")


def add_months(day: date, months: int) -> date:
    """Calendar month arithmetic with end-of-month clamping."""
    total = day.year * 12 + (day.month - 1) + months
    year, month = divmod(total, 12)
    month += 1
    # Last day of the target month: first of next month minus one day.
    if month == 12:
        first_next = date(year + 1, 1, 1)
    else:
        first_next = date(year, month + 1, 1)
    last_day = (first_next - timedelta(days=1)).day
    return date(year, month, min(day.day, last_day))


def parse_date(value: str) -> date | None:
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def parse_stamp(value: str) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed
