"""Application startup builds an empty database and never upgrades one.

Startup runs the real lifespan of ``main.create_app()`` against a
temporary SQLite file. A database that is behind head stops startup
unchanged. ``python setup_database.py`` stays the explicit upgrade.
"""

import asyncio
import hashlib
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import inspect, text

import main
from app.core import init_db as database_initializer
from app.core.config import Settings
from app.core.database import Base, create_db_engine
from app.core.migrations import (
    ADOPT_VERSIONED_MESSAGE,
    EMPTY_VERSION_ADOPT_MESSAGE,
    EMPTY_VERSION_MATCHING_MESSAGE,
    NOT_AT_HEAD_MESSAGE,
    NOTHING_TO_ADOPT_MESSAGE,
    VERSION_WITHOUT_TABLES_MESSAGE,
    DatabaseAheadOfCodeError,
    DatabaseNotAtHeadError,
    EmptyVersionTableError,
    SchemaMismatchError,
    UnversionedDatabaseError,
    VersionWithoutTablesError,
)
from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    script_head,
    upgrade_to,
)

ROOT = Path(__file__).resolve().parents[1]


def _version(engine):
    with engine.connect() as connection:
        if "alembic_version" not in inspect(connection).get_table_names():
            return None
        return connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _start(monkeypatch, engine):
    monkeypatch.setattr(main, "settings", Settings(_env_file=None))
    monkeypatch.setattr(database_initializer, "engine", engine)
    application = main.create_app()

    async def run():
        async with application.router.lifespan_context(application):
            pass

    asyncio.run(run())


def _behind_head(path):
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
    with engine.connect() as connection:
        upgrade_to(connection, "0008")
    return engine


def test_startup_builds_an_empty_database_to_head(tmp_path, monkeypatch):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'empty.db'}")

    _start(monkeypatch, engine)

    assert _version(engine) == script_head()
    engine.dispose()


def test_startup_on_a_database_at_head_changes_nothing(tmp_path, monkeypatch):
    path = tmp_path / "head.db"
    engine = create_db_engine(f"sqlite:///{path}")
    database_initializer.init_db(bind=engine)
    engine.dispose()
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    _start(monkeypatch, engine)
    engine.dispose()

    assert _digest(path) == before


def test_startup_stops_on_a_database_behind_head(tmp_path, monkeypatch):
    path = tmp_path / "behind.db"
    engine = _behind_head(path)
    engine.dispose()
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(DatabaseNotAtHeadError) as error:
        _start(monkeypatch, engine)

    message = str(error.value)
    assert "Nothing was changed" in message
    assert "python -m scripts.postgres_backup backup" in message
    assert "docs/postgres-backup.md" in message
    assert "python setup_database.py" in message
    assert message.index("backup") < message.index("setup_database.py")
    assert _version(engine) == "0008"
    engine.dispose()
    assert _digest(path) == before


def test_startup_refuses_an_unversioned_matching_database(
    tmp_path, monkeypatch
):
    path = tmp_path / "unversioned.db"
    engine = create_db_engine(f"sqlite:///{path}")
    Base.metadata.create_all(bind=engine)
    with engine.begin() as connection:
        connection.execute(
            text("INSERT INTO companies (name, ticker) VALUES ('K', 'KEEP')")
        )
    engine.dispose()
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(UnversionedDatabaseError):
        _start(monkeypatch, engine)
    engine.dispose()

    assert _digest(path) == before


def test_explicit_setup_still_upgrades_a_database_behind_head(tmp_path):
    engine = _behind_head(tmp_path / "setup.db")

    database_initializer.init_db(bind=engine, upgrade_versioned=True)

    assert _version(engine) == script_head()
    engine.dispose()


def test_init_db_without_arguments_does_not_upgrade(tmp_path):
    path = tmp_path / "default.db"
    engine = _behind_head(path)
    engine.dispose()
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(DatabaseNotAtHeadError) as error:
        database_initializer.init_db(bind=engine)
    engine.dispose()

    assert str(error.value) == NOT_AT_HEAD_MESSAGE
    assert _digest(path) == before


def test_init_db_module_refuses_a_database_behind_head(tmp_path):
    path = tmp_path / "module.db"
    _behind_head(path).dispose()
    before = _digest(path)
    env = {
        "PATH": os.environ.get("PATH", ""),
        "SECRET_KEY": "init-db-module-test-secret-key-0123456789",
        "DATA_COLLECTOR": "fake",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": str(ROOT),
        "DATABASE_URL": "sqlite:///" + path.resolve().as_posix(),
    }

    completed = subprocess.run(
        [sys.executable, "-m", "app.core.init_db"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )

    assert completed.returncode != 0
    assert "DatabaseNotAtHeadError" in completed.stderr
    assert "`python -m app.core.init_db` do not migrate" in " ".join(
        completed.stderr.split()
    )
    assert "Database initialization complete!" not in completed.stdout
    assert _digest(path) == before


def _ahead_of_head(path):
    """A file at a revision these scripts do not have.

    That happens after switching back from a branch with a newer
    revision that was already applied.
    """
    engine = create_db_engine(f"sqlite:///{path}")
    database_initializer.init_db(bind=engine)
    with engine.begin() as connection:
        connection.execute(
            text("UPDATE alembic_version SET version_num = '9999_newer'")
        )
    engine.dispose()


def _assert_newer_code_message(message):
    assert "newer version of the code" in message
    assert "Nothing was changed" in message
    assert "restore a backup" in message
    assert "setup_database.py" not in message
    assert "/" not in message
    assert "\\" not in message


def test_startup_stops_on_a_database_ahead_of_head(tmp_path, monkeypatch):
    path = tmp_path / "ahead.db"
    _ahead_of_head(path)
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(DatabaseAheadOfCodeError) as error:
        _start(monkeypatch, engine)
    engine.dispose()

    _assert_newer_code_message(str(error.value))
    assert _digest(path) == before


def test_explicit_setup_stops_on_a_database_ahead_of_head(tmp_path):
    path = tmp_path / "ahead_setup.db"
    _ahead_of_head(path)
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(DatabaseAheadOfCodeError) as error:
        database_initializer.init_db(bind=engine, upgrade_versioned=True)
    engine.dispose()

    _assert_newer_code_message(str(error.value))
    assert _digest(path) == before


def test_adoption_stops_on_a_database_ahead_of_head(tmp_path):
    path = tmp_path / "adopt_ahead.db"
    _ahead_of_head(path)
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(DatabaseAheadOfCodeError) as error:
        database_initializer.init_db(bind=engine, adopt_existing=True)
    engine.dispose()

    _assert_newer_code_message(str(error.value))
    assert _digest(path) == before


def test_report_is_silent_before_the_unversioned_refusal(tmp_path):
    path = tmp_path / "quiet_unversioned.db"
    engine = create_db_engine(f"sqlite:///{path}")
    Base.metadata.create_all(bind=engine)
    lines = []

    with pytest.raises(UnversionedDatabaseError):
        database_initializer.init_db(
            bind=engine, upgrade_versioned=True, report=lines.append
        )
    engine.dispose()

    assert lines == []


def test_adoption_refuses_a_versioned_database_behind_head(tmp_path):
    path = tmp_path / "adopt_behind.db"
    engine = _behind_head(path)
    engine.dispose()
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(DatabaseNotAtHeadError) as error:
        database_initializer.init_db(bind=engine, adopt_existing=True)

    assert str(error.value) == ADOPT_VERSIONED_MESSAGE
    assert _version(engine) == "0008"
    engine.dispose()
    assert _digest(path) == before


def test_adoption_refuses_an_empty_database(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'adopt_empty.db'}")

    with pytest.raises(SchemaMismatchError) as error:
        database_initializer.init_db(bind=engine, adopt_existing=True)

    assert str(error.value) == NOTHING_TO_ADOPT_MESSAGE
    with engine.connect() as connection:
        assert inspect(connection).get_table_names() == []
    engine.dispose()


def test_adoption_leaves_a_database_at_head_unchanged(tmp_path):
    path = tmp_path / "adopt_head.db"
    engine = create_db_engine(f"sqlite:///{path}")
    database_initializer.init_db(bind=engine)
    engine.dispose()
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    database_initializer.init_db(bind=engine, adopt_existing=True)
    engine.dispose()

    assert _digest(path) == before


def _only_a_version_table(path, revision):
    connection = sqlite3.connect(path)
    try:
        connection.execute(
            "CREATE TABLE alembic_version "
            "(version_num VARCHAR(32) NOT NULL PRIMARY KEY)"
        )
        if revision is not None:
            connection.execute(
                "INSERT INTO alembic_version VALUES (?)", (revision,)
            )
        connection.commit()
    finally:
        connection.close()


@pytest.mark.parametrize("revision", ["head", "0008", "9999_newer"])
def test_startup_refuses_a_revision_with_no_tables(
    tmp_path, monkeypatch, revision
):
    path = tmp_path / "version_only.db"
    _only_a_version_table(
        path, script_head() if revision == "head" else revision
    )
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(VersionWithoutTablesError) as error:
        _start(monkeypatch, engine)
    engine.dispose()

    assert str(error.value) == VERSION_WITHOUT_TABLES_MESSAGE
    assert _digest(path) == before


@pytest.mark.parametrize("adopt_existing", [False, True])
def test_setup_refuses_a_revision_with_no_tables(tmp_path, adopt_existing):
    path = tmp_path / "version_only_setup.db"
    _only_a_version_table(path, script_head())
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(VersionWithoutTablesError):
        database_initializer.init_db(
            bind=engine, adopt_existing=adopt_existing
        )
    engine.dispose()

    assert _digest(path) == before


def test_startup_builds_a_database_with_only_an_empty_version_table(
    tmp_path, monkeypatch
):
    path = tmp_path / "version_table_only.db"
    _only_a_version_table(path, None)

    engine = create_db_engine(f"sqlite:///{path}")
    _start(monkeypatch, engine)

    assert _version(engine) == script_head()
    with engine.connect() as connection:
        assert "companies" in inspect(connection).get_table_names()
    engine.dispose()


def _current_tables_with_an_empty_version_table(path):
    engine = create_db_engine(f"sqlite:///{path}")
    Base.metadata.create_all(bind=engine)
    with engine.begin() as connection:
        connection.execute(
            text("INSERT INTO companies (name, ticker) VALUES ('K', 'KEEP')")
        )
        connection.execute(
            text(
                "CREATE TABLE alembic_version "
                "(version_num VARCHAR(32) NOT NULL PRIMARY KEY)"
            )
        )
    engine.dispose()


def test_adoption_names_an_empty_version_table(tmp_path):
    path = tmp_path / "adopt_empty_version.db"
    _current_tables_with_an_empty_version_table(path)
    before = _digest(path)
    lines = []

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(EmptyVersionTableError) as error:
        database_initializer.init_db(
            bind=engine, adopt_existing=True, report=lines.append
        )
    engine.dispose()

    assert str(error.value) == EMPTY_VERSION_ADOPT_MESSAGE
    assert "already has an Alembic version" not in str(error.value)
    assert lines == []
    assert _digest(path) == before


@pytest.mark.parametrize("upgrade_versioned", [True, False])
def test_setup_refuses_matching_tables_with_an_empty_version_table(
    tmp_path, upgrade_versioned
):
    path = tmp_path / "setup_empty_version.db"
    _current_tables_with_an_empty_version_table(path)
    before = _digest(path)
    lines = []

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(EmptyVersionTableError) as error:
        database_initializer.init_db(
            bind=engine,
            upgrade_versioned=upgrade_versioned,
            report=lines.append,
        )
    engine.dispose()

    assert str(error.value) == EMPTY_VERSION_MATCHING_MESSAGE
    assert lines == []
    assert _digest(path) == before


def test_startup_refuses_matching_tables_with_an_empty_version_table(
    tmp_path, monkeypatch
):
    path = tmp_path / "startup_empty_version.db"
    _current_tables_with_an_empty_version_table(path)
    before = _digest(path)

    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(EmptyVersionTableError):
        _start(monkeypatch, engine)
    engine.dispose()

    assert _digest(path) == before


def test_the_empty_version_table_advice_reaches_head(tmp_path):
    path = tmp_path / "follow_advice.db"
    _current_tables_with_an_empty_version_table(path)
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text("DROP TABLE alembic_version"))

    database_initializer.init_db(bind=engine, adopt_existing=True)

    assert _version(engine) == script_head()
    with engine.connect() as connection:
        kept = connection.execute(text("SELECT ticker FROM companies")).all()
    engine.dispose()
    assert kept == [("KEEP",)]


def test_a_legacy_database_stamped_base_still_upgrades(tmp_path):
    path = tmp_path / "legacy_base.db"
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
        connection.execute(
            text(
                "CREATE TABLE alembic_version "
                "(version_num VARCHAR(32) NOT NULL PRIMARY KEY)"
            )
        )
    lines = []

    database_initializer.init_db(
        bind=engine, upgrade_versioned=True, report=lines.append
    )

    assert lines == [
        f"Current revision base, head {script_head()}. "
        "Running `alembic upgrade head`..."
    ]
    assert _version(engine) == script_head()
    engine.dispose()
