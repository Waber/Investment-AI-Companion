"""Exact AUM storage on PostgreSQL and on SQLite.

A fund's assets under management are a money amount. ``PriceAmount``
is the same idea for a price, and its ``Numeric(20, 8)`` stops just
below one trillion. AUM is allowed up to one quadrillion (``1e15``),
so this column is ``Numeric(24, 8)``: sixteen digits before the
decimal point and eight after. ``1e15`` fits. ``1e16`` does not.

SQLite has no decimal type. A ``Numeric`` column there would bind
through ``float`` and the amount read back would not be the amount
written. This type writes the canonical 8-place string into a TEXT
column and parses that string with ``Decimal``. The string is the
same one the API returns. ``MoneyAmount`` holds the shared column
behaviour; this module fixes the AUM size and the ``aum`` messages.
"""

from decimal import Decimal

from sqlalchemy import Numeric

from app.models.money_amount import (
    MoneyAmount,
    UnreadableAmount,
    quantize_amount,
)

# Sixteen digits before the point and eight after. 10**16 does not fit.
AUM_PRECISION = 24
AUM_SCALE = 8
AUM_QUANTUM = Decimal("0.00000001")
AUM_LIMIT = Decimal(10) ** (AUM_PRECISION - AUM_SCALE)


class UnreadableAum(UnreadableAmount):
    """A stored AUM that is not a decimal.

    Loading the row must not raise. One bad cell would turn every
    read of that fund into HTTP 500. The read model treats this as
    a missing amount.
    """


def quantize_aum(value: Decimal) -> Decimal:
    """Fit one amount to 8 decimal places, half-even.

    ``Decimal('1e400')`` is a real ``Decimal``, but rounding it needs
    more digits than the decimal context allows, so ``quantize``
    raises ``InvalidOperation``. The API turns ``ValueError`` into
    HTTP 422 and would turn anything else into HTTP 500.
    """
    return quantize_amount(
        value, precision=AUM_PRECISION, scale=AUM_SCALE, label="aum"
    )


def aum_to_json(value: Decimal) -> str:
    """Fixed-point string for one AUM, always 8 digits after the point.

    Pydantic's own JSON encoding of a small ``Decimal`` is ``1E-8``.
    This is the same string SQLite stores and the same spelling a
    price uses.
    """
    return format(quantize_aum(value), "f")


class AumAmount(MoneyAmount):
    """AUM column: ``Numeric(24, 8)`` on PostgreSQL, text on SQLite."""

    impl = Numeric(AUM_PRECISION, AUM_SCALE)
    cache_ok = True
    precision = AUM_PRECISION
    scale = AUM_SCALE
    label = "aum"
    unreadable = UnreadableAum
