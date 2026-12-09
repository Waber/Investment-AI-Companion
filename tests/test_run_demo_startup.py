"""The seeded demo file passes the real application startup.

``serve_demo`` runs ``main:app``, and its lifespan calls ``init_db()``
on the demo engine. The other run_demo tests replace ``serve`` with a
stub, so they never reach that lifespan.
"""

import asyncio
import hashlib
import sqlite3

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from app.core.database import Base, create_db_engine
from app.core.init_db import init_db
from scripts import run_demo, seed_demo
from tests.company_migration import script_head, upgrade_to
from tests.test_run_demo import restore_process_settings  # noqa: F401


def _start_real_lifespan(statuses):
    async def run():
        import main

        application = main.create_app()
        async with application.router.lifespan_context(application):
            async with AsyncClient(
                transport=ASGITransport(app=application),
                base_url="http://127.0.0.1",
            ) as client:
                statuses.append((await client.get("/ui")).status_code)

    def serve(port):
        asyncio.run(run())

    return serve


@pytest.mark.parametrize(
    "argv", [["--port", "8765"], ["--port", "8765", "--keep"]]
)
def test_seeded_demo_starts_with_database_init(
    tmp_path, monkeypatch, restore_process_settings, argv  # noqa: F811
):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    statuses = []

    code = run_demo.main(
        argv, root=tmp_path, serve=_start_real_lifespan(statuses)
    )

    assert code == 0
    assert statuses == [200]


def test_kept_demo_restarts_with_database_init(
    tmp_path, monkeypatch, restore_process_settings  # noqa: F811
):
    """A second ``--keep`` run starts on the file the first run seeded."""
    monkeypatch.delenv("SECRET_KEY", raising=False)
    statuses = []
    serve = _start_real_lifespan(statuses)

    assert run_demo.main(["--port", "8765"], root=tmp_path, serve=serve) == 0
    assert (
        run_demo.main(["--port", "8765", "--keep"], root=tmp_path, serve=serve)
        == 0
    )

    assert statuses == [200, 200]


def test_keep_refuses_a_demo_file_an_older_version_built(
    tmp_path, monkeypatch, capsys, restore_process_settings  # noqa: F811
):
    """``create_all`` built older demo files without ``alembic_version``.

    ``--keep`` stops on such a file and does not serve. The file is
    left as it was, and the message says how to rebuild it.
    """
    monkeypatch.delenv("SECRET_KEY", raising=False)
    database = tmp_path / "demo" / "investment_demo.db"
    database.parent.mkdir()
    engine = create_db_engine(f"sqlite:///{database}")
    Base.metadata.create_all(bind=engine)
    engine.dispose()
    before = hashlib.sha256(database.read_bytes()).hexdigest()
    served = []

    code = run_demo.main(
        ["--port", "8765", "--keep"], root=tmp_path, serve=served.append
    )

    captured = capsys.readouterr()
    assert code == 1
    assert served == []
    assert "Nothing was changed" in captured.err
    assert "without --keep" in captured.err
    assert hashlib.sha256(database.read_bytes()).hexdigest() == before


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _version(path):
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
    engine.dispose()
    return version


def _demo_file_at_0008(root):
    """A demo file an earlier version of this code left at ``0008``."""
    database = root / "demo" / "investment_demo.db"
    database.parent.mkdir()
    engine = create_db_engine(f"sqlite:///{database}")
    with engine.connect() as connection:
        upgrade_to(connection, "0008")
    engine.dispose()
    return database


def test_dry_run_seed_leaves_an_older_revision_unchanged(tmp_path, capsys):
    database = _demo_file_at_0008(tmp_path)
    before = _digest(database)

    code = seed_demo.main(["--database-url", f"sqlite:///{database}"])

    captured = capsys.readouterr()
    assert code == 1
    assert "A dry run does not upgrade it" in captured.err
    assert "Nothing was changed" in captured.err
    assert "--apply" in captured.err
    assert str(database) not in captured.err
    assert _version(database) == "0008"
    assert _digest(database) == before


def test_dry_run_seed_refuses_an_unversioned_demo_file(tmp_path, capsys):
    database = tmp_path / "old_demo.db"
    engine = create_db_engine(f"sqlite:///{database}")
    Base.metadata.create_all(bind=engine)
    engine.dispose()
    before = _digest(database)

    code = seed_demo.main(["--database-url", f"sqlite:///{database}"])

    captured = capsys.readouterr()
    assert code == 1
    assert "no alembic_version" in captured.err
    assert "Nothing was changed" in captured.err
    assert str(database) not in captured.err
    assert _digest(database) == before


@pytest.mark.parametrize("apply", [False, True], ids=["dry_run", "apply"])
def test_seed_refuses_a_demo_file_with_only_a_revision(
    tmp_path, capsys, apply
):
    database = tmp_path / "version_only.db"
    connection = sqlite3.connect(database)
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
    before = _digest(database)
    argv = ["--database-url", f"sqlite:///{database}"]

    code = seed_demo.main(argv + ["--apply"] if apply else argv)

    captured = capsys.readouterr()
    assert code == 1
    assert "records an Alembic revision and has no tables" in captured.err
    assert "Nothing was changed" in captured.err
    assert str(database) not in captured.err
    assert _digest(database) == before


@pytest.mark.parametrize("apply", [False, True], ids=["dry_run", "apply"])
def test_seed_refuses_current_tables_with_an_empty_version_table(
    tmp_path, capsys, apply
):
    from app.core.database import Base, create_db_engine

    database = tmp_path / "empty_version.db"
    engine = create_db_engine(f"sqlite:///{database}")
    Base.metadata.create_all(bind=engine)
    engine.dispose()
    connection = sqlite3.connect(database)
    try:
        connection.execute(
            "CREATE TABLE alembic_version "
            "(version_num VARCHAR(32) NOT NULL PRIMARY KEY)"
        )
        connection.commit()
    finally:
        connection.close()
    before = _digest(database)
    argv = ["--database-url", f"sqlite:///{database}"]

    code = seed_demo.main(argv + ["--apply"] if apply else argv)

    captured = capsys.readouterr()
    assert code == 1
    assert seed_demo.EMPTY_VERSION_TABLE_MESSAGE in captured.err
    assert str(database) not in captured.err
    assert _digest(database) == before


def test_keep_upgrades_a_demo_file_at_an_older_revision(
    tmp_path, monkeypatch, restore_process_settings  # noqa: F811
):
    """RUN_DEMO.md: the seed upgrades a kept file before serving."""
    monkeypatch.delenv("SECRET_KEY", raising=False)
    database = _demo_file_at_0008(tmp_path)
    statuses = []

    code = run_demo.main(
        ["--port", "8765", "--keep"],
        root=tmp_path,
        serve=_start_real_lifespan(statuses),
    )

    assert code == 0
    assert statuses == [200]
    assert _version(database) == script_head()


@pytest.mark.parametrize("apply", [False, True], ids=["dry_run", "apply"])
def test_seed_refuses_a_demo_file_from_newer_code(tmp_path, capsys, apply):
    database = tmp_path / "newer.db"
    engine = create_db_engine(f"sqlite:///{database}")
    init_db(bind=engine)
    with engine.begin() as connection:
        connection.execute(
            text("UPDATE alembic_version SET version_num = '9999_newer'")
        )
    engine.dispose()
    before = _digest(database)
    argv = ["--database-url", f"sqlite:///{database}"]

    code = seed_demo.main(argv + ["--apply"] if apply else argv)

    captured = capsys.readouterr()
    assert code == 1
    assert "newer version of the code" in captured.err
    assert "Nothing was changed" in captured.err
    assert str(database) not in captured.err
    assert _digest(database) == before
