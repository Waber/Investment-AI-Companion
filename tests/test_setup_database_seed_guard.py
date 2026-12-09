"""setup_database.py --seed must not load sample companies by accident.

The legacy seed writes AAPL, MSFT, and TSLA. A real local database is
PostgreSQL. The command may still fill an empty SQLite file. Anything
else needs --allow-sample-seed, and even then an existing company is
left in place.
"""

import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "setup_database.py"
SECRET = "test-secret-key-for-pytest-0123456789"
# Distinct from any host or database name the refusal text may use.
URL_TOKEN = "seed-guard-token"
POSTGRES_URL = "postgresql://user:" + URL_TOKEN + "@127.0.0.1:1/" + URL_TOKEN
FAILED_LINE = "Database setup failed. No sample rows were written."
STORED_LINE = (
    "Database setup failed after the sample rows were written. "
    "AAPL, MSFT, and TSLA are stored."
)


def _pointer(error_type):
    return (
        "Error type: "
        + error_type
        + ". See Troubleshooting in DATABASE_SETUP.md."
    )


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


def _alembic_head():
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT / "alembic"))
    return ScriptDirectory.from_config(config).get_current_head()


def _build_schema(url):
    """The schema ``python setup_database.py`` builds: Alembic at head."""
    from app.core.migrations import prepare_database

    engine = create_engine(url)
    try:
        prepare_database(engine)
    finally:
        engine.dispose()


def _insert_company(url):
    from app.models.database_models import CompanyDB

    _build_schema(url)
    engine = create_engine(url)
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


def _table_names(path):
    connection = sqlite3.connect(path)
    try:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
    finally:
        connection.close()
    return sorted(name for (name,) in rows)


def _create_sqlite_tables(path, *statements):
    connection = sqlite3.connect(path)
    try:
        for statement in statements:
            connection.execute(statement)
        connection.commit()
    finally:
        connection.close()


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
    assert "Running `alembic upgrade head`" not in combined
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
    assert "Running `alembic upgrade head`" not in combined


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
    assert "Running `alembic upgrade head`" not in combined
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

    def init_db(adopt_existing=False, upgrade_versioned=False, report=None):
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
    assert captured.err.splitlines() == [FAILED_LINE, _pointer("RuntimeError")]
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

    def init_db(adopt_existing=False, upgrade_versioned=False, report=None):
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

    def init_db(adopt_existing=False, upgrade_versioned=False, report=None):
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


def test_seed_after_a_tables_only_run_fills_the_empty_tables(tmp_path):
    """The companies table exists and is empty: --seed still runs.

    This is the order the docs describe for a throwaway file: create
    tables, then seed. A guard that refused any database with a
    companies table would block it.
    """
    url = _sqlite_url(tmp_path / "tables-then-seed.db")

    tables = _run([], url, tmp_path)
    assert tables.returncode == 0, tables.stderr
    assert _tickers(url) == []

    seeded = _run(["--seed"], url, tmp_path)

    assert seeded.returncode == 0, seeded.stderr
    assert "Refusing to seed" not in seeded.stderr
    assert _tickers(url) == ["AAPL", "MSFT", "TSLA"]


def test_an_empty_companies_table_is_not_a_block(tmp_path):
    from app.core.database import Base
    from setup_database import database_has_companies

    engine = create_engine(_sqlite_url(tmp_path / "empty-schema.db"))
    try:
        Base.metadata.create_all(bind=engine)
        assert "companies" in inspect(engine).get_table_names()
        assert database_has_companies(engine) is False
    finally:
        engine.dispose()


@pytest.mark.parametrize(
    "database_url",
    [
        "mysql://user:" + URL_TOKEN + "@127.0.0.1/db",
        "not a url " + URL_TOKEN,
        "postgresql://user:" + URL_TOKEN + "@127.0.0.1:notaport/db",
    ],
)
def test_cli_refusals_do_not_print_the_url(database_url, tmp_path):
    completed = _run(["--seed"], database_url, tmp_path)

    assert completed.returncode == 1
    assert completed.stdout == ""
    assert completed.stderr.startswith("Refusing to seed")
    assert URL_TOKEN not in completed.stderr
    assert "127.0.0.1" not in completed.stderr


def test_postgresql_refusal_writes_nothing_to_stdout(tmp_path):
    completed = _run(["--seed"], POSTGRES_URL, tmp_path)

    assert completed.returncode == 1
    assert completed.stdout == ""


def test_a_refused_company_check_does_not_create_tables(tmp_path):
    """The companies refusal runs before create_all touches the file."""
    path = tmp_path / "legacy.db"
    _create_sqlite_tables(
        path,
        "CREATE TABLE companies (id INTEGER PRIMARY KEY, "
        "name TEXT, ticker TEXT)",
        "INSERT INTO companies (name, ticker) VALUES ('Kept', 'KEPT')",
    )

    completed = _run(["--seed"], _sqlite_url(path), tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert "already has companies" in completed.stderr
    assert "Running `alembic upgrade head`" not in combined
    assert _table_names(path) == ["companies"]


def test_a_failed_seed_leaves_no_sample_rows(tmp_path):
    """The failure line says no sample rows were written: keep it true.

    A trigger aborts the metrics insert after the companies were
    added. The seed is one transaction, so the companies are rolled
    back as well.
    """
    url = _sqlite_url(tmp_path / "aborted-metrics.db")
    _build_schema(url)
    engine = create_engine(url)
    try:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "CREATE TRIGGER abort_metrics BEFORE INSERT ON "
                    "financial_metrics BEGIN SELECT RAISE(ABORT, 'stop'); END"
                )
            )
    finally:
        engine.dispose()

    completed = _run(["--seed"], url, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert completed.stderr.splitlines() == [
        FAILED_LINE,
        _pointer("IntegrityError"),
    ]
    assert "INSERT" not in combined
    assert "Traceback" not in combined
    assert _tickers(url) == []


def test_override_connection_failure_hides_the_url_end_to_end(tmp_path):
    """A real driver error on PostgreSQL: fixed line, no URL parts.

    Port 1 on loopback refuses the connection. psycopg2 puts the host
    and port in its message.
    """
    pytest.importorskip("psycopg2")

    completed = _run(["--seed", "--allow-sample-seed"], POSTGRES_URL, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert completed.stderr.splitlines() == [
        FAILED_LINE,
        _pointer("OperationalError"),
    ]
    assert URL_TOKEN not in combined
    assert "127.0.0.1" not in combined
    assert "port 1" not in combined
    assert "Traceback" not in combined


def test_tables_only_failure_hides_the_sqlite_path(tmp_path):
    missing = tmp_path / URL_TOKEN / "missing.db"

    completed = _run([], "sqlite:///" + missing.as_posix(), tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 1
    assert "Database setup failed." in completed.stderr
    assert URL_TOKEN not in combined
    assert "Traceback" not in combined


@pytest.mark.parametrize(
    "database_url",
    [
        "postgresql+asyncpg://user:" + URL_TOKEN + "@h/db",
        "postgresql+pg8000://user:" + URL_TOKEN + "@h/db",
        "POSTGRES://user:" + URL_TOKEN + "@h/db",
        "  postgresql://user:" + URL_TOKEN + "@h/db  ",
        "postgresql:///" + URL_TOKEN,
        "postgresql://user:" + URL_TOKEN + "@[::1]:5432/db",
        "postgresql://user:p@" + URL_TOKEN + "@h/db",
    ],
)
def test_more_postgresql_spellings_are_refused(database_url):
    from setup_database import sample_seed_block_reason

    reason = sample_seed_block_reason(database_url)

    assert reason is not None
    assert "PostgreSQL" in reason
    assert URL_TOKEN not in reason


@pytest.mark.parametrize(
    "args",
    [
        ["--seed", "--allow-sample-seed=1"],
        ["--seed", "--allow-sample-seed=yes"],
        ["--seed", "--allow_sample_seed"],
        ["--seed", "--allow-sample-see"],
    ],
)
def test_near_misses_of_the_override_are_usage_errors(args, tmp_path):
    completed = _run(args, POSTGRES_URL, tmp_path)

    combined = completed.stdout + completed.stderr
    assert completed.returncode == 2
    assert URL_TOKEN not in combined
    assert "Running `alembic upgrade head`" not in combined
    assert "Refusing to seed" not in combined


@pytest.mark.parametrize(
    "old_table, guidance, stamp_advice",
    [
        (
            "CREATE TABLE companies (id INTEGER PRIMARY KEY, name TEXT)",
            "companies is missing instrument_type and isin",
            "`alembic stamp base`",
        ),
        (
            "CREATE TABLE theses (id INTEGER PRIMARY KEY, "
            "company_id INTEGER)",
            "theses is missing closed_at",
            "`alembic stamp 0007`",
        ),
    ],
    ids=["companies", "theses"],
)
def test_a_schema_error_prints_its_upgrade_guidance(
    old_table, guidance, stamp_advice, tmp_path
):
    """CompanySchemaError and ThesisSchemaError are fixed text.

    They name the Alembic command to run and hold no URL, so the
    owner sees them. stderr is the fixed line plus that text and
    nothing else, with and without --seed. The path in the URL is
    still not printed. Only a database stamped at a revision while its
    table has an older shape reaches these checks: an unversioned one
    stops earlier.
    """
    path = tmp_path / URL_TOKEN
    path.mkdir()
    database = path / "old.db"
    _create_sqlite_tables(
        database,
        old_table,
        "CREATE TABLE alembic_version "
        "(version_num VARCHAR(32) NOT NULL PRIMARY KEY)",
        f"INSERT INTO alembic_version VALUES ('{_alembic_head()}')",
    )

    for args in ([], ["--seed"]):
        completed = _run(args, _sqlite_url(database), tmp_path)

        combined = completed.stdout + completed.stderr
        lines = completed.stderr.splitlines()
        assert completed.returncode == 1
        assert len(lines) == 2
        assert lines[0] == (
            "Database setup failed. No sample rows were written."
        )
        assert lines[1].startswith(guidance)
        assert "alembic upgrade head" in lines[1]
        assert "the revision its tables really have" in lines[1]
        assert stamp_advice in lines[1]
        assert "create_all" not in lines[1]
        assert URL_TOKEN not in combined
        assert "://" not in completed.stderr
        assert "Traceback" not in combined
        for keyword in ("SELECT", "PRAGMA", "INSERT", "CREATE"):
            assert keyword not in completed.stderr


def test_other_errors_stay_hidden_beside_the_schema_errors(
    monkeypatch, capsys
):
    """Only the listed fixed-text types are printed.

    A RuntimeError whose text looks like a schema message is still
    replaced by the fixed line, because its type is not on the list.
    """
    import setup_database

    def init_db(adopt_existing=False, upgrade_versioned=False, report=None):
        raise RuntimeError("companies is missing isin " + URL_TOKEN)

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), init_db, lambda _db: None),
    )

    with pytest.raises(SystemExit) as caught:
        setup_database.main([])

    captured = capsys.readouterr()
    assert caught.value.code == 1
    assert "Database setup failed." in captured.err
    assert "companies is missing" not in captured.err
    assert URL_TOKEN not in captured.out + captured.err


def test_a_listed_error_type_is_printed(monkeypatch, capsys):
    """One place lists the printable types: printable_setup_errors."""
    import setup_database

    class FixedTextError(RuntimeError):
        pass

    def init_db(adopt_existing=False, upgrade_versioned=False, report=None):
        raise FixedTextError("Run the documented migration first.")

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), init_db, lambda _db: None),
    )
    monkeypatch.setattr(
        setup_database, "printable_setup_errors", lambda: (FixedTextError,)
    )

    with pytest.raises(SystemExit) as caught:
        setup_database.main([])

    captured = capsys.readouterr()
    assert caught.value.code == 1
    assert "Database setup failed." in captured.err
    assert "Run the documented migration first." in captured.err


def test_a_failure_inside_open_database_prints_only_fixed_text(
    monkeypatch, capsys
):
    """The printable types are not known yet, so only fixed text shows.

    Even a schema error's message stays hidden when open_database
    raises it. Its class name and the pointer are fixed text.
    """
    import setup_database
    from app.core.init_db import CompanySchemaError

    def open_database():
        raise CompanySchemaError(URL_TOKEN)

    monkeypatch.setattr(setup_database, "open_database", open_database)

    with pytest.raises(SystemExit) as caught:
        setup_database.main([])

    captured = capsys.readouterr()
    assert caught.value.code == 1
    assert captured.err.splitlines() == [
        FAILED_LINE,
        _pointer("CompanySchemaError"),
    ]
    assert URL_TOKEN not in captured.out + captured.err


def test_the_printable_errors_are_the_fixed_text_errors():
    """The schema errors and the migration errors hold no URL."""
    import setup_database
    from app.core.init_db import CompanySchemaError, ThesisSchemaError
    from app.core.migrations import (
        DatabaseAheadOfCodeError,
        DatabaseNotAtHeadError,
        EmptyVersionTableError,
        SchemaMismatchError,
        UnversionedDatabaseError,
        VersionWithoutTablesError,
    )

    assert set(setup_database.printable_setup_errors()) == {
        CompanySchemaError,
        ThesisSchemaError,
        DatabaseAheadOfCodeError,
        DatabaseNotAtHeadError,
        EmptyVersionTableError,
        SchemaMismatchError,
        UnversionedDatabaseError,
        VersionWithoutTablesError,
    }


def test_a_refused_seed_does_not_load_the_printable_errors(monkeypatch):
    """The schema error types live beside the engine import.

    A refused PostgreSQL --seed must not import them either.
    """
    import setup_database

    monkeypatch.setattr(
        setup_database.settings,
        "DATABASE_URL",
        POSTGRES_URL,
    )

    def loaded():
        raise AssertionError("the engine module was imported")

    monkeypatch.setattr(setup_database, "open_database", loaded)
    monkeypatch.setattr(setup_database, "printable_setup_errors", loaded)

    with pytest.raises(SystemExit) as caught:
        setup_database.main(["--seed"])

    assert caught.value.code == 1


class _StdoutThatBreaksOn:
    """A stdout whose reader went away once ``line`` is written.

    ``python setup_database.py --seed | head`` gives this
    BrokenPipeError when head exits before the last success line.
    """

    def __init__(self, line):
        self.line = line

    def write(self, text):
        if self.line in text:
            raise BrokenPipeError(32, "Broken pipe")
        return len(text)

    def flush(self):
        pass


def _seed_with_broken_stdout(line, monkeypatch, url):
    """Run ``main(["--seed"])`` on the real seeder and a SQLite file."""
    import setup_database
    from app.core import init_db as database_initializer
    from app.core.database import Base

    engine = create_engine(url)

    def init_db(adopt_existing=False, upgrade_versioned=False, report=None):
        Base.metadata.create_all(bind=engine)

    monkeypatch.setattr(setup_database.settings, "DATABASE_URL", url)
    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (
            engine,
            sessionmaker(bind=engine),
            init_db,
            database_initializer.seed_sample_data,
        ),
    )
    monkeypatch.setattr(sys, "stdout", _StdoutThatBreaksOn(line))
    try:
        with pytest.raises(SystemExit) as caught:
            setup_database.main(["--seed"])
    finally:
        engine.dispose()
    return caught.value.code


@pytest.mark.parametrize(
    "line", ["Sample data seeded successfully", "Database setup complete"]
)
def test_a_stdout_failure_after_the_commit_says_the_rows_are_stored(
    line, monkeypatch, capsys, tmp_path
):
    """The failure line must not claim that no sample rows were written.

    The seed commits before the success lines are printed. A broken
    stdout after that point leaves AAPL, MSFT, and TSLA stored.
    """
    url = _sqlite_url(tmp_path / "seeded.db")

    code = _seed_with_broken_stdout(line, monkeypatch, url)

    assert code == 1
    assert capsys.readouterr().err.splitlines() == [
        STORED_LINE,
        _pointer("BrokenPipeError"),
    ]
    assert _tickers(url) == ["AAPL", "MSFT", "TSLA"]


def test_a_stdout_failure_before_the_seed_writes_no_rows(
    monkeypatch, capsys, tmp_path
):
    url = _sqlite_url(tmp_path / "unseeded.db")

    code = _seed_with_broken_stdout("Seeding database", monkeypatch, url)

    assert code == 1
    assert capsys.readouterr().err.splitlines() == [
        FAILED_LINE,
        _pointer("BrokenPipeError"),
    ]
    assert _tickers(url) == []


def test_a_driver_error_prints_its_type_and_no_url(monkeypatch, capsys):
    """A wrong password or a refused connection gets a pointer.

    Only the class name is printed. The driver message, which holds
    the URL, stays hidden.
    """
    from sqlalchemy.exc import OperationalError

    import setup_database

    def init_db(adopt_existing=False, upgrade_versioned=False, report=None):
        raise OperationalError(
            "SELECT 1", {}, Exception("password failed for " + POSTGRES_URL)
        )

    monkeypatch.setattr(
        setup_database,
        "open_database",
        lambda: (object(), (lambda: None), init_db, lambda _db: None),
    )

    with pytest.raises(SystemExit) as caught:
        setup_database.main([])

    captured = capsys.readouterr()
    assert caught.value.code == 1
    assert captured.err.splitlines() == [
        FAILED_LINE,
        _pointer("OperationalError"),
    ]
    assert URL_TOKEN not in captured.out + captured.err
    assert "SELECT" not in captured.err


def test_the_pointer_names_a_section_that_exists():
    setup = (ROOT / "DATABASE_SETUP.md").read_text()
    assert "\n## Troubleshooting\n" in setup


def test_override_without_seed_is_a_usage_error(tmp_path):
    database = tmp_path / "plain.db"

    completed = _run(["--allow-sample-seed"], _sqlite_url(database), tmp_path)

    assert completed.returncode == 2
    assert "--allow-sample-seed needs --seed" in completed.stderr
    assert "Running `alembic upgrade head`" not in completed.stdout
    assert not database.exists()


def test_override_without_seed_does_not_open_the_database(monkeypatch, capsys):
    import setup_database

    monkeypatch.setattr(setup_database.settings, "DATABASE_URL", POSTGRES_URL)

    def opened():
        raise AssertionError("database was opened")

    monkeypatch.setattr(setup_database, "open_database", opened)

    with pytest.raises(SystemExit) as caught:
        setup_database.main(["--allow-sample-seed"])

    captured = capsys.readouterr()
    assert caught.value.code == 2
    assert URL_TOKEN not in captured.out + captured.err


def test_the_v1_path_does_not_stamp_by_hand():
    """``python setup_database.py`` runs ``alembic upgrade head``.

    The database it builds records its revision. A hand stamp after it
    is not needed, and the same habit on a database an older version
    built would skip the revisions added since.
    """
    for relative in ("DATABASE_SETUP.md", "DOCKER_INVESTIGATION.md"):
        text = (ROOT / relative).read_text()
        for block in _bash_blocks(text):
            lines = [line.strip() for line in block.splitlines()]
            if "python setup_database.py" not in lines:
                continue
            assert not any(
                line.startswith("alembic stamp") for line in lines
            ), relative
    for relative in ("README.md", "DATABASE_SETUP.md"):
        text = " ".join((ROOT / relative).read_text().split())
        assert (
            "run `python setup_database.py` with no `--seed`, "
            "then import real instruments" in text
        ), relative
