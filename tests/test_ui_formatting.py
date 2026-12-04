"""Locale-aware numbers and dates, without setlocale."""

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from app.ui.formatting import (
    format_change,
    format_date,
    format_day,
    format_decimal,
    format_local_date,
    format_local_datetime,
    format_number,
    format_price,
    format_ter_percent,
)


def test_missing_and_non_finite_numbers_are_not_zero():
    assert format_number(None, "pl") is None
    assert format_number(True, "en") is None
    assert format_number(False, "pl") is None
    assert format_number(float("nan"), "pl") is None
    assert format_number(float("inf"), "en") is None
    assert format_number("100", "pl") is None


def test_ter_percent_keeps_a_small_fee_and_zero():
    """Four-decimal rounding would print 0.00001 percent as 0."""
    tiny = float(Decimal("0.0000001"))
    fee = float(Decimal("0.0007"))
    assert format_ter_percent(tiny, "pl") == "0,00001"
    assert format_ter_percent(tiny, "en") == "0.00001"
    assert format_ter_percent(fee, "pl") == "0,07"
    assert format_ter_percent(fee, "en") == "0.07"
    assert format_ter_percent(0, "pl") == "0"
    assert format_ter_percent(0.0, "en") == "0"
    assert format_ter_percent(None, "pl") is None
    assert format_number(tiny * 100, "pl") == "0"


def test_zero_stays_zero_in_both_languages():
    assert format_number(0, "pl") == "0"
    assert format_number(0.0, "en") == "0"
    assert format_number(-0.0, "pl") == "0"


def test_thousands_and_decimals_follow_the_language():
    assert format_number(10000000, "pl") == "10\u00a0000\u00a0000"
    assert format_number(10000000, "en") == "10,000,000"
    assert format_number(-2000000, "pl") == "-2\u00a0000\u00a0000"
    assert format_number(-2000000, "en") == "-2,000,000"
    assert format_number(15.6, "pl") == "15,6"
    assert format_number(15.6, "en") == "15.6"
    assert format_number(100000, "de") == "100\u00a0000"
    assert format_number(Decimal("1234567890123.45"), "en") == (
        "1,234,567,890,123.45"
    )
    assert format_number(Decimal("1234567890123.45"), "pl") == (
        "1\u00a0234\u00a0567\u00a0890\u00a0123,45"
    )
    assert format_number(Decimal("0.10000000"), "en") == "0.1"
    assert format_number(Decimal("1000.00000000"), "pl") == "1\u00a0000"


def test_dates_use_the_utc_calendar_day():
    instant = datetime(2025, 12, 31, tzinfo=timezone.utc)
    assert format_date(instant, "pl") == "31.12.2025"
    assert format_date(instant, "en") == "Dec 31, 2025"
    assert format_date(instant, "de") == "31.12.2025"
    # 00:30 at UTC+2 is still the previous UTC date.
    shifted = datetime(2026, 4, 1, 0, 30, tzinfo=timezone(timedelta(hours=2)))
    assert format_date(shifted, "pl") == "31.03.2026"
    assert format_date(shifted, "en") == "Mar 31, 2026"
    naive = datetime(2026, 3, 31)
    assert format_date(naive, "en") == "Mar 31, 2026"
    assert format_date(None, "pl") is None
    assert format_date("2026-03-31", "en") is None


def test_price_keeps_two_to_four_decimals_from_decimal():
    assert format_price(Decimal("227.50000000"), "pl") == "227,50"
    assert format_price(Decimal("7.37600000"), "pl") == "7,376"
    assert format_price(Decimal("3487.97090000"), "pl") == "3\u00a0487,9709"
    assert format_price(Decimal("3487.97090000"), "en") == "3,487.9709"
    # Rounded half-even in Decimal, not through float.
    assert format_price(Decimal("1.23456789"), "en") == "1.2346"
    assert format_price(None, "pl") is None


def test_tiny_price_is_not_shown_as_zero():
    """Four places would turn this price into 0.0000."""
    assert format_price(Decimal("0.00001234"), "en") == "0.00001234"
    assert format_price(Decimal("0E-8"), "en") == "0.00"


def test_price_never_goes_through_float():
    """Near 1e12 a float is 999999999999.000244..., which reads .0002."""
    assert (
        format_price(Decimal("999999999999.0003"), "en")
        == "999,999,999,999.0003"
    )


def test_change_has_a_sign_and_two_decimals():
    assert format_change(Decimal("1.2449"), "pl") == "+1,24"
    assert format_change(Decimal("-0.625"), "en") == "-0.62"
    assert format_change(Decimal("0"), "en") == "0.00"
    assert format_change(None, "en") is None


def test_day_formats_a_calendar_date():
    assert format_day(date(2026, 9, 28), "pl") == "28.09.2026"
    assert format_day(date(2026, 9, 28), "en") == "Sep 28, 2026"
    assert format_day(None, "pl") is None


def test_small_prices_keep_four_significant_digits():
    """A sub-cent price is not rounded to one significant digit."""
    assert format_price(Decimal("0.00006000"), "en") == "0.00006"
    assert format_price(Decimal("0.00123456"), "en") == "0.001235"
    assert format_price(Decimal("0.01234500"), "pl") == "0,01234"
    assert format_price(Decimal("0.12345678"), "en") == "0.1235"


def test_local_datetime_uses_warsaw_time():
    winter = datetime(2026, 10, 28, 13, 5, tzinfo=timezone.utc)
    summer = datetime(2026, 7, 1, 12, 5, tzinfo=timezone.utc)
    assert format_local_datetime(winter, "pl") == "28.10.2026, 14:05"
    assert format_local_datetime(winter, "en") == "Oct 28, 2026, 14:05"
    assert format_local_datetime(summer, "pl") == "01.07.2026, 14:05"
    assert format_local_datetime(winter.replace(tzinfo=None), "pl") == (
        "28.10.2026, 14:05"
    )
    assert format_local_datetime(None, "pl") is None


def test_local_date_crosses_midnight_in_warsaw():
    late = datetime(2026, 10, 28, 23, 30, tzinfo=timezone.utc)
    assert format_local_date(late, "pl") == "29.10.2026"
    assert format_local_date(late, "en") == "Oct 29, 2026"


def test_local_formatters_return_none_without_a_datetime():
    """A plain date has no time of day to move into Polish time."""
    assert format_local_date(None, "pl") is None
    assert format_local_date(date(2026, 10, 28), "en") is None
    assert format_local_datetime(date(2026, 10, 28), "pl") is None
    assert format_local_datetime("2026-10-28T13:05:00Z", "en") is None


def test_decimal_keeps_its_places_and_follows_the_language():
    """A score shows exactly the digits the computation produced."""
    assert format_decimal(Decimal("56.25"), "pl") == "56,25"
    assert format_decimal(Decimal("56.25"), "en") == "56.25"
    assert format_decimal(Decimal("50.00"), "pl") == "50,00"
    assert format_decimal(Decimal("0.00"), "en") == "0.00"
    assert format_decimal(Decimal("1"), "pl") == "1"
    assert format_decimal(Decimal("1000000"), "pl") == "1\u00a0000\u00a0000"
    assert format_decimal(Decimal("1000000"), "en") == "1,000,000"
    assert format_decimal(Decimal("1E+2"), "en") == "100"
    assert format_decimal(Decimal("-2.5"), "pl") == "-2,5"
    assert format_decimal(Decimal("-0.00"), "pl") == "0,00"


def test_decimal_returns_none_for_anything_else():
    assert format_decimal(None, "pl") is None
    assert format_decimal(1.5, "pl") is None
    assert format_decimal(Decimal("NaN"), "pl") is None
    assert format_decimal(Decimal("Infinity"), "en") is None
