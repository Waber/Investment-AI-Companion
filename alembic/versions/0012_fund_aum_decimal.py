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

The non-negative check is dropped and created again. PostgreSQL
would otherwise keep the float comparison it recorded when revision
0010 created the check. On SQLite the check text stays ``aum >= 0``.
SQLite applies numeric affinity when one side is a number, so a
negative text is still rejected. This rebuilds ``fund_attributes``
only. It does not rebuild ``companies``.

Batch mode on SQLite reflects ``companies`` through the foreign key.
``uq_companies_ticker`` is an expression index, and SQLAlchemy 2.0.23
warns that it cannot reflect it. The copy does not read that index.
The warning is ignored here, the same way the create-all upgrade
helper ignores it, so a later ``SAWarning`` still surfaces.

This file does not import the application. The literals are frozen
on purpose.

PostgreSQL ``ROUND`` is half away from zero. The application
quantizes half-even. On a legacy row those two rules differ by at
most one unit in the last place, ``1e-8``. A stored float keeps
about 15 significant digits, so the conversion cannot recover
digits the float never held.

Downgrade returns the column to FLOAT and restores the check.
A float cannot hold every 8-place amount, so the way down is the
lossy direction.
"""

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
_PG_ROUNDED = "ROUND(aum::numeric, 8)"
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
    _reject_oversized(bind)
    if bind.dialect.name == "postgresql":
        _alter_postgres(_NUMERIC, sa.Float(), _PG_ROUNDED)
        return
    _rebuild_sqlite(sa.Float(), sa.Text())
    _write_sqlite_canonical_text()


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        _alter_postgres(sa.Float(), _NUMERIC, "aum::double precision")
        return
    _rebuild_sqlite(sa.Text(), sa.Float())


def _reject_oversized(bind) -> None:
    """Abort before any rewrite when the converted amount does not fit.

    Null is not selected. NaN and infinity are named before the
    numeric cast, because that cast rejects them.
    """
    if bind.dialect.name == "postgresql":
        ids = _postgres_oversized_ids(bind)
    else:
        ids = _sqlite_oversized_ids(bind)
    if not ids:
        return
    listed = ", ".join(str(item) for item in ids)
    raise OversizedAumError(
        f"fund_attributes ids {listed} have an AUM outside "
        "Numeric(24, 8) or an AUM that is not finite. "
        "This upgrade did not change those rows."
    )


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


def _sqlite_oversized_ids(bind):
    rows = bind.execute(
        sa.text(
            "SELECT id, CAST(aum AS TEXT) AS aum "
            "FROM fund_attributes WHERE aum IS NOT NULL ORDER BY id"
        )
    ).fetchall()
    bad = []
    for row in rows:
        try:
            quantized = _quantized_legacy(row.aum)
            if not quantized.is_finite() or abs(quantized) >= _AUM_LIMIT:
                bad.append(row.id)
        except (InvalidOperation, ValueError):
            bad.append(row.id)
    return bad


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


def _write_sqlite_canonical_text() -> None:
    """Turn each copied float into the 8-place string the API returns.

    The batch copy casts the old real to text with SQLite's own
    formatting (``10.5``, not ``10.50000000``). This pass writes the
    canonical string. Null stays null.
    """
    bind = op.get_bind()
    rows = bind.execute(
        sa.text("SELECT id, aum FROM fund_attributes WHERE aum IS NOT NULL")
    ).fetchall()
    for row in rows:
        bind.execute(
            sa.text("UPDATE fund_attributes SET aum = :aum WHERE id = :id"),
            {"id": row.id, "aum": _canonical_text(row.aum)},
        )


def _quantized_legacy(value) -> Decimal:
    """The decimal this upgrade stores for one copied SQLite amount."""
    return Decimal(str(value)).quantize(_QUANTUM, rounding=ROUND_HALF_EVEN)


def _canonical_text(value) -> str:
    return format(_quantized_legacy(value), "f")
