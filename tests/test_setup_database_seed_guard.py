"""setup_database.py --seed must not load sample companies by accident.

The legacy seed writes AAPL, MSFT, and TSLA. A real local database is
PostgreSQL. The command may still fill an empty SQLite file. Anything
else needs --allow-sample-seed, and even then an existing company is
left in place.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "setup_database.py"
SECRET = "test-secret-key-for-pytest-0123456789"
# Distinct from any host or database name the refusal text may use.
URL_TOKEN = "seed-guard-token"
POSTGRES_URL = "postgresql://user:" + URL_TOKEN + "@127.0.0.1:1/" + URL_TOKEN
REAL_SENTENCE = (
    "Do not run `python setup_database.py --seed` on the real database."
)
DOC_PATHS = (
    "README.md",
    "DATABASE_SETUP.md",
    "docs/ide-startup.md",
)


def _run(args, database_url, cwd, extra_env=None):
    env = {
        "PATH": os.environ.get("PATH", ""),
        "SECRET_KEY": SECRET,
        "DATA_COLLECTOR": "fake",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": str(ROOT),
    }
    if database_url is not None:
        env["DATABASE_URL"] = database_url
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def _sqlite_url(path):
    return "sqlite:///" + path.resolve().as_posix()


def _insert_company(url):
    from app.core.database import Base
    from app.models.database_models import CompanyDB

    engine = create_engine(url)
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    try:
        session.add(CompanyDB(name="Existing", ticker="EXST"))
        session.commit()
    finally:
        session.close()
        engine.dispose()


def _tickers(url):
    engine = create_engine(url)
    try:
        with engine.connect() as connection:
            return (
                connection.execute(
                    text("SELECT ticker FROM companies ORDER BY ticker")
                )
                .scalars()
                .all()
            )
    finally:
        engine.dispose()


def _metric_roes(url):
    engine = create_engine(url)
    try:
        with engine.connect() as connection:
            return (
                connection.execute(
                    text("SELECT roe FROM financial_metrics ORDER BY roe")
                )
                .scalars()
                .all()
            )
    finally:
        engine.dispose()


def _bash_blocks(text):
    blocks = []
    kind = None
    lines = []
    for line in text.splitlines():
        if kind is None:
            if line.startswith("```"):
                kind = line.strip().lower()
                lines = []
            continue
        if line.startswith("```"):
            if kind in {"```bash", "```sh"}:
                blocks.append("\n".join(lines))
            kind = None
            continue
        lines.append(line)
    return blocks


def test_cli_refuses_postgresql_without_writing_sample_rows(tmp_path):
    """The acceptance command: --seed against a PostgreSQL URL.

    The database name is a token. A refusal that echoes the URL, or a
    connection attempt, would show that token. Port 1 is closed, so a
    command that connects fails differently and still fails this test.
    """
    completed = _run(["--seed"], POSTGRES_URL, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert "Refusing to seed" in completed.stderr
    assert "PostgreSQL" in completed.stderr
    assert "AAPL" in completed.stderr
    assert "No sample rows were written" in completed.stderr
    assert URL_TOKEN not in combined
    assert "Creating database tables" not in combined
    assert "Sample data seeded successfully" not in combined


def test_cli_refuses_the_postgres_scheme_alias(tmp_path):
    completed = _run(
        ["--seed"],
        "postgres://user:" + URL_TOKEN + "@127.0.0.1:1/db",
        tmp_path,
    )

    assert completed.returncode == 1
    assert "PostgreSQL" in completed.stderr
    assert URL_TOKEN not in completed.stdout + completed.stderr


def test_cli_refuses_a_non_sqlite_url_before_importing_its_driver(tmp_path):
    completed = _run(["--seed"], "mysql://user@127.0.0.1/db", tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert "not a SQLite" in completed.stderr
    assert "MySQLdb" not in combined
    assert "No module named" not in combined


def test_cli_refuses_an_unreadable_database_url(tmp_path):
    completed = _run(["--seed"], "not a url", tmp_path)

    assert completed.returncode == 1
    assert "could not be read" in completed.stderr
    assert "Sample data seeded successfully" not in completed.stdout


def test_cli_seeds_an_empty_sqlite_file(tmp_path):
    database = tmp_path / "throwaway.db"
    url = _sqlite_url(database)

    completed = _run(["--seed"], url, tmp_path)

    assert completed.returncode == 0, completed.stderr
    assert "Sample data seeded successfully" in completed.stdout
    assert _tickers(url) == ["AAPL", "MSFT", "TSLA"]
    # Legacy ratios stay percents. Changing them is a different issue.
    assert _metric_roes(url) == pytest.approx([15.6, 19.1])


def test_cli_refuses_sqlite_that_already_has_a_company(tmp_path):
    database = tmp_path / "kept.db"
    url = _sqlite_url(database)
    _insert_company(url)

    completed = _run(["--seed"], url, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert "already has companies" in completed.stderr
    assert "No sample rows were written" in completed.stderr
    assert "Sample data seeded successfully" not in combined
    assert _tickers(url) == ["EXST"]
    assert _metric_roes(url) == []


def test_override_seeds_empty_sqlite(tmp_path):
    database = tmp_path / "override-empty.db"
    url = _sqlite_url(database)

    completed = _run(["--seed", "--allow-sample-seed"], url, tmp_path)

    assert completed.returncode == 0, completed.stderr
    assert _tickers(url) == ["AAPL", "MSFT", "TSLA"]


def test_override_does_not_add_sample_rows_beside_a_company(tmp_path):
    database = tmp_path / "override-kept.db"
    url = _sqlite_url(database)
    _insert_company(url)

    completed = _run(["--seed", "--allow-sample-seed"], url, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 0, completed.stderr
    assert "already contains data" in combined
    assert "Sample data seeded successfully" not in combined
    assert _tickers(url) == ["EXST"]
    assert _metric_roes(url) == []


def test_sqlite_without_seed_creates_tables_and_no_companies(tmp_path):
    database = tmp_path / "tables-only.db"
    url = _sqlite_url(database)

    completed = _run([], url, tmp_path)

    assert completed.returncode == 0, completed.stderr
    assert "on the real database" in completed.stdout
    assert "Run with --seed to add sample data" not in completed.stdout
    assert _tickers(url) == []


def test_code_default_url_is_refused_when_the_variable_is_unset(tmp_path):
    """No DATABASE_URL and no .env: the code default is PostgreSQL."""
    completed = _run(["--seed"], None, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert "PostgreSQL" in completed.stderr
    assert "Refusing to seed" in completed.stderr
    assert "investment_ai" not in combined
    assert "Creating database tables" not in combined


def test_unreadable_sqlite_path_refuses_without_echoing_the_path(tmp_path):
    missing = tmp_path / URL_TOKEN / "missing.db"
    url = "sqlite:///" + missing.as_posix()

    completed = _run(["--seed"], url, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert "could not be checked" in completed.stderr
    assert URL_TOKEN not in combined
    assert not missing.exists()


def test_an_environment_variable_does_not_allow_postgresql_seed(tmp_path):
    """A value left in the environment must not unlock the real database.

    The only override is the command-line flag, which is visible in
    the shell history of that one command.
    """
    completed = _run(
        ["--seed"],
        POSTGRES_URL,
        tmp_path,
        extra_env={
            "ALLOW_SAMPLE_SEED": "1",
            "IAC_ALLOW_SAMPLE_SEED": "1",
        },
    )

    assert completed.returncode == 1
    assert "Refusing to seed" in completed.stderr
    assert "Sample data seeded successfully" not in completed.stdout


@pytest.mark.parametrize("flag", ["--a", "--allow", "--allow-s"])
def test_abbreviated_override_is_rejected_for_postgresql(flag, tmp_path):
    """argparse must not treat a prefix as --allow-sample-seed.

    ``--seed --a`` used to mean the override, so an empty PostgreSQL
    database was seeded and the process exited 0. A prefix is an
    unknown argument: exit 2, no engine import, no rows.
    """
    completed = _run(["--seed", flag], POSTGRES_URL, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 2
    assert flag in completed.stderr
    assert URL_TOKEN not in combined
    assert "127.0.0.1" not in combined
    assert "Creating database tables" not in combined
    assert "Sample data seeded successfully" not in combined
    assert "Refusing to seed" not in combined


def test_abbreviated_override_does_not_open_the_database(monkeypatch, capsys):
    import setup_database

    monkeypatch.setattr(
        setup_database.settings,
        "DATABASE_URL",
        POSTGRES_URL,
    )

    def opened():
        raise AssertionError("database was opened")

    monkeypatch.setattr(setup_database, "open_database", opened)

    for flag in ("--a", "--allow", "--allow-s"):
        with pytest.raises(SystemExit) as caught:
            setup_database.main(["--seed", flag])
        assert caught.value.code == 2

    captured = capsys.readouterr()
    assert URL_TOKEN not in captured.out + captured.err
    assert "127.0.0.1" not in captured.out + captured.err


def test_setup_failure_prints_no_driver_text(monkeypatch, capsys):
    """A later failure must not echo the URL, host, password, or SQL.

    The override is what reaches this handler on PostgreSQL. The
    message is fixed text on stderr.
    """
    import setup_database

    url = (
        "postgresql://seeduser:seed-secret-password"
        "@db.internal.example:5432/seed_guard_hidden"
    )
    monkeypatch.setattr(setup_database.settings, "DATABASE_URL", url)

    def init_db():
        raise RuntimeError(
            "connection to server at db.internal.example failed: "
            + url
            + " SQL: SELECT secret FROM companies"
        )

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), init_db, lambda _db: None),
    )

    with pytest.raises(SystemExit) as caught:
        setup_database.main(["--seed", "--allow-sample-seed"])

    captured = capsys.readouterr()
    combined = captured.out + captured.err
    assert caught.value.code == 1
    assert "Database setup failed." in captured.err
    assert "seed-secret-password" not in combined
    assert "db.internal.example" not in combined
    assert "seed_guard_hidden" not in combined
    assert "postgresql://" not in combined
    assert "SELECT secret" not in combined
    assert url not in combined


def test_help_documents_the_override(tmp_path):
    completed = _run(["--help"], None, tmp_path)

    assert completed.returncode == 0, completed.stderr
    assert "--allow-sample-seed" in completed.stdout
    assert "--seed" in completed.stdout


def test_postgresql_seed_does_not_open_the_database(monkeypatch, capsys):
    import setup_database

    monkeypatch.setattr(
        setup_database.settings,
        "DATABASE_URL",
        POSTGRES_URL,
    )

    def opened():
        raise AssertionError("database was opened")

    monkeypatch.setattr(setup_database, "open_database", opened)

    with pytest.raises(SystemExit) as caught:
        setup_database.main(["--seed"])

    captured = capsys.readouterr()
    assert caught.value.code == 1
    assert "Refusing to seed" in captured.err
    assert "PostgreSQL" in captured.err
    assert URL_TOKEN not in captured.out + captured.err


def test_override_reaches_the_seeder_for_postgresql(monkeypatch, capsys):
    import setup_database

    monkeypatch.setattr(
        setup_database.settings,
        "DATABASE_URL",
        POSTGRES_URL,
    )
    calls = []

    def init_db():
        calls.append("init")

    def seed_sample_data(_db):
        calls.append("seed")

    class Dummy:
        def close(self):
            calls.append("close")

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: Dummy()), init_db, seed_sample_data),
    )

    setup_database.main(["--seed", "--allow-sample-seed"])

    assert calls == ["init", "seed", "close"]
    assert URL_TOKEN not in capsys.readouterr().out


def test_creating_tables_without_seed_still_runs_for_postgresql(
    monkeypatch,
):
    import setup_database

    calls = []

    def init_db():
        calls.append("init")

    def seed_sample_data(_db):
        calls.append("seed")

    monkeypatch.setattr(
        setup_database.settings,
        "DATABASE_URL",
        POSTGRES_URL,
    )
    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), init_db, seed_sample_data),
    )

    setup_database.main([])

    assert calls == ["init"]


@pytest.mark.parametrize(
    "database_url, expected",
    [
        ("postgresql://user@localhost/investment_ai", "PostgreSQL"),
        ("postgresql+psycopg2://user@localhost/db", "PostgreSQL"),
        ("postgresql+psycopg://user@localhost/db", "PostgreSQL"),
        ("postgres://user@localhost/db", "PostgreSQL"),
        ("PostgreSQL://user@localhost/db", "PostgreSQL"),
        ("mysql://user@localhost/db", "not a SQLite"),
        ("not a url", "could not be read"),
        ("", "could not be read"),
    ],
)
def test_sample_seed_block_reason(database_url, expected):
    from setup_database import sample_seed_block_reason

    reason = sample_seed_block_reason(database_url)
    assert reason is not None
    assert expected in reason
    if database_url:
        assert database_url not in reason
    assert "AAPL" in reason or expected == "could not be read"


@pytest.mark.parametrize(
    "database_url",
    ["sqlite:///tmp/throwaway.db", "sqlite+pysqlite:///tmp/throwaway.db"],
)
def test_sqlite_urls_are_not_blocked_by_the_url_rule(database_url):
    from setup_database import sample_seed_block_reason

    assert sample_seed_block_reason(database_url) is None


def test_missing_companies_table_is_not_a_block(tmp_path):
    from setup_database import database_has_companies

    engine = create_engine(_sqlite_url(tmp_path / "empty.db"))
    try:
        assert database_has_companies(engine) is False
    finally:
        engine.dispose()


def test_a_company_row_blocks_the_check(tmp_path):
    from setup_database import database_has_companies

    url = _sqlite_url(tmp_path / "one.db")
    _insert_company(url)
    engine = create_engine(url)
    try:
        assert database_has_companies(engine) is True
    finally:
        engine.dispose()


def test_a_failed_company_check_hides_the_url(tmp_path):
    from setup_database import SeedRefused, database_has_companies

    missing = tmp_path / URL_TOKEN / "missing.db"
    engine = create_engine("sqlite:///" + missing.as_posix())
    try:
        with pytest.raises(SeedRefused) as caught:
            database_has_companies(engine)
    finally:
        engine.dispose()

    message = str(caught.value)
    assert "could not be checked" in message
    assert URL_TOKEN not in message


def test_v1_docs_do_not_recommend_seeding_the_real_database():
    checked = list(DOC_PATHS) + ["DOCKER_INVESTIGATION.md"]
    for relative in checked:
        text = (ROOT / relative).read_text()
        for block in _bash_blocks(text):
            assert "setup_database.py --seed" not in block, relative
    for relative in DOC_PATHS:
        text = (ROOT / relative).read_text()
        assert REAL_SENTENCE in text, relative
    setup = (ROOT / "DATABASE_SETUP.md").read_text()
    assert "--allow-sample-seed" in setup
    assert "import real instruments" in setup
    source = SCRIPT.read_text()
    assert "Run with --seed to add sample data" not in source
