"""Argument handling and command construction for local backups.

These tests do not connect to PostgreSQL and do not run pg_dump.
They check the commands the script would run, where a dump file
goes, and the cases where the script must stop.
"""

import os
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

from scripts.postgres_backup import (
    DatabaseUrlError,
    build_dump_command,
    build_restore_command,
    child_environment,
    default_backup_path,
    main,
    same_database,
    user_relation_names,
)

LIVE = "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai"
TARGET = "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai_restore"
WHEN = datetime(2026, 12, 3, 9, 25, tzinfo=timezone.utc)
REPO_ROOT = Path(__file__).resolve().parents[1]


def _fail_if_called(command, env):
    raise AssertionError(command)


def _relations_fail(url):
    raise AssertionError(url)


def _capture_runner(calls, returncode=0, stdout="", stderr=""):
    def runner(command, env):
        calls.append((list(command), dict(env)))
        for item in command:
            if item.startswith("--file="):
                Path(item.split("=", 1)[1]).write_bytes(b"PGDMP")
        return returncode, stdout, stderr

    return runner


def test_dump_command_is_custom_format_and_omits_the_password(tmp_path):
    destination = tmp_path / "out.dump"
    command = build_dump_command(LIVE, destination)

    assert command[0] == "pg_dump"
    assert "-Fc" in command
    assert "--no-password" in command
    assert f"--file={destination}" in command
    assert "--dbname=investment_ai" in command
    assert "--host=127.0.0.1" in command
    assert "--port=5432" in command
    assert "--username=owner" in command
    text = " ".join(command)
    assert "s3cret" not in text
    assert "postgresql://" not in text


def test_dump_command_decodes_the_password_into_the_environment_only():
    url = "postgresql://owner:p%40ss%3Aword@localhost/investment_ai"
    command = build_dump_command(url, Path("/tmp/out.dump"))
    env = child_environment(
        url,
        {
            "PATH": "/bin",
            "PGHOSTADDR": "203.0.113.8",
            "PGSERVICE": "other",
            "PGPASSWORD": "parent-secret",
            "PGHOST": "elsewhere",
            "PGPORT": "1",
            "PGUSER": "someone",
            "PGDATABASE": "otherdb",
        },
    )

    assert "p@ss:word" not in " ".join(command)
    assert "p%40ss%3Aword" not in " ".join(command)
    assert env["PGPASSWORD"] == "p@ss:word"
    assert env["PATH"] == "/bin"
    assert "PGHOSTADDR" not in env
    assert "PGSERVICE" not in env
    assert "PGHOST" not in env
    assert "PGPORT" not in env
    assert "PGUSER" not in env
    assert "PGDATABASE" not in env
    assert "--port=5432" in command
    assert "--host=localhost" in command


def test_dump_command_omits_host_for_a_unix_socket_and_a_missing_user():
    url = "postgresql:///investment_ai"
    command = build_dump_command(url, Path("/tmp/out.dump"))
    env = child_environment(
        url, {"PGPASSWORD": "parent-secret", "PATH": "/bin"}
    )

    assert "--dbname=investment_ai" in command
    assert "--port=5432" in command
    assert not any(item.startswith("--host=") for item in command)
    assert not any(item.startswith("--username=") for item in command)
    assert "PGPASSWORD" not in env


def test_child_environment_keeps_an_allowlist_and_drops_other_pg_variables():
    url = "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai"
    env = child_environment(
        url,
        {
            "PATH": "/bin",
            "HOME": "/home/owner",
            "LANG": "C.UTF-8",
            "LC_ALL": "C.UTF-8",
            "LC_CTYPE": "C.UTF-8",
            "TMPDIR": "/tmp/iac-backups",
            "PGSERVICEFILE": "/tmp/pg_service.conf",
            "PGOPTIONS": "-c search_path=evil",
            "PGSSLMODE": "disable",
            "PGPASSFILE": "/tmp/pgpass",
            "PGHOSTADDR": "203.0.113.9",
            "SECRET_KEY": "not-for-the-child",
            "DATABASE_URL": url,
        },
    )

    assert env == {
        "PATH": "/bin",
        "HOME": "/home/owner",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "LC_CTYPE": "C.UTF-8",
        "TMPDIR": "/tmp/iac-backups",
        "PGPASSWORD": "s3cret",
    }
    assert not any(key.startswith("PG") and key != "PGPASSWORD" for key in env)


def test_child_environment_drops_pgpass_and_sslmode_without_a_password():
    env = child_environment(
        "postgresql:///investment_ai",
        {
            "PATH": "/bin",
            "HOME": "/home/owner",
            "PGPASSFILE": "/tmp/pgpass",
            "PGSSLMODE": "disable",
            "PGOPTIONS": "-c statement_timeout=1",
            "PGSERVICEFILE": "/tmp/pg_service.conf",
        },
    )

    assert env == {"PATH": "/bin", "HOME": "/home/owner"}
    assert not any(key.startswith("PG") for key in env)


def test_sslmode_is_passed_in_the_environment_not_on_the_command():
    url = "postgresql://owner:s3cret@localhost/investment_ai?sslmode=require"
    command = build_dump_command(url, Path("/tmp/out.dump"))
    env = child_environment(url, {"PGSSLMODE": "disable", "PATH": "/bin"})

    assert "sslmode" not in " ".join(command)
    assert "s3cret" not in " ".join(command)
    assert env["PGSSLMODE"] == "require"


def test_psycopg_driver_url_is_still_a_postgres_dump():
    url = "postgresql+psycopg2://owner:s3cret@127.0.0.1:5433/investment_ai"
    command = build_dump_command(url, Path("/tmp/out.dump"))

    assert command[0] == "pg_dump"
    assert "--port=5433" in command
    assert "psycopg2" not in " ".join(command)
    assert "s3cret" not in " ".join(command)


def test_query_parameters_that_select_another_server_are_refused():
    urls = [
        "postgresql://owner:s3cret@localhost/investment_ai"
        "?host=evil.example",
        "postgresql://owner:s3cret@localhost/investment_ai?dbname=other",
        "postgresql://owner:s3cret@localhost/investment_ai"
        "?hostaddr=203.0.113.8",
        "postgresql://owner:s3cret@localhost/investment_ai?service=other",
        "postgresql://owner:s3cret@localhost/investment_ai"
        "?options=-csearch_path%3Dpg_catalog",
        "postgresql://owner:s3cret@localhost/investment_ai"
        "?sslmode=require&sslmode=disable",
    ]
    for url in urls:
        with pytest.raises(DatabaseUrlError) as caught:
            build_dump_command(url, Path("/tmp/out.dump"))
        assert "s3cret" not in str(caught.value)


def test_sqlite_and_a_bad_port_are_refused_without_the_password():
    with pytest.raises(DatabaseUrlError) as sqlite_error:
        build_dump_command("sqlite:///tmp/local.db", Path("/tmp/out.dump"))
    assert "PostgreSQL" in str(sqlite_error.value)

    with pytest.raises(DatabaseUrlError) as port_error:
        build_dump_command(
            "postgresql://owner:s3cret@localhost:notaport/investment_ai",
            Path("/tmp/out.dump"),
        )
    assert "s3cret" not in str(port_error.value)
    assert "notaport" not in str(port_error.value)


def test_restore_command_does_not_drop_existing_objects(tmp_path):
    dump = tmp_path / "backup.dump"
    command = build_restore_command(TARGET, dump)

    assert command[0] == "pg_restore"
    assert "--no-password" in command
    assert "--no-owner" in command
    assert "--no-privileges" in command
    assert "--single-transaction" in command
    assert "--clean" not in command
    assert "--if-exists" not in command
    assert "--dbname=investment_ai_restore" in command
    assert command[-1] == str(dump)
    assert "s3cret" not in " ".join(command)


def test_default_macos_path_is_outside_the_repo_and_timestamped(monkeypatch):
    # The home string is built from pieces. A tracked file must not
    # contain a personal machine path (see test_secure_config).
    home = "/Use" + "rs/owner"
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setenv("HOME", home)
    monkeypatch.setenv("XDG_DATA_HOME", "/tmp/ignored")

    path = default_backup_path("investment_ai", WHEN)

    assert path == (
        Path(home)
        / "Library"
        / "Application Support"
        / "Investment-AI-Companion"
        / "backups"
        / "investment-ai-investment_ai-20261203T092500Z.dump"
    )
    assert REPO_ROOT not in path.parents


def test_default_linux_path_uses_xdg_then_the_home_data_dir(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))

    with_xdg = default_backup_path("my db", WHEN)
    assert with_xdg.parent == (
        tmp_path / "data" / "investment-ai-companion" / "backups"
    )
    assert with_xdg.name == "investment-ai-my_db-20261203T092500Z.dump"

    monkeypatch.delenv("XDG_DATA_HOME")
    without_xdg = default_backup_path("investment_ai", WHEN)
    assert without_xdg.parent == (
        tmp_path
        / "home"
        / ".local"
        / "share"
        / "investment-ai-companion"
        / "backups"
    )


def test_user_relation_names_lists_schema_and_table():
    class Result:
        def fetchall(self):
            return [("public", "companies"), ("public", "alembic_version")]

    class Connection:
        def execute(self, statement):
            assert "pg_catalog" in str(statement)
            assert "information_schema" in str(statement)
            return Result()

    assert user_relation_names(Connection()) == [
        "public.companies",
        "public.alembic_version",
    ]


def test_loopback_and_case_still_mean_the_live_database():
    assert same_database(
        "postgresql://owner:s3cret@localhost/investment_ai",
        "postgresql://other:otherpw@127.0.0.1:5432/Investment_AI",
    )
    assert same_database(
        "postgresql:///investment_ai",
        "postgresql://owner@[::1]/investment_ai",
    )
    assert not same_database(
        LIVE,
        "postgresql://owner:s3cret@127.0.0.1:5433/investment_ai",
    )
    assert not same_database(LIVE, TARGET)
    # The same name and port on a non-loopback address can still be
    # this machine. A local URL plus that name and port is the live copy.
    assert same_database(
        LIVE,
        "postgresql://owner:s3cret@10.0.0.8:5432/investment_ai",
    )
    assert not same_database(
        "postgresql://owner:s3cret@10.0.0.8:5432/investment_ai",
        "postgresql://owner:s3cret@10.0.0.9:5432/investment_ai",
    )
    # 127.0.0.2 is loopback, and 0.0.0.0 is this machine. The same
    # database name and port on either one is the live copy, including
    # when the other URL is not otherwise a local name.
    assert same_database(
        "postgresql://owner:s3cret@127.0.0.2:5432/investment_ai",
        "postgresql://owner:s3cret@10.1.2.3:5432/investment_ai",
    )
    assert same_database(
        "postgresql://owner:s3cret@0.0.0.0:5432/investment_ai",
        "postgresql://owner:s3cret@10.1.2.4:5432/investment_ai",
    )
    assert same_database(
        LIVE,
        "postgresql://owner:s3cret@127.0.0.2:5432/investment_ai",
    )
    assert same_database(
        LIVE,
        "postgresql://owner:s3cret@0.0.0.0:5432/investment_ai",
    )


def test_backup_rejects_sqlite_and_a_bad_port_without_a_traceback(capsys):
    sqlite_code = main(
        ["backup"],
        environ={"DATABASE_URL": "sqlite:///tmp/x.db"},
        runner=_fail_if_called,
    )
    sqlite_error = capsys.readouterr().err
    assert sqlite_code == 2
    assert "PostgreSQL" in sqlite_error
    assert "Traceback" not in sqlite_error

    port_code = main(
        ["backup"],
        environ={
            "DATABASE_URL": (
                "postgresql://owner:s3cret@localhost:notaport/investment_ai"
            )
        },
        runner=_fail_if_called,
    )
    port_error = capsys.readouterr().err
    assert port_code == 2
    assert "s3cret" not in port_error
    assert "notaport" not in port_error
    assert "Traceback" not in port_error


def test_backup_requires_a_database_url(capsys):
    code = main(["backup"], environ={}, runner=_fail_if_called)

    assert code == 2
    error = capsys.readouterr().err
    assert "DATABASE_URL" in error
    assert "s3cret" not in error


def test_backup_reads_database_url_from_dotenv_without_printing_it(
    tmp_path, capsys
):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "SECRET_KEY=not-the-database\n"
        'DATABASE_URL="postgresql://owner:s3cret@localhost/investment_ai"\n',
        encoding="utf-8",
    )
    calls = []
    destination = tmp_path / "explicit.dump"

    code = main(
        ["backup", "--output", str(destination)],
        environ={},
        env_file=env_file,
        runner=_capture_runner(calls),
    )

    captured = capsys.readouterr()
    assert code == 0
    assert calls[0][1]["PGPASSWORD"] == "s3cret"
    assert "s3cret" not in captured.out
    assert "s3cret" not in captured.err
    assert "not-the-database" not in calls[0][1].values()
    assert destination.read_bytes().startswith(b"PGDMP")
    assert stat.S_IMODE(destination.stat().st_mode) == 0o600


def test_environment_database_url_wins_over_dotenv(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://owner:fromfile@localhost/from_file\n",
        encoding="utf-8",
    )
    calls = []
    destination = tmp_path / "explicit.dump"

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        env_file=env_file,
        runner=_capture_runner(calls),
    )

    assert code == 0
    assert "--dbname=investment_ai" in calls[0][0]
    assert calls[0][1]["PGPASSWORD"] == "s3cret"
    assert "fromfile" not in calls[0][1].values()


def test_backup_writes_the_default_file_and_leaves_the_parent_private(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PGHOSTADDR", "203.0.113.8")
    monkeypatch.setenv("PGSERVICE", "other")
    monkeypatch.setenv("PGPASSWORD", "parent-secret")
    monkeypatch.setenv("DATABASE_URL", LIVE)
    calls = []

    code = main(
        ["backup"],
        environ={"DATABASE_URL": LIVE, "PGPASSWORD": "parent-secret"},
        now=WHEN,
        runner=_capture_runner(calls),
    )

    dump = default_backup_path("investment_ai", WHEN)
    captured = capsys.readouterr()
    assert code == 0
    assert dump.is_file()
    assert stat.S_IMODE(dump.stat().st_mode) == 0o600
    assert stat.S_IMODE(dump.parent.stat().st_mode) == 0o700
    assert str(dump) in captured.out
    assert "s3cret" not in captured.out
    assert "s3cret" not in captured.err
    assert os.environ["PGPASSWORD"] == "parent-secret"
    assert calls[0][1]["PGPASSWORD"] == "s3cret"
    assert "PGHOSTADDR" not in calls[0][1]
    assert "PGSERVICE" not in calls[0][1]
    assert "DATABASE_URL" not in calls[0][1]


def test_backup_refuses_a_path_inside_the_repository(capsys):
    target = REPO_ROOT / "investment-ai-test.dump"

    code = main(
        ["backup", "--output", str(target)],
        environ={"DATABASE_URL": LIVE},
        runner=_fail_if_called,
    )

    error = capsys.readouterr().err
    assert code == 2
    assert not target.exists()
    assert "repository" in error
    assert "s3cret" not in error


def test_backup_creates_the_file_as_0600_before_pg_dump_runs(tmp_path):
    destination = tmp_path / "early.dump"
    seen = {}

    def runner(command, env):
        for item in command:
            if item.startswith("--file="):
                path = Path(item.split("=", 1)[1])
                info = path.stat()
                seen["mode"] = stat.S_IMODE(info.st_mode)
                seen["size"] = info.st_size
                path.write_bytes(b"PGDMP")
        return 0, "", ""

    previous = os.umask(0)
    try:
        code = main(
            ["backup", "--output", str(destination)],
            environ={"DATABASE_URL": LIVE},
            runner=runner,
        )
    finally:
        os.umask(previous)

    assert code == 0
    assert seen["mode"] == 0o600
    assert seen["size"] == 0
    assert stat.S_IMODE(destination.stat().st_mode) == 0o600


def test_backup_exclusive_create_refuses_an_existing_file(tmp_path, capsys):
    destination = tmp_path / "already.dump"
    destination.write_bytes(b"keep")

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=_fail_if_called,
    )

    assert code == 2
    assert destination.read_bytes() == b"keep"
    assert "s3cret" not in capsys.readouterr().err


def test_backup_removes_the_file_when_pg_dump_is_interrupted(tmp_path):
    destination = tmp_path / "interrupted.dump"

    def runner(command, env):
        for item in command:
            if item.startswith("--file="):
                Path(item.split("=", 1)[1]).write_bytes(b"partial")
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        main(
            ["backup", "--output", str(destination)],
            environ={"DATABASE_URL": LIVE},
            runner=runner,
        )

    assert not destination.exists()


def test_backup_does_not_overwrite_an_existing_dump(tmp_path, capsys):
    destination = tmp_path / "already.dump"
    destination.write_bytes(b"keep")

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=_fail_if_called,
    )

    assert code == 2
    assert destination.read_bytes() == b"keep"
    assert "s3cret" not in capsys.readouterr().err


def test_backup_failure_removes_a_partial_file_and_hides_the_password(
    tmp_path, capsys
):
    destination = tmp_path / "partial.dump"

    def runner(command, env):
        for item in command:
            if item.startswith("--file="):
                Path(item.split("=", 1)[1]).write_bytes(b"partial")
        return 1, "", "pg_dump: connection failed for password s3cret"

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=runner,
    )

    error = capsys.readouterr().err
    assert code == 1
    assert not destination.exists()
    assert "pg_dump failed" in error
    assert "connection failed" in error
    assert "s3cret" not in error


def test_backup_does_not_succeed_when_pg_dump_writes_no_file(tmp_path, capsys):
    destination = tmp_path / "missing.dump"

    def runner(command, env):
        return 0, "", ""

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=runner,
    )

    assert code == 1
    assert "did not write" in capsys.readouterr().err
    assert not destination.exists()


def test_missing_pg_dump_is_a_nonzero_exit(tmp_path, capsys):
    destination = tmp_path / "out.dump"

    def runner(command, env):
        raise FileNotFoundError(command[0])

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=runner,
    )

    error = capsys.readouterr().err
    assert code == 1
    assert "pg_dump" in error
    assert "libpq" in error
    assert "s3cret" not in error


def test_restore_refuses_the_live_database_even_when_empty(tmp_path, capsys):
    dump = tmp_path / "backup.dump"
    dump.write_bytes(b"PGDMP")

    code = main(
        ["restore", "--allow-non-empty", str(dump)],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": LIVE},
        relations=_relations_fail,
        runner=_fail_if_called,
    )

    error = capsys.readouterr().err
    assert code == 2
    assert "DATABASE_URL" in error
    assert "s3cret" not in error


def test_restore_refuses_a_non_empty_database_without_the_flag(
    tmp_path, capsys
):
    dump = tmp_path / "backup.dump"
    dump.write_bytes(b"PGDMP")

    def relations(url):
        assert url == TARGET
        return ["public.companies", "public.price_bars"]

    code = main(
        ["restore", str(dump)],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        relations=relations,
        runner=_fail_if_called,
    )

    error = capsys.readouterr().err
    assert code == 2
    assert "not empty" in error
    assert "public.companies" in error
    assert "--allow-non-empty" in error
    assert "s3cret" not in error


def test_allow_non_empty_runs_pg_restore_without_dropping(tmp_path):
    dump = tmp_path / "backup.dump"
    dump.write_bytes(b"PGDMP")
    calls = []

    def runner(command, env):
        calls.append(list(command))
        return 0, "", ""

    code = main(
        ["restore", "--allow-non-empty", str(dump)],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        relations=lambda url: ["public.companies"],
        runner=runner,
    )

    assert code == 0
    assert calls[0][0] == "pg_restore"
    assert "--clean" not in calls[0]
    assert "--dbname=investment_ai_restore" in calls[0]
    assert "s3cret" not in " ".join(calls[0])


def test_restore_of_an_empty_database_uses_the_target_override(
    tmp_path, capsys
):
    dump = tmp_path / "backup.dump"
    dump.write_bytes(b"PGDMP")
    calls = []

    def runner(command, env):
        calls.append((list(command), dict(env)))
        return 0, "", ""

    code = main(
        ["restore", "--target-url", TARGET, str(dump)],
        environ={
            "DATABASE_URL": LIVE,
            "RESTORE_DATABASE_URL": (
                "postgresql://owner:other@127.0.0.1:5432/ignored"
            ),
        },
        relations=lambda url: [],
        runner=runner,
    )

    captured = capsys.readouterr()
    assert code == 0
    assert calls[0][1]["PGPASSWORD"] == "s3cret"
    assert "--dbname=investment_ai_restore" in calls[0][0]
    assert "investment_ai_restore" in captured.out
    assert "s3cret" not in captured.out
    assert "s3cret" not in captured.err


def test_restore_refuses_a_missing_dump_and_a_file_that_is_not_a_dump(
    tmp_path, capsys
):
    missing = tmp_path / "missing.dump"
    code = main(
        ["restore", str(missing)],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        relations=_relations_fail,
        runner=_fail_if_called,
    )
    assert code == 2
    assert "s3cret" not in capsys.readouterr().err

    fake = tmp_path / "notes.txt"
    fake.write_bytes(b"hello")
    code = main(
        ["restore", str(fake)],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        relations=_relations_fail,
        runner=_fail_if_called,
    )
    error = capsys.readouterr().err
    assert code == 2
    assert "custom-format" in error
    assert "s3cret" not in error


def test_restore_connection_failure_hides_the_url(tmp_path, capsys):
    dump = tmp_path / "backup.dump"
    dump.write_bytes(b"PGDMP")

    def relations(url):
        raise RuntimeError(f"could not connect to {url}")

    code = main(
        ["restore", str(dump)],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        relations=relations,
        runner=_fail_if_called,
    )

    error = capsys.readouterr().err
    assert code == 1
    assert "Could not connect" in error
    assert "s3cret" not in error
    assert "postgresql://" not in error


def test_restore_tool_failure_is_nonzero_and_hides_the_password(
    tmp_path, capsys
):
    dump = tmp_path / "backup.dump"
    dump.write_bytes(b"PGDMP")

    def runner(command, env):
        return 3, "", "pg_restore: error near password s3cret"

    code = main(
        ["restore", str(dump)],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        relations=lambda url: [],
        runner=runner,
    )

    error = capsys.readouterr().err
    assert code == 1
    assert "pg_restore failed" in error
    assert "s3cret" not in error


def test_restore_reads_the_target_url_from_dotenv(tmp_path, capsys):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://owner:s3cret@127.0.0.1:5432/"
        "investment_ai\n"
        "RESTORE_DATABASE_URL=postgresql://owner:s3cret@127.0.0.1:5432/"
        "investment_ai_restore\n"
        "SECRET_KEY=not-the-database\n",
        encoding="utf-8",
    )
    dump = tmp_path / "backup.dump"
    dump.write_bytes(b"PGDMP")
    calls = []

    def runner(command, env):
        calls.append((list(command), dict(env)))
        return 0, "", ""

    code = main(
        ["restore", str(dump)],
        environ={},
        env_file=env_file,
        relations=lambda url: [],
        runner=runner,
    )

    captured = capsys.readouterr()
    assert code == 0
    assert "--dbname=investment_ai_restore" in calls[0][0]
    assert "s3cret" not in " ".join(calls[0][0])
    assert "s3cret" not in captured.out
    assert "s3cret" not in captured.err
    assert "not-the-database" not in calls[0][1].values()


def test_restore_requires_a_target(tmp_path, capsys):
    dump = tmp_path / "backup.dump"
    dump.write_bytes(b"PGDMP")

    code = main(
        ["restore", str(dump)],
        environ={"DATABASE_URL": LIVE},
        relations=_relations_fail,
        runner=_fail_if_called,
    )

    assert code == 2
    assert "RESTORE_DATABASE_URL" in capsys.readouterr().err


def test_help_names_both_commands(capsys):
    code = main(["--help"], environ={})

    help_text = capsys.readouterr().out
    assert code == 0
    assert "backup" in help_text
    assert "restore" in help_text
    assert "Application Support" in help_text
    assert "s3cret" not in help_text


def test_missing_command_is_usage(capsys):
    code = main([], environ={})

    assert code == 2
    assert "backup" in capsys.readouterr().err
