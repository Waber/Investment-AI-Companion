"""Application startup builds an empty database and never upgrades one.

Startup runs the real lifespan of ``main.create_app()`` against a
temporary SQLite file. A database that is behind head stops startup
unchanged. ``python setup_database.py`` stays the explicit upgrade.
"""

import asyncio
import hashlib

import pytest
from sqlalchemy import inspect, text

import main
from app.core import init_db as database_initializer
from app.core.config import Settings
from app.core.database import create_db_engine
from app.core.migrations import DatabaseNotAtHeadError
from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    script_head,
    upgrade_to,
)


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


def test_explicit_setup_still_upgrades_a_database_behind_head(tmp_path):
    engine = _behind_head(tmp_path / "setup.db")

    database_initializer.init_db(bind=engine)

    assert _version(engine) == script_head()
    engine.dispose()
