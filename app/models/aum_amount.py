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
same one the API returns.
"""

from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation

from sqlalchemy import Numeric, Text
from sqlalchemy.types import TypeDecorator

# Sixteen digits before the point and eight after. 10**16 does not fit.
AUM_PRECISION = 24
AUM_SCALE = 8
AUM_QUANTUM = Decimal("0.00000001")
AUM_LIMIT = Decimal(10) ** (AUM_PRECISION - AUM_SCALE)


class UnreadableAum:
    """A stored AUM that is not a decimal.

    Loading the row must not raise. One bad cell would turn every
    read of that fund into HTTP 500. The read model treats this as
    a missing amount.
    """

    def __repr__(self) -> str:
        return "UnreadableAum()"


def quantize_aum(value: Decimal) -> Decimal:
    """Fit one amount to 8 decimal places, half-even.

    ``Decimal('1e400')`` is a real ``Decimal``, but rounding it needs
    more digits than the decimal context allows, so ``quantize``
    raises ``InvalidOperation``. The API turns ``ValueError`` into
    HTTP 422 and would turn anything else into HTTP 500.
    """
    try:
        quantized = value.quantize(AUM_QUANTUM, rounding=ROUND_HALF_EVEN)
    except InvalidOperation as exc:
        raise ValueError("aum is not a finite decimal") from exc
    if not quantized.is_finite() or abs(quantized) >= AUM_LIMIT:
        raise ValueError("aum exceeds Numeric(24, 8)")
    return quantized


def aum_to_json(value: Decimal) -> str:
    """Fixed-point string for one AUM, always 8 digits after the point.

    Pydantic's own JSON encoding of a small ``Decimal`` is ``1E-8``.
    This is the same string SQLite stores and the same spelling a
    price uses.
    """
    return format(quantize_aum(value), "f")


class AumAmount(TypeDecorator):
    """AUM column: exact numeric on PostgreSQL, exact text on SQLite.

    ``load_dialect_impl`` picks the real column type.
    ``process_bind_param`` runs before the value is sent, and
    ``process_result_value`` runs when the value comes back.
    ``cache_ok`` lets SQLAlchemy cache statements that use the column.
    """

    impl = Numeric(AUM_PRECISION, AUM_SCALE)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "sqlite":
            # TEXT, not NUMERIC. NUMERIC would bind through float().
            return dialect.type_descriptor(Text())
        return dialect.type_descriptor(Numeric(AUM_PRECISION, AUM_SCALE))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        try:
            if isinstance(value, bool) or not isinstance(value, Decimal):
                # Decimal(str(value)) keeps a float's short decimal
                # (``0.1``) rather than the binary expansion.
                value = Decimal(str(value))
            if value == 0:
                value = Decimal(0)
            quantized = quantize_aum(value)
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("aum is not a finite decimal") from exc
        if quantized == 0:
            quantized = Decimal(0)
        if dialect.name == "sqlite":
            return aum_to_json(quantized)
        return quantized

    def process_result_value(self, value, dialect):
        if value is None or isinstance(value, UnreadableAum):
            return value
        try:
            if isinstance(value, Decimal):
                number = value
            else:
                number = Decimal(str(value))
            if not number.is_finite():
                return UnreadableAum()
            # A finite decimal that does not fit the column (``1e308``)
            # cannot be shown. Treat it as missing instead of failing
            # the whole response. A cell written outside the app can
            # hold ``1e-50000000``; rounding keeps the edit form from
            # printing it digit by digit.
            return quantize_aum(number)
        except (InvalidOperation, ValueError, ArithmeticError):
            return UnreadableAum()
