"""setup_database.py forwards adoption and leaves seeding to --seed."""

import os
import sqlite3
import subprocess
import sys
from pathlib import Path

from sqlalchemy import create_engine

import setup_database

ROOT = Path(__file__).resolve().parents[1]


def test_adopt_existing_is_forwarded(monkeypatch, capsys):
    seen = {}

    def fake_init_db(adopt_existing=False):
        seen["adopt"] = adopt_existing

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), fake_init_db, lambda _db: None),
    )
    setup_database.main(["--adopt-existing"])
    assert seen == {"adopt": True}
    assert "Sample data" not in capsys.readouterr().out


def test_default_setup_does_not_adopt(monkeypatch):
    seen = {}

    def fake_init_db(adopt_existing=False):
        seen["adopt"] = adopt_existing

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), fake_init_db, lambda _db: None),
    )
    setup_database.main([])
    assert seen == {"adopt": False}


SETUP_FAILED = "Database setup failed. No sample rows were written."


def _run(args, database_path, cwd):
    env = {
        "PATH": os.environ.get("PATH", ""),
        "SECRET_KEY": "setup-output-test-secret-key-0123456789",
        "DATA_COLLECTOR": "fake",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": str(ROOT),
        "DATABASE_URL": "sqlite:///" + database_path.resolve().as_posix(),
    }
    return subprocess.run(
        [sys.executable, str(ROOT / "setup_database.py"), *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def _table_names(path):
    connection = sqlite3.connect(path)
    try:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
    finally:
        connection.close()
    return sorted(name for (name,) in rows)


def test_setup_says_it_migrates_not_that_it_creates_tables(tmp_path):
    completed = _run([], tmp_path / "empty.db", tmp_path)

    assert completed.returncode == 0, completed.stderr
    assert "alembic upgrade head" in completed.stdout
    assert "Database schema is at the Alembic head." in completed.stdout
    assert "Creating database tables" not in completed.stdout
    assert "tables created" not in completed.stdout


def test_adoption_says_it_checks_before_it_stamps(tmp_path):
    from app.core.database import Base

    path = tmp_path / "create-all.db"
    engine = create_engine("sqlite:///" + path.resolve().as_posix())
    try:
        Base.metadata.create_all(bind=engine)
    finally:
        engine.dispose()

    completed = _run(["--adopt-existing"], path, tmp_path)

    assert completed.returncode == 0, completed.stderr
    assert "Checking the existing tables" in completed.stdout
    assert "Database schema is at the Alembic head." in completed.stdout
    assert "alembic_version" in _table_names(path)


def test_an_unversioned_database_prints_how_to_adopt_it(tmp_path):
    """The message is fixed text with no URL, so the owner sees it."""
    from app.core.migrations import UNVERSIONED_MESSAGE

    path = tmp_path / "unversioned.db"
    connection = sqlite3.connect(path)
    try:
        connection.execute("CREATE TABLE companies (id INTEGER PRIMARY KEY)")
        connection.commit()
    finally:
        connection.close()

    completed = _run([], path, tmp_path)

    assert completed.returncode == 1
    assert completed.stderr.splitlines() == [SETUP_FAILED, UNVERSIONED_MESSAGE]
    assert path.resolve().as_posix() not in completed.stderr
    assert _table_names(path) == ["companies"]


def test_a_refused_adoption_prints_the_mismatch(tmp_path):
    from app.core.migrations import MISMATCH_MESSAGE

    path = tmp_path / "mismatch.db"
    connection = sqlite3.connect(path)
    try:
        connection.execute("CREATE TABLE companies (id INTEGER PRIMARY KEY)")
        connection.commit()
    finally:
        connection.close()

    completed = _run(["--adopt-existing"], path, tmp_path)

    assert completed.returncode == 1
    assert completed.stderr.splitlines() == [SETUP_FAILED, MISMATCH_MESSAGE]
    assert _table_names(path) == ["companies"]
