"""Money as integer USD cents, parsed exactly.

Fractional cents are refused, never rounded silently. Averages round
half-up through Decimal; subtotals are integer sums, never float casts.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from callline.errors import validation


def parse_cents(value: str, field: str) -> int:
    """Parse a decimal amount into integer cents, refusing fractions."""
    try:
        amount = Decimal(value)
    except InvalidOperation:
        raise validation("bad_money", f"{field} {value!r} is not an amount") from None
    if not amount.is_finite():
        raise validation("bad_money", f"{field} {value!r} is not a finite amount")
    cents = amount * 100
    if cents != cents.to_integral_value():
        raise validation(
            "fractional_cents", f"{field} {value!r} has fractional cents; refusing to round"
        )
    return int(cents)


def format_cents(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    whole, part = divmod(abs(cents), 100)
    return f"{sign}{whole}.{part:02d}"


def average_cents(total_cents: int, count: int) -> int:
    """Half-up average of a cent total over ``count`` items."""
    if count <= 0:
        raise validation("bad_average", "cannot average over zero items")
    result = (Decimal(total_cents) / Decimal(count)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(result)
