"""setup_database.py forwards adoption and leaves seeding to --seed."""

import hashlib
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

    def fake_init_db(
        adopt_existing=False, upgrade_versioned=False, report=None
    ):
        seen["adopt"] = adopt_existing
        seen["upgrade"] = upgrade_versioned

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), fake_init_db, lambda _db: None),
    )
    setup_database.main(["--adopt-existing"])
    assert seen == {"adopt": True, "upgrade": True}
    assert "Sample data" not in capsys.readouterr().out


def test_default_setup_does_not_adopt(monkeypatch):
    seen = {}

    def fake_init_db(
        adopt_existing=False, upgrade_versioned=False, report=None
    ):
        seen["adopt"] = adopt_existing
        seen["upgrade"] = upgrade_versioned

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), fake_init_db, lambda _db: None),
    )
    setup_database.main([])
    assert seen == {"adopt": False, "upgrade": True}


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
    assert (
        "The database has no tables. Running `alembic upgrade head`"
        in completed.stdout
    )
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
    assert (
        "The tables match the models. Running `alembic stamp head`"
        in completed.stdout
    )
    assert "alembic upgrade head" not in completed.stdout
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


def _versioned_at_0008(path):
    from sqlalchemy import text

    from tests.company_migration import (
        LEGACY_COMPANIES,
        LEGACY_METRICS,
        upgrade_to,
    )

    engine = create_engine("sqlite:///" + path.resolve().as_posix())
    try:
        with engine.begin() as connection:
            connection.execute(text(LEGACY_COMPANIES))
            connection.execute(text(LEGACY_METRICS))
        with engine.connect() as connection:
            upgrade_to(connection, "0008")
    finally:
        engine.dispose()


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_adoption_of_a_versioned_file_behind_head_changes_nothing(tmp_path):
    from app.core.migrations import ADOPT_VERSIONED_MESSAGE

    path = tmp_path / "behind.db"
    _versioned_at_0008(path)
    before = _digest(path)

    completed = _run(["--adopt-existing"], path, tmp_path)

    assert completed.returncode == 1
    assert completed.stderr.splitlines() == [
        SETUP_FAILED,
        ADOPT_VERSIONED_MESSAGE,
    ]
    assert "alembic stamp head" not in completed.stdout
    assert "alembic upgrade head" not in completed.stdout
    assert _digest(path) == before


def test_adoption_of_an_empty_file_builds_nothing(tmp_path):
    from app.core.migrations import NOTHING_TO_ADOPT_MESSAGE

    path = tmp_path / "empty.db"

    completed = _run(["--adopt-existing"], path, tmp_path)

    assert completed.returncode == 1
    assert completed.stderr.splitlines() == [
        SETUP_FAILED,
        NOTHING_TO_ADOPT_MESSAGE,
    ]
    assert "alembic upgrade head" not in completed.stdout
    assert "Checking the existing tables" not in completed.stdout
    assert _table_names(path) == []


def test_setup_names_both_revisions_before_it_upgrades(tmp_path):
    from tests.company_migration import script_head

    path = tmp_path / "behind.db"
    _versioned_at_0008(path)

    completed = _run([], path, tmp_path)

    assert completed.returncode == 0, completed.stderr
    lines = completed.stdout.splitlines()
    progress = (
        f"📋 Current revision 0008, head {script_head()}. "
        "Running `alembic upgrade head`..."
    )
    assert progress in lines
    assert lines.index(progress) < lines.index(
        "Database schema is at the Alembic head."
    )


def test_setup_on_a_file_at_head_says_there_is_nothing_to_upgrade(tmp_path):
    from tests.company_migration import script_head

    path = tmp_path / "head.db"
    assert _run([], path, tmp_path).returncode == 0
    before = _digest(path)

    completed = _run([], path, tmp_path)

    assert completed.returncode == 0, completed.stderr
    assert (
        f"📋 The database is already at the Alembic head {script_head()}."
        in completed.stdout.splitlines()
    )
    assert "Running `alembic" not in completed.stdout
    assert _digest(path) == before


def test_a_revision_with_no_tables_prints_its_fixed_text(tmp_path):
    from app.core.migrations import VERSION_WITHOUT_TABLES_MESSAGE
    from tests.company_migration import script_head

    folder = tmp_path / "PRIVATE-FOLDER-NAME"
    folder.mkdir()
    path = folder / "version_only.db"
    connection = sqlite3.connect(path)
    try:
        connection.execute(
            "CREATE TABLE alembic_version "
            "(version_num VARCHAR(32) NOT NULL PRIMARY KEY)"
        )
        connection.execute(
            "INSERT INTO alembic_version VALUES (?)", (script_head(),)
        )
        connection.commit()
    finally:
        connection.close()
    before = _digest(path)

    completed = _run([], path, tmp_path)

    assert completed.returncode == 1
    assert completed.stderr.splitlines() == [
        SETUP_FAILED,
        VERSION_WITHOUT_TABLES_MESSAGE,
    ]
    assert "PRIVATE-FOLDER-NAME" not in completed.stdout + completed.stderr
    assert "Running `alembic" not in completed.stdout
    assert _digest(path) == before
