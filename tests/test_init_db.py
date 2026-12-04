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
    assert "Database tables created successfully!" in capsys.readouterr().out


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
    database_initializer.init_db(bind=engine)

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
def test_seed_sample_data_inserts_companies_and_apple_metrics(session, capsys):
    database_initializer.seed_sample_data(session)

    tickers = sorted(row.ticker for row in session.query(CompanyDB))
    assert tickers == ["AAPL", "MSFT", "TSLA"]
    apple = session.query(CompanyDB).filter_by(ticker="AAPL").one()
    metrics = session.query(FinancialMetricsDB).all()
    assert len(metrics) == 2
    assert {row.company_id for row in metrics} == {apple.id}
    assert {row.period_type for row in metrics} == {"annual"}
    assert sorted(row.period_end.year for row in metrics) == [2022, 2023]
    assert "Sample data seeded successfully!" in capsys.readouterr().out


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

    database_initializer.seed_sample_data(session)

    assert session.query(CompanyDB).count() == 1
    assert session.query(FinancialMetricsDB).count() == 0
    assert "already contains data" in capsys.readouterr().out


# company-shaped pin, see #26
def test_seed_sample_data_runs_once(session):
    database_initializer.seed_sample_data(session)
    database_initializer.seed_sample_data(session)

    assert session.query(CompanyDB).count() == 3
    assert session.query(FinancialMetricsDB).count() == 2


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
