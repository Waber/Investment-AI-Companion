"""Revision 0013 on SQLite: statement amounts move from FLOAT to text."""

import sqlite3
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import event, inspect, text
from sqlalchemy.exc import OperationalError

from alembic.config import Config
from alembic.script import ScriptDirectory
from app.core.database import create_db_engine
from app.core.migrations import prepare_database
from tests.company_migration import (
    assert_empty_metadata_diff,
    downgrade_to,
    upgrade_to,
)

VERSIONS = Path(__file__).resolve().parents[1] / "alembic" / "versions"

COLUMNS = (
    "revenue",
    "net_income",
    "total_assets",
    "total_liabilities",
    "total_equity",
)

# One row per case: (revenue, net_income, total_assets,
# total_liabilities, total_equity) as floats, then the expected text.
SHARED_EXACT = (
    (
        (383285000000.0, 96995000000.0, 352755000000.0, None, 62146000000.0),
        (
            "383285000000.00000000",
            "96995000000.00000000",
            "352755000000.00000000",
            None,
            "62146000000.00000000",
        ),
    ),
    (
        (0.1, -1234.5, 0, 10.25, -0.0),
        (
            "0.10000000",
            "-1234.50000000",
            "0.00000000",
            "10.25000000",
            "0.00000000",
        ),
    ),
    (
        (9999999999999998.0, 1e19, 9.999999999999998e19, 1e-9, -4e-9),
        (
            "9999999999999998.00000000",
            "10000000000000000000.00000000",
            "99999999999999980000.00000000",
            "0.00000000",
            "0.00000000",
        ),
    ),
)

TIE = (1.000000025, None, None, None, None)
TIE_HALF_EVEN = ("1.00000002", None, None, None, None)
EXACT = SHARED_EXACT + ((TIE, TIE_HALF_EVEN),)


def _version(connection):
    return connection.execute(
        text("SELECT version_num FROM alembic_version")
    ).scalar()


def _types(connection):
    return {
        column["name"]: str(column["type"]).upper()
        for column in inspect(connection).get_columns("financial_metrics")
    }


def _at_0012(path):
    engine = create_db_engine(f"sqlite:///{path}")
    connection = engine.connect()
    upgrade_to(connection, "0012")
    connection.commit()
    connection.execute(
        text("INSERT INTO companies (id, name, ticker) VALUES (1, 'K', 'K')")
    )
    connection.commit()
    return engine, connection


def _insert(connection, row_id, values):
    connection.execute(
        text(
            "INSERT INTO financial_metrics (id, company_id, period_end, "
            "period_type, roe, revenue, net_income, total_assets, "
            "total_liabilities, total_equity) VALUES (:id, 1, :end, "
            "'annual', 0.25, :revenue, :net_income, :total_assets, "
            ":total_liabilities, :total_equity)"
        ),
        {
            "id": row_id,
            "end": f"20{10 + row_id}-12-31 00:00:00",
            **dict(zip(COLUMNS, values)),
        },
    )


def _stored(connection, row_id):
    return connection.execute(
        text(
            "SELECT revenue, net_income, total_assets, total_liabilities, "
            "total_equity FROM financial_metrics WHERE id = :id"
        ),
        {"id": row_id},
    ).one()


def test_alembic_head_is_0013_revising_0012():
    script = ScriptDirectory.from_config(Config("alembic.ini"))
    assert script.get_heads() == ["0013"]
    assert script.get_revision("0013").down_revision == "0012"
    assert script.get_revision("0012").down_revision == "0011"


def test_0013_converts_float_amounts_exactly_and_downgrades(tmp_path):
    engine, connection = _at_0012(tmp_path / "amounts.db")
    try:
        for row_id, (raw, _expected) in enumerate(EXACT, start=1):
            _insert(connection, row_id, raw)
        _insert(connection, 9, (None,) * 5)
        assert "FLOAT" in _types(connection)["revenue"]
        connection.commit()

        upgrade_to(connection, "0013")
        connection.commit()

        assert _version(connection) == "0013"
        types = _types(connection)
        for column in COLUMNS:
            assert types[column] == "TEXT"
        assert "FLOAT" in types["roe"]
        for row_id, (_raw, expected) in enumerate(EXACT, start=1):
            assert tuple(_stored(connection, row_id)) == expected
        assert tuple(_stored(connection, 9)) == (None,) * 5
        assert connection.execute(
            text("SELECT roe FROM financial_metrics WHERE id = 1")
        ).scalar() == pytest.approx(0.25)
        assert_empty_metadata_diff(connection)
        connection.rollback()

        downgrade_to(connection, "0012")
        connection.commit()
        assert _version(connection) == "0012"
        assert "FLOAT" in _types(connection)["revenue"]
        first = _stored(connection, 1)
        assert first.revenue == 383285000000.0
        assert isinstance(first.revenue, float)
        assert first.total_liabilities is None
        second = _stored(connection, 2)
        assert second.revenue == pytest.approx(0.1)
        assert second.net_income == -1234.5
        connection.rollback()

        upgrade_to(connection, "0013")
        connection.commit()
        for row_id, (_raw, expected) in enumerate(EXACT, start=1):
            assert tuple(_stored(connection, row_id)) == expected
    finally:
        connection.close()
        engine.dispose()


def test_0013_reads_back_through_the_model_as_decimals(tmp_path):
    from sqlalchemy.orm import Session

    from app.models.database_models import FinancialMetricsDB

    engine, connection = _at_0012(tmp_path / "model.db")
    _insert(connection, 1, EXACT[0][0])
    _insert(connection, 2, EXACT[1][0])
    connection.commit()
    upgrade_to(connection, "0013")
    connection.commit()
    connection.close()

    with Session(engine) as session:
        first = session.get(FinancialMetricsDB, 1)
        second = session.get(FinancialMetricsDB, 2)
        assert first.revenue == Decimal("383285000000")
        assert isinstance(first.revenue, Decimal)
        assert first.total_liabilities is None
        assert second.revenue == Decimal("0.1")
        assert second.net_income == Decimal("-1234.5")
        assert second.total_assets == Decimal(0)
    engine.dispose()


@pytest.mark.parametrize(
    "bad",
    [
        "'NaN'",
        "1e999",
        "-1e999",
        "1e20",
        "-1e20",
        "'abc'",
        "'1_000'",
        "'\u0661\u0662'",
        "'\xa012'",
    ],
    ids=[
        "nan",
        "infinity",
        "minus_infinity",
        "limit",
        "minus_limit",
        "text",
        "separator",
        "arabic_indic",
        "no_break_space",
    ],
)
def test_0013_refuses_an_amount_that_does_not_fit(tmp_path, bad):
    engine, connection = _at_0012(tmp_path / "bad.db")
    _insert(connection, 1, (10.5, None, None, None, None))
    _insert(connection, 2, (1.0, None, None, None, None))
    _insert(connection, 3, (None, None, None, None, 2.0))
    connection.execute(
        text(f"UPDATE financial_metrics SET total_equity = {bad} WHERE id = 3")
    )
    connection.execute(
        text(f"UPDATE financial_metrics SET net_income = {bad} WHERE id = 2")
    )
    connection.commit()
    before = connection.execute(
        text("SELECT * FROM financial_metrics ORDER BY id")
    ).all()
    connection.close()

    with pytest.raises(RuntimeError) as error:
        with engine.connect() as connection:
            upgrade_to(connection, "0013")

    assert type(error.value).__name__ == "OversizedStatementAmountError"
    assert str(error.value) == (
        "financial_metrics ids 2, 3 have a revenue, net income, total "
        "assets, total liabilities, or total equity outside "
        "Numeric(28, 8), or one that is not finite. "
        "This upgrade did not change those rows."
    )
    with engine.connect() as connection:
        assert _version(connection) == "0012"
        assert "FLOAT" in _types(connection)["revenue"]
        after = connection.execute(
            text("SELECT * FROM financial_metrics ORDER BY id")
        ).all()
        assert after == before
    engine.dispose()


_LEFTOVER = "_alembic_tmp_financial_metrics"


def _tables(connection):
    return set(inspect(connection).get_table_names())


@pytest.mark.parametrize("target", ["0013", "0012"], ids=["up", "down"])
def test_0013_stops_on_a_leftover_batch_copy(tmp_path, target):
    engine, connection = _at_0012(tmp_path / "leftover.db")
    if target == "0012":
        upgrade_to(connection, "0013")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.execute(text(f"CREATE TABLE {_LEFTOVER} (id INTEGER)"))
    connection.commit()
    start = _version(connection)
    start_type = _types(connection)["revenue"]
    connection.close()

    with pytest.raises(RuntimeError) as error:
        with engine.connect() as connection:
            if target == "0012":
                downgrade_to(connection, target)
            else:
                upgrade_to(connection, target)

    assert type(error.value).__name__ == "LeftoverBatchCopyError"
    message = str(error.value)
    assert _LEFTOVER in message
    assert "This migration changed nothing" in message
    assert "sqlite:" not in message
    with engine.connect() as connection:
        assert _version(connection) == start
        assert _types(connection)["revenue"] == start_type
        assert _LEFTOVER in _tables(connection)
        assert _stored(connection, 1).revenue is not None
    engine.dispose()


def test_0013_stops_on_a_renamed_table_left_by_a_batch_copy(tmp_path):
    engine, connection = _at_0012(tmp_path / "renamed.db")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.execute(
        text(f"ALTER TABLE financial_metrics RENAME TO {_LEFTOVER}")
    )
    connection.commit()
    before = connection.execute(text(f"SELECT * FROM {_LEFTOVER}")).all()
    connection.close()

    with pytest.raises(RuntimeError) as error:
        with engine.connect() as connection:
            upgrade_to(connection, "0013")

    assert type(error.value).__name__ == "LeftoverBatchCopyError"
    with engine.connect() as connection:
        assert _version(connection) == "0012"
        tables = _tables(connection)
        assert "financial_metrics" not in tables
        assert _LEFTOVER in tables
        after = connection.execute(text(f"SELECT * FROM {_LEFTOVER}")).all()
        assert after == before
    engine.dispose()


@pytest.mark.parametrize(
    "name",
    [_LEFTOVER.upper(), "_Alembic_Tmp_Financial_Metrics"],
    ids=["upper", "mixed"],
)
def test_0013_stops_on_a_leftover_copy_in_another_case(tmp_path, name):
    engine, connection = _at_0012(tmp_path / "case.db")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.execute(text(f"CREATE TABLE {name} (id INTEGER)"))
    connection.commit()
    connection.close()

    with pytest.raises(RuntimeError) as error:
        with engine.connect() as connection:
            upgrade_to(connection, "0013")

    assert type(error.value).__name__ == "LeftoverBatchCopyError"
    assert f"a table named {name}," in str(error.value)
    assert f"drop {name} and" in str(error.value)
    with engine.connect() as connection:
        assert _version(connection) == "0012"
        assert "FLOAT" in _types(connection)["revenue"]
        assert _stored(connection, 1).revenue == 10.5
    engine.dispose()


def test_0013_downgrade_clears_a_cell_a_float_cannot_hold(tmp_path):
    engine, connection = _at_0012(tmp_path / "down.db")
    upgrade_to(connection, "0013")
    _insert(connection, 1, (None,) * 5)
    _insert(connection, 2, (None,) * 5)
    connection.execute(
        text(
            "UPDATE financial_metrics SET revenue = 'abc', "
            "net_income = 'NaN', total_assets = '1e400', "
            "total_liabilities = '-Infinity', total_equity = '12.5' "
            "WHERE id = 1"
        )
    )
    connection.execute(
        text(
            "UPDATE financial_metrics SET revenue = '-3.25', "
            "net_income = 'sNaN', total_liabilities = 'xyz', "
            "total_equity = 'Infinity' WHERE id = 2"
        )
    )
    connection.commit()
    try:
        downgrade_to(connection, "0012")
        connection.commit()

        assert _version(connection) == "0012"
        assert tuple(_stored(connection, 1)) == (None, None, None, None, 12.5)
        assert tuple(_stored(connection, 2)) == (-3.25, None, None, None, None)
    finally:
        connection.close()
        engine.dispose()


@pytest.mark.parametrize(
    "cell",
    ["1_000", "\u0661\u0662", "\xa012", " 12", "12\n", "12 "],
    ids=[
        "separator",
        "arabic_indic",
        "no_break_space",
        "lead",
        "trail",
        "trail_space",
    ],
)
def test_0013_downgrade_clears_a_cell_that_is_not_plain(tmp_path, cell):
    engine, connection = _at_0012(tmp_path / "plain.db")
    upgrade_to(connection, "0013")
    _insert(connection, 1, (None,) * 5)
    connection.execute(
        text(
            "UPDATE financial_metrics SET revenue = :cell, "
            "total_equity = '12.5' WHERE id = 1"
        ),
        {"cell": cell},
    )
    connection.commit()
    try:
        downgrade_to(connection, "0012")
        connection.commit()

        assert _version(connection) == "0012"
        assert tuple(_stored(connection, 1)) == (None, None, None, None, 12.5)
    finally:
        connection.close()
        engine.dispose()


def _insert_orphan(path, row_id):
    # sqlite3 leaves foreign keys off, as an older build or a raw
    # client did when it stored a row whose company is gone.
    raw = sqlite3.connect(path)
    try:
        raw.execute(
            "INSERT INTO financial_metrics (id, company_id, period_end, "
            "period_type, revenue) VALUES (?, 99, '2030-12-31 00:00:00', "
            "'annual', 7.5)",
            (row_id,),
        )
        raw.commit()
    finally:
        raw.close()


def _foreign_keys(connection):
    return connection.execute(text("PRAGMA foreign_keys")).scalar()


def _orphans(connection):
    return connection.execute(
        text("PRAGMA foreign_key_check(financial_metrics)")
    ).all()


@pytest.mark.parametrize("target", ["0013", "0012"], ids=["up", "down"])
def test_0013_keeps_an_orphan_row_with_foreign_keys_on(tmp_path, target):
    path = tmp_path / "orphan.db"
    engine, connection = _at_0012(path)
    if target == "0012":
        upgrade_to(connection, "0013")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.commit()
    connection.close()
    _insert_orphan(path, 2)

    with engine.connect() as connection:
        assert _foreign_keys(connection) == 1
        connection.rollback()
        if target == "0012":
            downgrade_to(connection, target)
        else:
            upgrade_to(connection, target)
        connection.commit()

        assert _version(connection) == target
        assert _foreign_keys(connection) == 1
        assert _LEFTOVER not in _tables(connection)
        assert float(_stored(connection, 2).revenue) == 7.5
        assert float(_stored(connection, 1).revenue) == 10.5
        assert len(_orphans(connection)) == 1
    engine.dispose()


def test_0013_refuses_a_caller_transaction_and_keeps_it_open(tmp_path):
    engine, connection = _at_0012(tmp_path / "caller.db")
    try:
        _insert(connection, 1, (10.5, None, None, None, None))

        with pytest.raises(RuntimeError, match="open transaction"):
            upgrade_to(connection, "0013")

        connection.rollback()
        assert _version(connection) == "0012"
        assert "FLOAT" in _types(connection)["revenue"]
        assert (
            connection.execute(
                text("SELECT count(*) FROM financial_metrics")
            ).scalar()
            == 0
        )
    finally:
        connection.close()
        engine.dispose()


def test_setup_upgrade_keeps_an_orphan_row(tmp_path):
    path = tmp_path / "setup.db"
    engine, connection = _at_0012(path)
    connection.close()
    _insert_orphan(path, 1)

    prepare_database(engine, upgrade_versioned=True)

    with engine.connect() as connection:
        assert _version(connection) == "0013"
        assert _foreign_keys(connection) == 1
        assert _LEFTOVER not in _tables(connection)
        assert _types(connection)["revenue"] == "TEXT"
        assert _stored(connection, 1).revenue == "7.50000000"
    engine.dispose()


def _load_0013():
    import importlib.util

    path = next(VERSIONS.glob("0013_*.py"))
    spec = importlib.util.spec_from_file_location("revision_0013", path)
    revision = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(revision)
    return revision


def test_0013_rolls_back_a_copy_that_adds_a_violation(tmp_path):
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    revision = _load_0013()
    engine, connection = _at_0012(tmp_path / "violation.db")
    connection.close()

    def adds_an_orphan(active):
        active.execute(
            text(
                "INSERT INTO financial_metrics (id, company_id, period_end, "
                "period_type) VALUES (5, 99, '2030-12-31', 'annual')"
            )
        )

    with engine.connect() as connection:
        context = MigrationContext.configure(connection)
        with pytest.raises(RuntimeError, match="rowid 5 -> companies"):
            with context.begin_transaction(), Operations.context(context):
                revision._with_foreign_keys_off(adds_an_orphan)
        connection.rollback()
        assert _foreign_keys(connection) == 1
        assert (
            connection.execute(
                text("SELECT count(*) FROM financial_metrics")
            ).scalar()
            == 0
        )
    engine.dispose()


@pytest.mark.parametrize("target", ["0013", "0012"], ids=["up", "down"])
def test_0013_keeps_foreign_keys_off_when_they_started_off(tmp_path, target):
    path = tmp_path / "off.db"
    engine, connection = _at_0012(path)
    if target == "0012":
        upgrade_to(connection, "0013")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.commit()
    connection.close()
    _insert_orphan(path, 2)

    with engine.connect() as connection:
        connection.execute(text("PRAGMA foreign_keys=OFF"))
        assert _foreign_keys(connection) == 0
        connection.commit()
        if target == "0012":
            downgrade_to(connection, target)
        else:
            upgrade_to(connection, target)
        connection.commit()

        assert _version(connection) == target
        assert _foreign_keys(connection) == 0
        assert float(_stored(connection, 2).revenue) == 7.5
    engine.dispose()


@pytest.mark.parametrize(
    ("target", "revenue"),
    [("0013", 10.5), ("0012", "abc")],
    ids=["up", "down"],
)
def test_0013_rolls_back_a_copy_that_fails_midway(tmp_path, target, revenue):
    path = tmp_path / "midway.db"
    engine, connection = _at_0012(path)
    if target == "0012":
        upgrade_to(connection, "0013")
    _insert(connection, 1, (revenue, None, None, None, 12.5))
    connection.execute(
        text("CREATE VIEW metrics_view AS SELECT id FROM financial_metrics")
    )
    connection.commit()
    connection.close()
    _insert_orphan(path, 2)

    with engine.connect() as connection:
        start = _version(connection)
        start_type = _types(connection)["revenue"]
        before = connection.execute(
            text("SELECT * FROM financial_metrics ORDER BY id")
        ).all()
        connection.rollback()

        with pytest.raises(OperationalError, match="metrics_view"):
            if target == "0012":
                downgrade_to(connection, target)
            else:
                upgrade_to(connection, target)
        connection.rollback()

        assert _version(connection) == start
        assert _types(connection)["revenue"] == start_type
        assert _foreign_keys(connection) == 1
        assert _LEFTOVER not in _tables(connection)
        after = connection.execute(
            text("SELECT * FROM financial_metrics ORDER BY id")
        ).all()
        assert after == before
    engine.dispose()


@pytest.mark.parametrize("target", ["0013", "0012"], ids=["up", "down"])
def test_0013_does_not_count_an_orphan_in_another_table(tmp_path, target):
    path = tmp_path / "other.db"
    engine, connection = _at_0012(path)
    if target == "0012":
        upgrade_to(connection, "0013")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.commit()
    connection.close()
    raw = sqlite3.connect(path)
    try:
        raw.execute(
            "INSERT INTO fund_attributes (id, company_id) VALUES (1, 77)"
        )
        raw.execute(
            "INSERT INTO notes (id, company_id, body) VALUES (1, 78, 'n')"
        )
        raw.commit()
    finally:
        raw.close()

    with engine.connect() as connection:
        start = connection.execute(text("PRAGMA foreign_key_check")).all()
        assert len(start) == 2
        connection.rollback()
        if target == "0012":
            downgrade_to(connection, target)
        else:
            upgrade_to(connection, target)
        connection.commit()

        assert _version(connection) == target
        after = connection.execute(text("PRAGMA foreign_key_check")).all()
        assert sorted(after) == sorted(start)
    engine.dispose()


def test_0013_restores_foreign_keys_after_sqlite_rolls_back_itself(
    tmp_path,
):
    engine, connection = _at_0012(tmp_path / "interrupt.db")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.commit()
    connection.close()
    calls = []

    def interrupt_once():
        calls.append(1)
        return len(calls) == 1

    def arm(conn, _cursor, statement, *_args):
        if statement.startswith("UPDATE financial_metrics") and not calls:
            raw = conn.connection.dbapi_connection
            raw.set_progress_handler(interrupt_once, 1)

    # An interrupted write makes SQLite roll the transaction back on
    # its own, so the copy has no transaction left to roll back.
    event.listen(engine, "before_cursor_execute", arm)
    with pytest.raises(OperationalError, match="interrupted"):
        prepare_database(engine, upgrade_versioned=True)
    event.remove(engine, "before_cursor_execute", arm)

    with engine.connect() as connection:
        assert _foreign_keys(connection) == 1
        assert _version(connection) == "0012"
        assert "FLOAT" in _types(connection)["revenue"]
        assert _LEFTOVER not in _tables(connection)
        assert _stored(connection, 1).revenue == 10.5
    engine.dispose()


class _CopyFailed(Exception):
    pass


@pytest.mark.parametrize("restore", ["raises", "ignored"])
@pytest.mark.parametrize("copy_fails", [True, False], ids=["copy", "ok"])
def test_0013_discards_a_connection_it_cannot_restore(
    tmp_path, monkeypatch, copy_fails, restore
):
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    revision = _load_0013()
    engine, connection = _at_0012(tmp_path / "restore.db")
    connection.close()
    pragma = revision._pragma

    def restore_fails(raw, statement):
        if statement != "PRAGMA foreign_keys=ON":
            return pragma(raw, statement)
        if restore == "raises":
            raise sqlite3.OperationalError("restore failed")
        return None

    def work(_active):
        if copy_fails:
            raise _CopyFailed

    monkeypatch.setattr(revision, "_pragma", restore_fails)
    if copy_fails:
        expected = _CopyFailed
    elif restore == "raises":
        expected = sqlite3.OperationalError
    else:
        expected = RuntimeError
    with engine.connect() as connection:
        first = connection.connection.dbapi_connection
        context = MigrationContext.configure(connection)
        with pytest.raises(expected) as error:
            with context.begin_transaction(), Operations.context(context):
                revision._with_foreign_keys_off(work)
        connection.rollback()

    assert type(error.value) is expected
    with engine.connect() as connection:
        assert connection.connection.dbapi_connection is not first
        assert _foreign_keys(connection) == 1
    engine.dispose()


def test_0013_rolls_back_and_restores_foreign_keys_on_keyboard_interrupt(
    tmp_path,
):
    engine, connection = _at_0012(tmp_path / "ctrl_c.db")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.commit()
    first = connection.connection.dbapi_connection
    connection.close()

    def stop(_conn, _cursor, statement, *_args):
        if statement.startswith("UPDATE financial_metrics"):
            raise KeyboardInterrupt

    event.listen(engine, "before_cursor_execute", stop)
    with pytest.raises(KeyboardInterrupt):
        prepare_database(engine, upgrade_versioned=True)
    event.remove(engine, "before_cursor_execute", stop)

    with engine.connect() as connection:
        assert connection.connection.dbapi_connection is first
        assert _foreign_keys(connection) == 1
        assert _version(connection) == "0012"
        assert "FLOAT" in _types(connection)["revenue"]
        assert _LEFTOVER not in _tables(connection)
        assert _stored(connection, 1).revenue == 10.5
    engine.dispose()


def test_0013_rolls_back_when_a_reader_blocks_the_commit(tmp_path):
    path = tmp_path / "busy.db"
    engine, connection = _at_0012(path)
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.commit()
    connection.exec_driver_sql("PRAGMA busy_timeout=50")
    first = connection.connection.dbapi_connection
    connection.close()
    reader = sqlite3.connect(path, isolation_level=None)
    try:
        reader.execute("BEGIN")
        reader.execute("SELECT count(*) FROM financial_metrics").fetchall()
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            prepare_database(engine, upgrade_versioned=True)
    finally:
        reader.close()

    with engine.connect() as connection:
        assert connection.connection.dbapi_connection is first
        assert _foreign_keys(connection) == 1
        assert _version(connection) == "0012"
        assert "FLOAT" in _types(connection)["revenue"]
        assert _LEFTOVER not in _tables(connection)
        assert _stored(connection, 1).revenue == 10.5
    prepare_database(engine, upgrade_versioned=True)
    with engine.connect() as connection:
        assert _version(connection) == "0013"
        assert _stored(connection, 1).revenue == "10.50000000"
    engine.dispose()


def test_0013_keeps_the_copy_error_when_rollback_reports_one(
    tmp_path, monkeypatch
):
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    revision = _load_0013()
    engine, connection = _at_0012(tmp_path / "rollback.db")
    connection.close()
    execute = revision._dbapi_execute

    def rollback_reports_an_error(raw, statement):
        execute(raw, statement)
        if statement == "ROLLBACK":
            raise sqlite3.OperationalError("rollback failed")

    def work(_active):
        raise _CopyFailed

    monkeypatch.setattr(revision, "_dbapi_execute", rollback_reports_an_error)
    with engine.connect() as connection:
        first = connection.connection.dbapi_connection
        context = MigrationContext.configure(connection)
        with pytest.raises(_CopyFailed):
            with context.begin_transaction(), Operations.context(context):
                revision._with_foreign_keys_off(work)
        connection.rollback()

    with engine.connect() as connection:
        assert connection.connection.dbapi_connection is first
        assert _foreign_keys(connection) == 1
    engine.dispose()


@pytest.mark.parametrize("interrupts", [1, 1000], ids=["once", "always"])
def test_0013_never_commits_a_copy_whose_rollback_is_interrupted(
    tmp_path, interrupts
):
    from sqlalchemy.exc import PendingRollbackError

    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    revision = _load_0013()
    path = tmp_path / "stuck.db"
    engine, connection = _at_0012(path)
    connection.close()
    calls = []

    def interrupt():
        calls.append(1)
        return len(calls) <= interrupts

    def work(active):
        active.execute(
            text(
                "INSERT INTO financial_metrics (id, company_id, period_end, "
                "period_type) VALUES (5, 1, '2030-12-31', 'annual')"
            )
        )
        active.connection.dbapi_connection.set_progress_handler(interrupt, 1)
        raise _CopyFailed

    with engine.connect() as connection:
        first = connection.connection.dbapi_connection
        context = MigrationContext.configure(connection)
        with pytest.raises(Exception) as error:
            with context.begin_transaction(), Operations.context(context):
                revision._with_foreign_keys_off(work)
        connection.rollback()

    if interrupts == 1:
        assert type(error.value) is _CopyFailed
    else:
        # The connection is closed, so Alembic's own commit of its
        # placeholder transaction fails; the copy error is its context.
        assert type(error.value) is PendingRollbackError
        assert type(error.value.__context__) is _CopyFailed
    fresh = sqlite3.connect(path)
    try:
        stored = fresh.execute("SELECT count(*) FROM financial_metrics")
        assert stored.fetchone() == (0,)
    finally:
        fresh.close()
    with engine.connect() as connection:
        reused = connection.connection.dbapi_connection is first
        assert reused is (interrupts == 1)
        assert _foreign_keys(connection) == 1
    engine.dispose()


def test_0013_keeps_ctrl_c_when_sqlalchemy_closes_the_connection(tmp_path):
    engine, connection = _at_0012(tmp_path / "closed.db")
    _insert(connection, 1, (10.5, None, None, None, None))
    connection.commit()
    connection.close()

    def stop(_cursor, statement, *_args):
        if statement.startswith("UPDATE financial_metrics"):
            raise KeyboardInterrupt

    # Raised inside the execute, so SQLAlchemy invalidates the
    # connection and closes the DB-API connection before 0013 cleans up.
    event.listen(engine, "do_execute", stop)
    with pytest.raises(BaseException) as error:
        prepare_database(engine, upgrade_versioned=True)
    event.remove(engine, "do_execute", stop)

    chain = []
    current = error.value
    while current is not None:
        chain.append(type(current).__name__)
        current = current.__context__
    assert "KeyboardInterrupt" in chain
    assert "ProgrammingError" not in chain
    with engine.connect() as connection:
        assert _foreign_keys(connection) == 1
        assert _version(connection) == "0012"
        assert "FLOAT" in _types(connection)["revenue"]
        assert _LEFTOVER not in _tables(connection)
        assert _stored(connection, 1).revenue == 10.5
    engine.dispose()
