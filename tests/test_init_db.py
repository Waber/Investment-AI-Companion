"""init_db and seed_sample_data against a private in-memory SQLite engine."""

import json
import re
from pathlib import Path

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import init_db as database_initializer
from app.core.database import Base
from app.core.migrations import UnversionedDatabaseError
from app.models.database_models import CompanyDB, FinancialMetricsDB
from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    script_head,
    stamp,
    upgrade_to,
)


@pytest.fixture
def memory_engine():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    yield engine
    engine.dispose()


@pytest.fixture
def session(memory_engine):
    Base.metadata.create_all(bind=memory_engine)
    db = sessionmaker(bind=memory_engine)()
    yield db
    db.close()


# company-shaped pin, see #26
def test_init_db_creates_tables_on_configured_engine(
    monkeypatch, memory_engine, capsys
):
    monkeypatch.setattr(database_initializer, "engine", memory_engine)

    database_initializer.init_db()

    tables = set(inspect(memory_engine).get_table_names())
    assert {"companies", "financial_metrics"} <= tables
    assert "Database schema is at the Alembic head." in capsys.readouterr().out


def test_missing_company_table_is_left_for_create_all(memory_engine):
    database_initializer.require_company_instrument_columns(memory_engine)


def test_init_db_rejects_an_unversioned_companies_table(
    monkeypatch, memory_engine
):
    """Tables without alembic_version are not upgraded automatically.

    The table is unchanged, and no version row is written. The message
    names the adoption command and the objects a hand-added column
    would skip.
    """
    with memory_engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE companies ("
                "id INTEGER PRIMARY KEY, "
                "name VARCHAR(255) NOT NULL, "
                "ticker VARCHAR(20) NOT NULL)"
            )
        )
        connection.execute(
            text("INSERT INTO companies (name, ticker) VALUES ('Old', 'OLD')")
        )
    monkeypatch.setattr(database_initializer, "engine", memory_engine)

    with pytest.raises(UnversionedDatabaseError) as error:
        database_initializer.init_db()

    message = str(error.value)
    assert "Nothing was changed" in message
    assert "--adopt-existing" in message
    assert "alembic stamp head" in message
    assert "ck_companies_instrument_type" in message
    assert "uq_companies_isin" in message
    assert "Do not run `alembic upgrade head`" in message
    assert "Do not run `alembic stamp head` by hand" in message
    assert "CHECK constraints" in message
    with memory_engine.connect() as connection:
        columns = {
            column["name"]
            for column in inspect(connection).get_columns("companies")
        }
        assert columns == {"id", "name", "ticker"}
        assert (
            connection.execute(text("SELECT ticker FROM companies")).scalar()
            == "OLD"
        )
        assert "alembic_version" not in inspect(connection).get_table_names()


@pytest.mark.parametrize("present", ["instrument_type", "isin"])
def test_one_missing_company_column_is_named(memory_engine, present):
    missing = "isin" if present == "instrument_type" else "instrument_type"
    with memory_engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE companies ("
                "id INTEGER PRIMARY KEY, " + present + " VARCHAR(12))"
            )
        )

    with pytest.raises(database_initializer.CompanySchemaError) as error:
        database_initializer.require_company_instrument_columns(memory_engine)

    message = str(error.value)
    assert missing in message
    assert present not in message.split(". This database", 1)[0]
    assert "stamped with revision 0001 or a later one" in message
    assert "the revision its tables really have" in message
    assert "`alembic stamp base`" in message
    assert "--adopt-existing" not in message
    assert "run `alembic stamp head`" not in message


def test_the_company_schema_advice_upgrades_a_falsely_stamped_file(
    tmp_path, capsys
):
    """Old companies stamped at head stops, and the advice repairs it.

    The tables never had a revision applied, so ``alembic stamp base``
    is the revision they really have. ``setup_database.py`` then runs
    ``alembic upgrade head`` from the start of the chain.
    """
    engine = create_engine(f"sqlite:///{tmp_path / 'stamped.db'}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
        connection.execute(
            text(
                "INSERT INTO companies (id, name, ticker) VALUES (1, 'K', 'K')"
            )
        )
    with engine.connect() as connection:
        stamp(connection, "head")

    with pytest.raises(database_initializer.CompanySchemaError):
        database_initializer.init_db(bind=engine)
    with engine.connect() as connection:
        stamp(connection, "base")
    database_initializer.init_db(bind=engine, upgrade_versioned=True)

    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
        row = connection.execute(
            text("SELECT ticker, instrument_type, isin FROM companies")
        ).one()
    engine.dispose()
    assert version == script_head()
    assert row == ("K", "STOCK", None)


def test_the_thesis_schema_advice_upgrades_a_falsely_stamped_file(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'theses.db'}")
    with engine.connect() as connection:
        upgrade_to(connection, "0007")
        connection.execute(
            text(
                "INSERT INTO companies (id, name, ticker) VALUES (1, 'K', 'K')"
            )
        )
        connection.execute(
            text(
                "INSERT INTO theses (company_id, title, body, status) "
                "VALUES (1, 'T', 'B', 'closed')"
            )
        )
        connection.commit()
        stamp(connection, "head")

    with pytest.raises(database_initializer.ThesisSchemaError) as error:
        database_initializer.init_db(bind=engine)
    message = str(error.value)
    assert "stamped with revision 0008 or a later one" in message
    assert "the revision its tables really have" in message
    assert "`alembic stamp 0007`" in message
    assert "python setup_database.py" in message
    assert "create_all" not in message
    with engine.connect() as connection:
        stamp(connection, "0007")
    database_initializer.init_db(bind=engine, upgrade_versioned=True)

    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
        closed_at = connection.execute(
            text("SELECT closed_at FROM theses")
        ).scalar()
    engine.dispose()
    assert version == script_head()
    assert closed_at is not None


def test_missing_theses_table_is_left_for_create_all(memory_engine):
    database_initializer.require_thesis_closed_at_column(memory_engine)


def test_current_theses_table_passes(memory_engine):
    Base.metadata.create_all(bind=memory_engine)
    # Without the table the check would pass on the early return.
    assert "theses" in inspect(memory_engine).get_table_names()

    database_initializer.require_thesis_closed_at_column(memory_engine)


def test_init_db_rejects_unversioned_theses_without_adopting(
    monkeypatch, memory_engine
):
    """An old theses table is not altered when no version is recorded.

    ``alembic stamp head`` would record 0008 without adding the column.
    Startup refuses the database instead, and the column stays absent.
    """
    with memory_engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE theses ("
                "id INTEGER PRIMARY KEY, "
                "company_id INTEGER NOT NULL, "
                "title VARCHAR(200) NOT NULL, "
                "status VARCHAR(6) NOT NULL)"
            )
        )
    monkeypatch.setattr(database_initializer, "engine", memory_engine)

    with pytest.raises(UnversionedDatabaseError) as error:
        database_initializer.init_db()

    assert "Nothing was changed" in str(error.value)
    with memory_engine.connect() as connection:
        columns = {
            column["name"]
            for column in inspect(connection).get_columns("theses")
        }
        assert "closed_at" not in columns
        assert "alembic_version" not in inspect(connection).get_table_names()


def test_init_db_is_safe_to_repeat(monkeypatch, memory_engine):
    monkeypatch.setattr(database_initializer, "engine", memory_engine)

    database_initializer.init_db()
    database_initializer.init_db()

    assert "companies" in inspect(memory_engine).get_table_names()


# company-shaped pin, see #26
def test_seed_sample_data_inserts_companies_and_apple_metrics(session):
    assert database_initializer.seed_sample_data(session) is True

    tickers = sorted(row.ticker for row in session.query(CompanyDB))
    assert tickers == ["AAPL", "MSFT", "TSLA"]
    apple = session.query(CompanyDB).filter_by(ticker="AAPL").one()
    metrics = session.query(FinancialMetricsDB).all()
    assert len(metrics) == 2
    assert {row.company_id for row in metrics} == {apple.id}
    assert {row.period_type for row in metrics} == {"annual"}
    assert sorted(row.period_end.year for row in metrics) == [2022, 2023]


def test_sample_rows_are_stored_as_synthetic_demo_data(session):
    """Made-up sample figures must not look like the owner's own data.

    The /ui synthetic badge reads ``is_synthetic``, and a ``manual``
    source reads as data the owner typed in.
    """
    database_initializer.seed_sample_data(session)

    companies = session.query(CompanyDB).all()
    assert len(companies) == 3
    assert {row.is_synthetic for row in companies} == {True}
    assert {row.source for row in companies} == {"demo"}
    metrics = session.query(FinancialMetricsDB).all()
    assert len(metrics) == 2
    assert {row.source for row in metrics} == {"demo"}


def test_known_tickers_match_the_write_pattern():
    """Seed and demo tickers already match the PR #61 pattern.

    No cleanup migration is added. A ticker outside this pattern is
    not in the repository's sample data.
    """
    from app.models.company import TICKER_PATTERN

    pattern = re.compile(TICKER_PATTERN)
    for ticker in ("AAPL", "MSFT", "TSLA"):
        assert pattern.fullmatch(ticker)
    fixture = json.loads(
        (
            Path(__file__).resolve().parents[1] / "fixtures" / "demo-v1.json"
        ).read_text()
    )
    for item in fixture["companies"]:
        assert pattern.fullmatch(item["company"]["ticker"])


def test_operator_docs_do_not_offer_adding_columns_by_hand():
    root = Path(__file__).resolve().parents[1]
    for relative in ("README.md", "docs/api-demo.md"):
        text = (root / relative).read_text()
        assert "or add the columns" not in text
        assert "or the columns added" not in text
        assert "ck_companies_instrument_type" in text
        assert "uq_companies_isin" in text
        assert "alembic stamp head" in text


def test_seed_sample_data_skips_when_data_exists(session, capsys):
    session.add(CompanyDB(name="Existing", ticker="EXST"))
    session.commit()

    assert database_initializer.seed_sample_data(session) is False

    assert session.query(CompanyDB).count() == 1
    assert session.query(FinancialMetricsDB).count() == 0
    assert "already contains data" in capsys.readouterr().out


# company-shaped pin, see #26
def test_seed_sample_data_runs_once(session):
    database_initializer.seed_sample_data(session)
    database_initializer.seed_sample_data(session)

    assert session.query(CompanyDB).count() == 3
    assert session.query(FinancialMetricsDB).count() == 2


def test_a_failed_metrics_insert_leaves_no_sample_companies(memory_engine):
    """The seed writes all sample rows or none.

    create_all keeps an older financial_metrics table without the
    metric columns, so the metrics insert fails after the companies
    were added. setup_database.py then says no sample rows were
    written, which must stay true.
    """
    Base.metadata.create_all(bind=memory_engine, tables=[CompanyDB.__table__])
    with memory_engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE financial_metrics ("
                "id INTEGER PRIMARY KEY, "
                "company_id INTEGER NOT NULL REFERENCES companies(id), "
                "period_end DATETIME NOT NULL, "
                "period_type VARCHAR(20) NOT NULL)"
            )
        )
    db = sessionmaker(bind=memory_engine)()
    try:
        with pytest.raises(Exception):
            database_initializer.seed_sample_data(db)
    finally:
        db.close()

    with memory_engine.connect() as connection:
        count = connection.execute(
            text("SELECT COUNT(*) FROM companies")
        ).scalar_one()
    assert count == 0


def test_a_python_error_after_the_flush_rolls_the_session_back(
    session, monkeypatch
):
    """The companies are flushed before the metrics are built.

    The same session must not keep those flushed rows after the
    failure, so a caller that keeps using it does not commit them.
    """

    def broken_metrics(**_kwargs):
        raise ValueError("metrics could not be built")

    monkeypatch.setattr(
        database_initializer, "FinancialMetricsDB", broken_metrics
    )

    with pytest.raises(ValueError):
        database_initializer.seed_sample_data(session)

    assert session.query(CompanyDB).count() == 0
    monkeypatch.undo()
    assert database_initializer.seed_sample_data(session) is True
    assert session.query(CompanyDB).count() == 3


def test_a_database_error_after_the_flush_leaves_the_session_usable(
    session, memory_engine
):
    """A trigger aborts the first metrics insert.

    Without the rollback the session refuses every later query.
    """
    with memory_engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TRIGGER abort_metrics BEFORE INSERT ON "
                "financial_metrics BEGIN SELECT RAISE(ABORT, 'stop'); END"
            )
        )

    with pytest.raises(Exception):
        database_initializer.seed_sample_data(session)

    assert session.query(CompanyDB).count() == 0


def test_production_code_does_not_call_create_all():
    """Schema changes in app code go through Alembic, not create_all."""
    root = Path(__file__).resolve().parents[1]
    paths = [root / "main.py", root / "setup_database.py"]
    paths.extend(path for path in (root / "app").rglob("*.py"))
    offenders = [
        str(path.relative_to(root))
        for path in paths
        if ".create_all(" in path.read_text()
    ]
    assert offenders == []


def test_init_db_leaves_no_transaction_open_on_a_connection(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'connection.db'}")
    with engine.connect() as connection:
        database_initializer.init_db(bind=connection)

        assert connection.in_transaction() is False
    engine.dispose()


@pytest.mark.parametrize(
    "check",
    [
        database_initializer.require_company_instrument_columns,
        database_initializer.require_thesis_closed_at_column,
    ],
    ids=["companies", "theses"],
)
def test_a_column_check_keeps_the_callers_transaction(tmp_path, check):
    engine = create_engine(f"sqlite:///{tmp_path / 'caller.db'}")
    database_initializer.init_db(bind=engine)
    with engine.connect() as connection:
        connection.begin()
        connection.execute(
            text("INSERT INTO companies (name, ticker) VALUES ('K', 'K')")
        )

        check(connection)

        assert connection.in_transaction() is True
        assert (
            connection.execute(text("SELECT COUNT(*) FROM companies")).scalar()
            == 1
        )
        connection.rollback()
    engine.dispose()
