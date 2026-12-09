"""Exact money columns: ``Numeric(p, s)`` on PostgreSQL, text on SQLite."""

from decimal import ROUND_HALF_EVEN, Decimal

from sqlalchemy import Numeric, Text
from sqlalchemy.types import TypeDecorator


class UnreadableAmount:
    """A stored amount that is not a decimal; readers treat it as missing."""

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"


def is_plain_decimal_text(text: str) -> bool:
    return text.isascii() and "_" not in text and text == text.strip()


def quantize_amount(value, *, precision, scale, label):
    """Round ``value`` half-even to ``scale`` places inside the column."""
    quantum = Decimal(1).scaleb(-scale)
    try:
        quantized = value.quantize(quantum, rounding=ROUND_HALF_EVEN)
    except ArithmeticError as exc:
        raise ValueError(f"{label} is not a finite decimal") from exc
    limit = Decimal(10) ** (precision - scale)
    if not quantized.is_finite() or quantized.copy_abs() >= limit:
        raise ValueError(f"{label} exceeds Numeric({precision}, {scale})")
    return quantized


class MoneyAmount(TypeDecorator):
    """Money column: exact numeric on PostgreSQL, exact text on SQLite.

    ``load_dialect_impl`` picks the real column type.
    ``process_bind_param`` runs before the value is sent, and
    ``process_result_value`` runs when the value comes back.
    ``cache_ok`` lets SQLAlchemy cache statements that use the column.
    A subclass sets ``precision``, ``scale``, ``label``, ``unreadable``,
    and an ``impl`` of the same ``Numeric``.
    """

    impl = Numeric
    cache_ok = True
    precision = 0
    scale = 0
    label = "amount"
    unreadable = UnreadableAmount

    @classmethod
    def quantize(cls, value: Decimal) -> Decimal:
        """Round one amount for this column, or raise ``ValueError``."""
        return quantize_amount(
            value, precision=cls.precision, scale=cls.scale, label=cls.label
        )

    @classmethod
    def to_text(cls, value: Decimal) -> str:
        """The fixed-point string SQLite stores and the API returns."""
        return format(cls.quantize(value), "f")

    def load_dialect_impl(self, dialect):
        if dialect.name == "sqlite":
            # TEXT, not NUMERIC. NUMERIC would bind through float().
            return dialect.type_descriptor(Text())
        return dialect.type_descriptor(Numeric(self.precision, self.scale))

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
            quantized = self.quantize(value)
        except (ArithmeticError, ValueError) as exc:
            raise ValueError(f"{self.label} is not a finite decimal") from exc
        if quantized == 0:
            quantized = Decimal(0)
        if dialect.name == "sqlite":
            return self.to_text(quantized)
        return quantized

    def process_result_value(self, value, dialect):
        if value is None or isinstance(value, UnreadableAmount):
            return value
        try:
            if isinstance(value, Decimal):
                number = value
            elif isinstance(value, str) and not is_plain_decimal_text(value):
                return self.unreadable()
            else:
                number = Decimal(str(value))
            if not number.is_finite():
                return self.unreadable()
            # A finite decimal that does not fit the column (``1e308``)
            # cannot be shown. Treat it as missing instead of failing
            # the whole response. A cell written outside the app can
            # hold ``1e-50000000``; rounding keeps the edit form from
            # printing it digit by digit.
            quantized = self.quantize(number)
        except (ArithmeticError, ValueError):
            return self.unreadable()
        if quantized.is_zero():
            return Decimal(0)
        return quantized
