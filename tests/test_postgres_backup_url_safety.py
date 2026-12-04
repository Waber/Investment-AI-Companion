"""The URL is read one way, and no message shows the password.

SQLAlchemy ``make_url`` accepts a password with an unencoded ``?``,
``/``, space, ``:``, ``#``, or ``%``, so the app runs with such a
URL. These tests check that the backup command reads the same URL
the same way everywhere, and that no part of the password reaches
the terminal. Nothing connects to PostgreSQL or runs pg_dump.
"""

import pytest

import scripts.postgres_backup as postgres_backup
from scripts.postgres_backup import (
    DatabaseUrlError,
    database_relations,
    main,
    parse_postgres_url,
    same_database,
)

LIVE = "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai"
MARKER = "leak9"


def _dump(tmp_path):
    path = tmp_path / "backup.dump"
    path.write_bytes(b"PGDMP\x01rest")
    return path


def _recording_runner(calls):
    def runner(command, env):
        calls.append((list(command), dict(env)))
        return 0, "", ""

    return runner


def _echo_password_runner(command, env):
    password = env.get("PGPASSWORD", "")
    return 1, "", f"pg_dump: bad password {password} for {command}"


PASSWORDS = [
    "Quest?Leak9",
    "Slash/Leak9",
    "Space Leak9",
    "Leak9:Colon",
    "At@Leak9",
    "Hash#Leak9",
    "Pct%Leak9",
    "Mixed?/ :#%Leak9",
]


@pytest.mark.parametrize("password", PASSWORDS)
def test_backup_never_prints_an_unencoded_password(tmp_path, capsys, password):
    url = f"postgresql://owner:{password}@127.0.0.1:5432/investment_ai"

    main(
        ["backup", "--output", str(tmp_path / "out.dump")],
        environ={"DATABASE_URL": url},
        runner=_echo_password_runner,
    )

    printed = capsys.readouterr()
    assert MARKER not in (printed.out + printed.err).lower()


@pytest.mark.parametrize("password", PASSWORDS)
def test_restore_never_prints_an_unencoded_password(
    tmp_path, capsys, password
):
    target = f"postgresql://owner:{password}@127.0.0.1:5432/investment_ai_r"

    main(
        ["restore", str(_dump(tmp_path))],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": target},
        relations=lambda url: [],
        runner=_echo_password_runner,
    )

    printed = capsys.readouterr()
    assert MARKER not in (printed.out + printed.err).lower()


@pytest.mark.parametrize(
    "url",
    [
        "postgresql://owner:Q?Leak9@127.0.0.1:5432/investment_ai?host=x",
        "postgresql://owner:Q?Leak9@127.0.0.1:5432/investment_ai?Leak9=1",
        "postgresql://owner:Q?Leak9@127.0.0.1:notaport/investment_ai",
        "postgresql://owner:Q?Leak9@127.0.0.1:5432/",
        "postgresql://owner:Q?Leak9@127.0.0.1:5432/a=Leak9",
        "postgresql://owner:Q?Leak9",
        "sqlite:///Leak9.db",
    ],
)
def test_a_refused_url_message_holds_no_part_of_the_url(url):
    with pytest.raises(DatabaseUrlError) as caught:
        parse_postgres_url(url)

    assert MARKER not in str(caught.value).lower()


@pytest.mark.parametrize("url", ["", "   ", None])
def test_an_empty_url_is_refused(url):
    with pytest.raises(DatabaseUrlError) as caught:
        parse_postgres_url(url)

    assert "PostgreSQL" in str(caught.value)


def test_a_role_with_an_at_sign_still_hides_the_password(tmp_path, capsys):
    url = "postgresql://me@corp:Leak9pw@127.0.0.1:5432/investment_ai"

    main(
        ["backup", "--output", str(tmp_path / "out.dump")],
        environ={"DATABASE_URL": url},
        runner=_echo_password_runner,
    )

    printed = capsys.readouterr()
    assert "pg_dump failed" in printed.err
    assert MARKER not in (printed.out + printed.err).lower()


def test_an_unencoded_question_mark_stays_in_the_password():
    url = "postgresql://owner:Q?Leak9@127.0.0.1:5432/investment_ai"

    target = parse_postgres_url(url)

    assert target.password == "Q?Leak9"
    assert target.host == "127.0.0.1"
    assert target.database == "investment_ai"
    assert target.extra_env == {}


def test_an_unencoded_at_sign_in_the_password_is_refused(tmp_path, capsys):
    url = "postgresql://owner:At@Leak9@127.0.0.1:5432/investment_ai"

    code = main(
        ["backup", "--output", str(tmp_path / "out.dump")],
        environ={"DATABASE_URL": url},
        runner=_echo_password_runner,
    )

    error = capsys.readouterr().err
    assert code == 2
    assert "%40" in error
    assert MARKER not in error.lower()


# pg_dump and pg_restore read a --dbname value that contains "=" as a
# libpq connection string, and its values override --host and --port.
# The first URL would open investment_ai, the live database.
@pytest.mark.parametrize(
    "target",
    [
        "postgresql://owner:s3cret@127.0.0.1:5432/dbname=investment_ai",
        "postgresql://owner:s3cret@127.0.0.1:5432/"
        "dbname=investment_ai host=127.0.0.1",
        "postgresql://owner:s3cret@127.0.0.1:5432/"
        "postgresql://127.0.0.1/investment_ai",
        "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai_x#",
        "postgresql://owner:s3cret@127.0.0.1:5432/investment ai",
    ],
)
def test_restore_refuses_a_database_name_libpq_could_reread(
    tmp_path, capsys, target
):
    calls = []

    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": target},
        relations=lambda url: [],
        runner=_recording_runner(calls),
    )

    assert calls == []
    assert code == 2
    assert "database name" in capsys.readouterr().err


# make_url reads "?dbname=scratch_empty" as a query. The emptiness
# check and pg_restore must agree on which database they open, so the
# query is checked from the same parse and refused.
def test_a_hash_in_the_path_does_not_hide_a_dbname_query(tmp_path):
    target = (
        "postgresql://owner:s3cret@127.0.0.1:5432/"
        "investment_ai_x#?dbname=scratch_empty"
    )
    calls = []

    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": target},
        relations=lambda url: [],
        runner=_recording_runner(calls),
    )

    assert code == 2
    assert calls == []


def test_query_keys_are_matched_without_case_and_a_repeat_is_refused():
    with pytest.raises(DatabaseUrlError):
        parse_postgres_url(
            "postgresql://o:p@localhost/investment_ai"
            "?sslmode=require&SSLMODE=disable"
        )
    with pytest.raises(DatabaseUrlError):
        parse_postgres_url("postgresql://o:p@localhost/investment_ai?DBNAME=x")

    target = parse_postgres_url(
        "postgresql://o:p@localhost/investment_ai?SSLMode=require"
    )
    assert target.extra_env == {"PGSSLMODE": "require"}


@pytest.mark.parametrize("live_host", ["127.1", "[::]"])
def test_other_spellings_of_this_machine_are_local(live_host):
    assert same_database(
        f"postgresql://owner@{live_host}:5432/investment_ai",
        "postgresql://owner@192.0.2.10:5432/investment_ai",
    )


def test_a_postgres_scheme_restore_opens_a_postgresql_engine(
    monkeypatch,
):
    seen = []

    def fake_create_engine(url):
        seen.append(url)
        raise RuntimeError("stop before connecting")

    monkeypatch.setattr(postgres_backup, "create_engine", fake_create_engine)

    with pytest.raises(RuntimeError):
        database_relations("postgres://o:p@127.0.0.1:5432/investment_ai_x")

    assert seen[0].get_backend_name() == "postgresql"
    assert seen[0].database == "investment_ai_x"


def test_restore_accepts_a_postgres_scheme_target(tmp_path):
    calls = []

    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={
            "DATABASE_URL": LIVE,
            "RESTORE_DATABASE_URL": (
                "postgres://owner:s3cret@127.0.0.1:5432/investment_ai_r"
            ),
        },
        relations=lambda url: [],
        runner=_recording_runner(calls),
    )

    assert code == 0
    assert "--dbname=investment_ai_r" in calls[0][0]


def test_restore_checks_the_header_without_reading_the_whole_dump(
    tmp_path, monkeypatch
):
    dump = _dump(tmp_path)
    original_read_bytes = type(dump).read_bytes

    def no_whole_file_read(self):
        if self == dump:
            raise AssertionError("the whole dump was read")
        return original_read_bytes(self)

    monkeypatch.setattr(type(dump), "read_bytes", no_whole_file_read)

    code = main(
        ["restore", str(dump)],
        environ={
            "DATABASE_URL": LIVE,
            "RESTORE_DATABASE_URL": (
                "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai_r"
            ),
        },
        relations=lambda url: [],
        runner=_recording_runner([]),
    )

    assert code == 0
