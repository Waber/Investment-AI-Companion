"""Exact revenue, net income, assets, liabilities, and equity columns."""

from decimal import Decimal

from sqlalchemy import Numeric

from app.models.money_amount import (
    MoneyAmount,
    UnreadableAmount,
    quantize_amount,
)

STATEMENT_PRECISION = 28
STATEMENT_SCALE = 8
STATEMENT_LIMIT = Decimal(10) ** (STATEMENT_PRECISION - STATEMENT_SCALE)
STATEMENT_COLUMNS = (
    "revenue",
    "net_income",
    "total_assets",
    "total_liabilities",
    "total_equity",
)


class UnreadableStatementAmount(UnreadableAmount):
    """A stored statement amount that is not a decimal."""


def quantize_statement_amount(value: Decimal) -> Decimal:
    """Round one amount half-even to 8 places inside ``Numeric(28, 8)``."""
    return quantize_amount(
        value,
        precision=STATEMENT_PRECISION,
        scale=STATEMENT_SCALE,
        label="amount",
    )


def statement_amount_to_json(value: Decimal) -> str:
    """Fixed-point string with 8 places, the same spelling as an AUM."""
    return format(quantize_statement_amount(value), "f")


class StatementAmount(MoneyAmount):
    """Statement amount: ``Numeric(28, 8)`` on PostgreSQL, text on SQLite."""

    impl = Numeric(STATEMENT_PRECISION, STATEMENT_SCALE)
    cache_ok = True
    precision = STATEMENT_PRECISION
    scale = STATEMENT_SCALE
    label = "amount"
    unreadable = UnreadableStatementAmount
