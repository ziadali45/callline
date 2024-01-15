from datetime import date

import pytest

from callline import clock, money
from callline.errors import CalllineError


def test_parse_cents_exact():
    assert money.parse_cents("12.34", "fee") == 1234
    assert money.parse_cents("-0.05", "fee") == -5
    assert money.parse_cents("100", "fee") == 10000


def test_parse_cents_refuses_fractional():
    with pytest.raises(CalllineError) as caught:
        money.parse_cents("1.234", "fee")
    assert caught.value.code == "fractional_cents"
    assert caught.value.exit_status == 2


@pytest.mark.parametrize("bad", ["abc", "NaN", "Infinity", ""])
def test_parse_cents_refuses_non_amounts(bad):
    with pytest.raises(CalllineError) as caught:
        money.parse_cents(bad, "fee")
    assert caught.value.code == "bad_money"


def test_format_and_average():
    assert money.format_cents(1234) == "12.34"
    assert money.format_cents(-5) == "-0.05"
    assert money.average_cents(100, 3) == 33
    assert money.average_cents(101, 2) == 51  # half-up, not banker's
    with pytest.raises(CalllineError):
        money.average_cents(100, 0)


def test_percent_of():
    assert money.percent_of(1, 3) == 33.3
    assert money.percent_of(5, 0) == 0.0


def test_add_months_clamps():
    assert clock.add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert clock.add_months(date(2026, 12, 15), 2) == date(2027, 2, 15)
    assert clock.add_months(date(2026, 3, 31), -1) == date(2026, 2, 28)


def test_parse_helpers():
    assert clock.parse_date("2026-02-29") is None
    assert clock.parse_date("2026-02-28") == date(2026, 2, 28)
    parsed = clock.parse_stamp("2026-01-01T10:00:00")
    assert parsed is not None and parsed.tzinfo is not None
    assert clock.parse_stamp("not a stamp") is None
