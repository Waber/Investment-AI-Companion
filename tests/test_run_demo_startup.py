"""The seeded demo file passes the real application startup.

``serve_demo`` runs ``main:app``, and its lifespan calls ``init_db()``
on the demo engine. The other run_demo tests replace ``serve`` with a
stub, so they never reach that lifespan.
"""

import asyncio
import hashlib

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import Base, create_db_engine
from scripts import run_demo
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
