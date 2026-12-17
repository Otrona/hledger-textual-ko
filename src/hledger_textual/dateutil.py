"""Date arithmetic utilities."""

from __future__ import annotations

import calendar
import re
from datetime import date

_ISO_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


def validate_iso_date(value: str) -> bool:
    """Return True if value is a syntactically valid YYYY-MM-DD date.

    Args:
        value: The date string to validate.

    Returns:
        True if value matches YYYY-MM-DD AND represents a real calendar date.
    """
    return describe_iso_date_error(value) is None


def describe_iso_date_error(value: str) -> str | None:
    """Explain why *value* is not a valid YYYY-MM-DD date.

    Returns a short, user-facing message naming the part that is wrong, or
    ``None`` when the date is valid.  Empty input is reported as missing
    rather than malformed; widgets that should stay quiet while a field is
    still empty can skip the check.

    Args:
        value: The date string to validate.

    Returns:
        A human-readable reason, or ``None`` if the date is valid.
    """
    if not value:
        return "날짜를 입력해 주세요"

    match = _ISO_DATE_RE.match(value)
    if not match:
        return "YYYY-MM-DD 형식으로 입력해 주세요 (예: 2026-01-31)"

    year, month, day = (int(part) for part in match.groups())
    if not 1900 <= year <= 2200:
        return "연도는 1900~2200 사이여야 합니다"
    if not 1 <= month <= 12:
        return "월은 01~12 사이여야 합니다"
    try:
        date(year, month, day)
    except ValueError:
        return "그 달에 없는 날짜입니다"
    return None


def prev_month(d: date) -> date:
    """Return the first day of the month before *d*.

    Args:
        d: A date whose month to decrement.

    Returns:
        A new date set to the first of the previous month.
    """
    month, year = d.month - 1, d.year
    if month < 1:
        month, year = 12, year - 1
    return d.replace(year=year, month=month, day=1)


def next_month(d: date) -> date:
    """Return the first day of the month after *d*.

    Args:
        d: A date whose month to increment.

    Returns:
        A new date set to the first of the next month.
    """
    month, year = d.month + 1, d.year
    if month > 12:
        month, year = 1, year + 1
    return d.replace(year=year, month=month, day=1)


def shift_date_months(d: date, months: int) -> date:
    """Shift a date by *months* months, clamping the day to the target month's last day.

    Args:
        d: The date to shift.
        months: Number of months to shift (positive = forward, negative = backward).

    Returns:
        A new date with the month shifted and the day clamped.
    """
    total_months = d.year * 12 + (d.month - 1) + months
    year = total_months // 12
    month = total_months % 12 + 1
    max_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, max_day))
