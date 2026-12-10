"""store financial_metrics money amounts exactly

Revision ID: 0013
Revises: 0012
Create Date: 2026-12-09

Downgrade returns the columns to FLOAT, so each amount becomes the
nearest double; the way down is lossy. On SQLite a cell that is not a
finite double becomes NULL, where the copy would have cast it to 0.0.

A text cell that is not plain ASCII, holds ``_``, or has surrounding
whitespace is not a decimal, the same rule the application reads with
(``is_plain_decimal_text``). The upgrade refuses its row and the
downgrade writes NULL. The rule is copied, not imported, so this
revision does not change when the application does.

PostgreSQL ``ROUND`` rounds a tie in the ninth decimal away from zero.
SQLite and the application round half-even, so a legacy float can
differ by ``1e-8`` between the two databases.

On SQLite the table copy runs with foreign keys off, the way revision
0007 copies ``companies``: the application engine turns them on, and
a row whose company is gone would stop the copy. That row is kept.
``PRAGMA foreign_key_check`` must report no violation the copy did not
start with. ``autocommit_block`` commits the transaction before the
copy, so a connection whose caller left a transaction open is refused
first. The copy commits before Alembic writes the version row, so a
crash between the two leaves 0012 over text columns, or 0013 over
FLOAT columns after a downgrade; both read correctly, and rerunning
the migration is safe. The
helpers are copied from 0007 so this file stays self-contained.
"""

import math
import warnings
from decimal import ROUND_HALF_EVEN, Decimal

import sqlalchemy as sa
from sqlalchemy.exc import SAWarning

from alembic import op

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None

_TABLE = "financial_metrics"
_COLUMNS = (
    "revenue",
    "net_income",
    "total_assets",
    "total_liabilities",
    "total_equity",
)
_NUMERIC = sa.Numeric(28, 8)
_ABS_LIMIT = "100000000000000000000"
_LIMIT = Decimal(_ABS_LIMIT)
_QUANTUM = Decimal("0.00000001")
_LEFTOVER = "_alembic_tmp_financial_metrics"
_TICKER_INDEX = (
    "Skipped unsupported reflection of "
    "expression-based index uq_companies_ticker"
)


class OversizedStatementAmountError(RuntimeError):
    """A legacy amount does not fit ``NUMERIC(28, 8)``; nothing changed."""


class LeftoverBatchCopyError(RuntimeError):
    pass


def upgrade() -> None:
    bind = op.get_bind()
    _refuse_leftover_copy(bind)
    columns = _present_columns(bind)
    if not columns:
        return
    if bind.dialect.name == "postgresql":
        bind.execute(sa.text("SET LOCAL extra_float_digits = 3"))
        _reject(_postgres_bad_ids(bind, columns))
        for column in columns:
            _alter_postgres(column, _NUMERIC, sa.Float(), _pg_rounded(column))
        return
    bad, canonical = _sqlite_legacy_rows(bind, columns)
    _reject(bad)

    def convert(active):
        _rebuild_sqlite(columns, sa.Float(), sa.Text())
        _write_sqlite_canonical_text(active, canonical)

    _with_foreign_keys_off(convert)


def downgrade() -> None:
    bind = op.get_bind()
    _refuse_leftover_copy(bind)
    columns = _present_columns(bind)
    if not columns:
        return
    if bind.dialect.name == "postgresql":
        for column in columns:
            _alter_postgres(
                column, sa.Float(), _NUMERIC, f"{column}::double precision"
            )
        return

    def revert(active):
        _clear_cells_a_float_cannot_hold(active, columns)
        _rebuild_sqlite(columns, sa.Text(), sa.Float())

    _with_foreign_keys_off(revert)


def _refuse_leftover_copy(bind) -> None:
    if bind.dialect.name != "sqlite":
        return
    leftover = bind.execute(
        sa.text(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND lower(name) = :name"
        ),
        {"name": _LEFTOVER},
    ).scalar()
    if leftover is None:
        return
    raise LeftoverBatchCopyError(
        f"The database has a table named {leftover}, left by an "
        "earlier migration of financial_metrics that did not finish. "
        "Nothing was changed. Back up the database file. If "
        "financial_metrics still has every row, drop "
        f"{leftover} and run the migration again. If "
        "financial_metrics is missing, restore the backup taken before "
        "that migration."
    )


def _clear_cells_a_float_cannot_hold(bind, columns) -> None:
    selected = ", ".join(columns)
    rows = bind.execute(
        sa.text(f"SELECT id, {selected} FROM {_TABLE} ORDER BY id")
    ).fetchall()
    for row in rows:
        cleared = [
            column
            for column in columns
            if getattr(row, column) is not None
            and not _fits_a_float(getattr(row, column))
        ]
        if cleared:
            assignments = ", ".join(f"{column} = NULL" for column in cleared)
            bind.execute(
                sa.text(f"UPDATE {_TABLE} SET {assignments} WHERE id = :id"),
                {"id": row.id},
            )


def _fits_a_float(value) -> bool:
    try:
        return math.isfinite(float(_legacy_decimal(value)))
    except (ArithmeticError, ValueError):
        return False


def _present_columns(bind):
    present = {
        column["name"] for column in sa.inspect(bind).get_columns(_TABLE)
    }
    return tuple(column for column in _COLUMNS if column in present)


def _pg_rounded(column):
    return f"ROUND(({column}::text)::numeric, 8)"


def _reject(ids) -> None:
    if not ids:
        return
    listed = ", ".join(str(item) for item in ids)
    raise OversizedStatementAmountError(
        f"financial_metrics ids {listed} have a revenue, net income, "
        "total assets, total liabilities, or total equity outside "
        "Numeric(28, 8), or one that is not finite. "
        "This upgrade did not change those rows."
    )


def _postgres_bad_ids(bind, columns):
    nonfinite = "'NaN'::float8, 'Infinity'::float8, '-Infinity'::float8"
    tests = " OR ".join(
        f"({column} IS NOT NULL AND ({column}::float8 IN ({nonfinite}) "
        f"OR abs({_pg_rounded(column)}) >= {_ABS_LIMIT}))"
        for column in columns
    )
    rows = bind.execute(
        sa.text(f"SELECT id FROM {_TABLE} WHERE {tests} ORDER BY id")
    ).fetchall()
    return [row.id for row in rows]


def _sqlite_legacy_rows(bind, columns):
    selected = ", ".join(columns)
    rows = bind.execute(
        sa.text(f"SELECT id, {selected} FROM {_TABLE} ORDER BY id")
    ).fetchall()
    bad = []
    ready = {}
    for row in rows:
        texts = {}
        for column in columns:
            value = getattr(row, column)
            if value is None:
                continue
            try:
                quantized = _quantized_legacy(value)
            except (ArithmeticError, ValueError):
                quantized = None
            if (
                quantized is None
                or not quantized.is_finite()
                or quantized.copy_abs() >= _LIMIT
            ):
                bad.append(row.id)
                break
            texts[column] = format(quantized, "f")
        else:
            if texts:
                ready[row.id] = texts
    return bad, ready


def _alter_postgres(column, new_type, old_type, using) -> None:
    op.alter_column(
        _TABLE,
        column,
        existing_type=old_type,
        type_=new_type,
        existing_nullable=True,
        postgresql_using=using,
    )


def _rebuild_sqlite(columns, old_type, new_type) -> None:
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message=_TICKER_INDEX,
            category=SAWarning,
        )
        with op.batch_alter_table(_TABLE) as batch:
            for column in columns:
                batch.alter_column(
                    column,
                    existing_type=old_type,
                    type_=new_type,
                    existing_nullable=True,
                )


def _refuse_open_caller_transaction() -> None:
    config = op.get_context().config
    if config is None or not config.attributes.get("caller_transaction_open"):
        return
    raise RuntimeError(
        "Revision 0013 rebuilds financial_metrics on SQLite, and that "
        "copy cannot run while this connection has an open "
        "transaction. This migration did not change the database and "
        "did not commit the transaction. Commit or roll it back, then "
        "run this migration on a connection with no open transaction."
    )


def _pragma(raw, statement):
    cursor = raw.cursor()
    try:
        cursor.execute(statement)
        row = cursor.fetchone()
        return None if row is None else row[0]
    finally:
        cursor.close()


def _dbapi_execute(raw, statement) -> None:
    cursor = raw.cursor()
    try:
        cursor.execute(statement)
    finally:
        cursor.close()


def _foreign_key_violations(bind):
    rows = bind.execute(sa.text("PRAGMA foreign_key_check"))
    return {tuple(row) for row in rows}


def _with_foreign_keys_off(work) -> None:
    # PRAGMA foreign_keys is ignored inside a transaction.
    # autocommit_block commits Alembic's transaction first, so every
    # refusal above has to run before this point. The pragma and the
    # BEGIN go through the DB-API connection: an execute on the
    # SQLAlchemy connection would open a transaction of its own.
    _refuse_open_caller_transaction()
    with op.get_context().autocommit_block():
        bind = op.get_bind()
        raw = bind.connection.dbapi_connection
        previous = _pragma(raw, "PRAGMA foreign_keys")
        restore = "PRAGMA foreign_keys=" + (
            "ON" if previous in (1, "1") else "OFF"
        )
        try:
            _pragma(raw, "PRAGMA foreign_keys=OFF")
            if _pragma(raw, "PRAGMA foreign_keys") not in (0, "0"):
                raise RuntimeError(
                    "SQLite foreign keys stayed on, so financial_metrics "
                    "was not rebuilt."
                )
            _dbapi_execute(raw, "BEGIN")
            before = _foreign_key_violations(bind)
            work(bind)
            introduced = _foreign_key_violations(bind) - before
            if introduced:
                raise RuntimeError(_format_new_violations(introduced))
            _dbapi_execute(raw, "COMMIT")
        except BaseException:
            _abandon_copy(bind, raw, restore)
            raise
        _restore_foreign_keys(bind, raw, restore, quiet=False)


def _abandon_copy(bind, raw, restore) -> None:
    # SQLite rolls back by itself on an interrupt, a full disk, an I/O
    # error, or out of memory, so ROLLBACK only runs while a
    # transaction is open, and a failed ROLLBACK is tried once more.
    # A cleanup error must not replace the error that stopped the copy.
    # If the transaction is still open, the pragma cannot change and
    # autocommit_block would commit the partial copy, so the DB-API
    # connection is closed instead: SQLite then discards the
    # transaction. SQLAlchemy has already closed it when Ctrl-C came
    # inside an execute.
    if bind.invalidated:
        return
    try:
        for _attempt in range(2):
            if not raw.in_transaction:
                break
            try:
                _dbapi_execute(raw, "ROLLBACK")
            except Exception:
                pass
    finally:
        if raw.in_transaction:
            bind.invalidate()
        else:
            _restore_foreign_keys(bind, raw, restore, quiet=True)


def _restore_foreign_keys(bind, raw, statement, *, quiet) -> None:
    # A connection left with foreign keys off must not go back into
    # the pool: soft invalidation lets this migration finish on it and
    # discards it at the next checkout. The value is read back because
    # the pragma is silently ignored inside a transaction.
    wanted = "1" if statement.endswith("ON") else "0"
    try:
        _pragma(raw, statement)
        if str(_pragma(raw, "PRAGMA foreign_keys")) == wanted:
            return
        problem = RuntimeError(
            "SQLite foreign keys could not be restored after the "
            "financial_metrics copy."
        )
    except Exception as error:
        problem = error
    if not bind.invalidated:
        bind.connection.invalidate(soft=True)
    if not quiet:
        raise problem


def _format_new_violations(rows) -> str:
    listed = ", ".join(
        f"{table} rowid {rowid} -> {parent}"
        for table, rowid, parent, _fkid in sorted(
            rows, key=lambda item: (str(item[0]), item[1] or 0)
        )
    )
    return (
        "Rebuilding financial_metrics introduced foreign-key violations "
        f"that were not there before the copy: {listed}. The copy was "
        "rolled back."
    )


def _write_sqlite_canonical_text(bind, canonical) -> None:
    for row_id, texts in canonical.items():
        assignments = ", ".join(f"{column} = :{column}" for column in texts)
        bind.execute(
            sa.text(f"UPDATE {_TABLE} SET {assignments} WHERE id = :id"),
            {"id": row_id, **texts},
        )


def _legacy_decimal(value) -> Decimal:
    if isinstance(value, float):
        if not math.isfinite(value):
            return Decimal("NaN")
        return Decimal(repr(value))
    if isinstance(value, int) and not isinstance(value, bool):
        return Decimal(value)
    if isinstance(value, str) and not _plain_text(value):
        raise ValueError("amount text is not a plain decimal")
    return Decimal(str(value))


def _plain_text(text: str) -> bool:
    return text.isascii() and "_" not in text and text == text.strip()


def _quantized_legacy(value) -> Decimal:
    quantized = _legacy_decimal(value).quantize(
        _QUANTUM, rounding=ROUND_HALF_EVEN
    )
    if quantized.is_zero():
        return Decimal(0).quantize(_QUANTUM)
    return quantized
