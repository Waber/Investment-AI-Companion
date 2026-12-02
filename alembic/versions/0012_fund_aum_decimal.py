"""store a fund's AUM exactly

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-01

``fund_attributes.aum`` changes from FLOAT. PostgreSQL stores
``NUMERIC(24, 8)``: sixteen digits before the decimal point and
eight after, so ``1e15`` fits and ``1e16`` does not. SQLite stores
the canonical 8-place string as TEXT. A SQLite numeric column would
keep a binary float, and the amount that came back would not be the
amount that was written.

The non-negative check is dropped and created again on PostgreSQL.
PostgreSQL would otherwise keep the float comparison it recorded
when revision 0010 created the check. On SQLite the check text
stays ``aum >= 0``. The column has TEXT affinity, so SQLite compares
the cell with the text ``'0'``, not with a number. A leading ``-``
still sorts below ``'0'``, so a negative amount is refused; text such
as ``'abc'`` is not. The app writes only canonical digits. Ordering the column,
or comparing two AUM texts, is lexical (``'10.25' < '100' < '9.5'``).
No query orders or compares AUM. The price checks use
``CAST(... AS REAL)`` because they compare two text columns with
each other; that cast would not change ``ORDER BY aum``. This
rebuilds ``fund_attributes`` only. It does not rebuild ``companies``.

Batch mode on SQLite reflects ``companies`` through the foreign key.
``uq_companies_ticker`` is an expression index, and SQLAlchemy 2.0.23
warns that it cannot reflect it. The copy does not read that index.
The warning is ignored here, the same way the create-all upgrade
helper ignores it, so a later ``SAWarning`` still surfaces.

This file does not import the application. The literals are frozen
on purpose.

A float is converted from its shortest exact text, not from
``float8::numeric``. That cast turns ``9999999999999998`` into
``10000000000000000``. ``extra_float_digits`` of 0 prints the same
rounded text, so the upgrade sets it to 3 for the transaction.
SQLite's ``CAST(aum AS TEXT)`` prints ``1.0e+16`` for that float.
The rows are read in Python and ``repr`` is the text that is
quantized. PostgreSQL ``ROUND`` is half away from zero. The
application quantizes half-even. On a legacy row those two rules
differ by at most one unit in the last place, ``1e-8``. A stored
float keeps about 15 significant digits, so the conversion cannot
recover digits the float never held.

Downgrade returns the column to FLOAT and restores the check.
A float cannot hold every 8-place amount, so the way down is the
lossy direction.
"""

import math
import warnings
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation

import sqlalchemy as sa
from sqlalchemy.exc import SAWarning

from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None

_NUMERIC = sa.Numeric(24, 8)
# Shortest exact text of the float, then 8 decimal places.
# ``aum::numeric`` is the binary expansion and rounds a fitting
# integer up to 1e16.
_PG_ROUNDED = "ROUND((aum::text)::numeric, 8)"
_AUM_ABS_LIMIT = "10000000000000000"
_AUM_LIMIT = Decimal(_AUM_ABS_LIMIT)
_QUANTUM = Decimal("0.00000001")
_CHECK = "ck_fund_attributes_aum_gte_zero"
# Same message the SQLite reflection of upper(ticker) raises.
_TICKER_INDEX = (
    "Skipped unsupported reflection of "
    "expression-based index uq_companies_ticker"
)


class OversizedAumError(RuntimeError):
    """A legacy AUM does not fit ``NUMERIC(24, 8)``.

    The message lists ``fund_attributes`` ids. The upgrade has not
    rewritten those rows.
    """


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        # 0 prints 9999999999999998 as 10000000000000000. 3 is the
        # precise setting on current and older PostgreSQL.
        bind.execute(sa.text("SET LOCAL extra_float_digits = 3"))
    _reject_oversized(bind)
    if bind.dialect.name == "postgresql":
        _alter_postgres(_NUMERIC, sa.Float(), _PG_ROUNDED)
        return
    _bad, canonical = _sqlite_legacy_rows(bind)
    _rebuild_sqlite(sa.Float(), sa.Text())
    _write_sqlite_canonical_text(canonical)


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        _alter_postgres(sa.Float(), _NUMERIC, "aum::double precision")
        return
    _rebuild_sqlite(sa.Text(), sa.Float())


def _raise_oversized(ids) -> None:
    listed = ", ".join(str(item) for item in ids)
    raise OversizedAumError(
        f"fund_attributes ids {listed} have an AUM outside "
        "Numeric(24, 8) or an AUM that is not finite. "
        "This upgrade did not change those rows."
    )


def _reject_oversized(bind) -> None:
    """Abort before any rewrite when the converted amount does not fit.

    Null is not selected. NaN and infinity are named before the
    numeric cast, because that cast rejects them. PostgreSQL has
    already set ``extra_float_digits`` for this transaction.
    """
    if bind.dialect.name == "postgresql":
        ids = _postgres_oversized_ids(bind)
    else:
        ids, _ready = _sqlite_legacy_rows(bind)
    if not ids:
        return
    _raise_oversized(ids)


def _postgres_oversized_ids(bind):
    nonfinite = "'NaN'::float8, 'Infinity'::float8, '-Infinity'::float8"
    rows = bind.execute(
        sa.text(
            "SELECT id FROM fund_attributes WHERE aum IS NOT NULL AND ("
            f"aum::float8 IN ({nonfinite}) "
            f"OR abs({_PG_ROUNDED}) >= {_AUM_ABS_LIMIT}"
            ") ORDER BY id"
        )
    ).fetchall()
    return [row.id for row in rows]


def _sqlite_legacy_rows(bind):
    """``(bad ids, {id: canonical text})`` from the float column.

    The value is the Python float (or the text ``NaN``), not
    ``CAST(aum AS TEXT)``. That cast prints ``1.0e+16`` for an
    integer that still fits.
    """
    rows = bind.execute(
        sa.text(
            "SELECT id, aum FROM fund_attributes "
            "WHERE aum IS NOT NULL ORDER BY id"
        )
    ).fetchall()
    bad = []
    ready = {}
    for row in rows:
        try:
            quantized = _quantized_legacy(row.aum)
            if not quantized.is_finite() or abs(quantized) >= _AUM_LIMIT:
                bad.append(row.id)
                continue
            ready[row.id] = format(quantized, "f")
        except (InvalidOperation, ValueError):
            bad.append(row.id)
    return bad, ready


def _alter_postgres(new_type, old_type, using: str) -> None:
    """Change ``aum``, then bind the check to the new column type."""
    op.drop_constraint(_CHECK, "fund_attributes", type_="check")
    op.alter_column(
        "fund_attributes",
        "aum",
        existing_type=old_type,
        type_=new_type,
        existing_nullable=True,
        postgresql_using=using,
    )
    op.create_check_constraint(_CHECK, "fund_attributes", "aum >= 0")


def _rebuild_sqlite(old_type, new_type) -> None:
    """Rebuild ``fund_attributes`` once. ``companies`` is not copied.

    The expression index on ``companies.ticker`` cannot be reflected.
    That one warning is ignored. Any other warning still propagates.
    """
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message=_TICKER_INDEX,
            category=SAWarning,
        )
        with op.batch_alter_table("fund_attributes") as batch:
            batch.alter_column(
                "aum",
                existing_type=old_type,
                type_=new_type,
                existing_nullable=True,
            )


def _write_sqlite_canonical_text(canonical) -> None:
    """Replace SQLite's copied text with the 8-place string.

    The batch copy casts the old real with SQLite's own formatting
    (``1.0e+16``, not ``9999999999999998.00000000``). ``canonical``
    was computed from the float, before that copy. Null stays null.
    """
    bind = op.get_bind()
    for row_id, amount in canonical.items():
        bind.execute(
            sa.text("UPDATE fund_attributes SET aum = :aum WHERE id = :id"),
            {"id": row_id, "aum": amount},
        )


def _legacy_decimal(value) -> Decimal:
    """The exact short decimal of one legacy float.

    ``repr`` round-trips the float. ``str`` of SQLite's cast does
    not: ``9999999999999998`` becomes ``1.0e+16``. A float that is
    not finite, and the text ``NaN``, stay non-finite decimals so
    the caller can name the row.
    """
    if isinstance(value, float):
        if not math.isfinite(value):
            return Decimal("NaN")
        return Decimal(repr(value))
    if isinstance(value, int) and not isinstance(value, bool):
        return Decimal(value)
    return Decimal(str(value))


def _quantized_legacy(value) -> Decimal:
    """The decimal this upgrade stores for one copied SQLite amount."""
    return _legacy_decimal(value).quantize(_QUANTUM, rounding=ROUND_HALF_EVEN)
