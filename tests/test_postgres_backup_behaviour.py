"""More behaviours of the backup command, through ``main``.

QA wrote these against PR #176. Each one fails when a one-line change
breaks a documented behaviour: the client environment, where the URLs
are read from, the dump file mode, and the refusals. Nothing connects
to PostgreSQL or runs pg_dump.
"""

import os
import stat
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from scripts.postgres_backup import (
    DatabaseUrlError,
    default_backup_path,
    main,
    parse_postgres_url,
    same_database,
)

LIVE = "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai"
TARGET = "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai_restore"
WHEN = datetime(2026, 12, 3, 9, 25, tzinfo=timezone.utc)
REPO_ROOT = Path(__file__).resolve().parents[1]
KEPT = {
    "PATH": "/opt/homebrew/opt/libpq/bin:/usr/bin",
    "HOME": "/home/owner",
    "LANG": "en_US.UTF-8",
    "LC_ALL": "en_US.UTF-8",
    "TMPDIR": "/tmp/owner",
}
DROPPED = {
    "PGSERVICEFILE": "/tmp/pg_service.conf",
    "PGSERVICE": "other",
    "PGOPTIONS": "-c search_path=evil",
    "PGSSLMODE": "disable",
    "PGPASSFILE": "/tmp/pgpass",
    "PGHOST": "elsewhere.example",
    "PGHOSTADDR": "203.0.113.9",
    "PGPORT": "1",
    "PGUSER": "someone",
    "PGDATABASE": "otherdb",
    "PGPASSWORD": "parent-secret",
    "SECRET_KEY": "not-for-the-child",
    "DATABASE_URL": LIVE,
    "RESTORE_DATABASE_URL": TARGET,
}


def _fail_if_called(*args):
    raise AssertionError(args)


def _dump(tmp_path):
    path = tmp_path / "backup.dump"
    path.write_bytes(b"PGDMP\x01rest")
    return path


def _ok_runner(calls):
    def runner(command, env):
        calls.append((list(command), dict(env)))
        for item in command:
            if item.startswith("--file="):
                Path(item.split("=", 1)[1]).write_bytes(b"PGDMP")
        return 0, "", ""

    return runner


@pytest.mark.parametrize("command", ["backup", "restore"])
def test_main_passes_exactly_the_allowlist_to_the_client(
    tmp_path, monkeypatch, command
):
    for key in list(os.environ):
        monkeypatch.delenv(key)
    for key, value in {**KEPT, **DROPPED}.items():
        monkeypatch.setenv(key, value)
    calls = []
    if command == "backup":
        argv = ["backup", "--output", str(tmp_path / "out.dump")]
    else:
        argv = ["restore", str(_dump(tmp_path))]

    code = main(
        argv,
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        relations=lambda url: [],
        runner=_ok_runner(calls),
    )

    assert code == 0
    assert [env for _command, env in calls] == [
        {**KEPT, "PGPASSWORD": "s3cret"}
    ]


def test_a_percent_encoded_password_is_redacted_in_its_decoded_form(
    tmp_path, capsys
):
    url = "postgresql://owner:p%40ss%2Fw%3Ard@127.0.0.1:5432/investment_ai"

    def runner(command, env):
        return 1, "", f"pg_dump: bad password {env['PGPASSWORD']}"

    code = main(
        ["backup", "--output", str(tmp_path / "out.dump")],
        environ={"DATABASE_URL": url},
        runner=runner,
    )

    error = capsys.readouterr().err
    assert code == 1
    assert "p@ss/w:rd" not in error
    assert "p%40ss%2Fw%3Ard" not in error


def test_restore_environment_target_wins_over_dotenv(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "RESTORE_DATABASE_URL=postgresql://owner:s3cret@127.0.0.1:5432/"
        "from_file\n",
        encoding="utf-8",
    )
    calls = []

    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        env_file=env_file,
        relations=lambda url: [],
        runner=_ok_runner(calls),
    )

    assert code == 0
    assert "--dbname=investment_ai_restore" in calls[0][0]


def test_command_line_default_reads_dotenv_in_the_current_directory(
    tmp_path, monkeypatch
):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(f"DATABASE_URL={LIVE}\n", encoding="utf-8")
    calls = []

    code = main(
        ["backup", "--output", str(tmp_path / "out.dump")],
        runner=_ok_runner(calls),
    )

    assert code == 0
    assert calls[0][1]["PGPASSWORD"] == "s3cret"


def test_default_name_uses_utc_for_a_non_utc_clock():
    warsaw = timezone(timedelta(hours=1))

    path = default_backup_path(
        "investment_ai", datetime(2026, 12, 3, 10, 25, tzinfo=warsaw)
    )

    assert path.name == "investment-ai-investment_ai-20261203T092500Z.dump"


@pytest.mark.parametrize(
    "url",
    [
        "postgresql://owner:s3cret@localhost/",
        "postgresql://owner:s3cret@localhost",
    ],
)
def test_a_missing_database_is_refused(url):
    with pytest.raises(DatabaseUrlError) as caught:
        parse_postgres_url(url)

    assert "s3cret" not in str(caught.value)


# make_url drops a query parameter with no value, and so does the app
# engine. The client tools must not get a setting the app ignores.
def test_an_empty_query_value_is_ignored_as_the_app_ignores_it():
    target = parse_postgres_url(
        "postgresql://owner:s3cret@localhost/investment_ai?sslmode="
    )

    assert target.extra_env == {}


def test_non_empty_message_names_five_and_counts_the_rest(tmp_path, capsys):
    names = [f"public.t{index}" for index in range(8)]

    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": TARGET},
        relations=lambda url: names,
        runner=_fail_if_called,
    )

    error = capsys.readouterr().err
    assert code == 2
    assert "public.t4" in error
    assert "public.t5" not in error
    assert "and 3 more" in error


@pytest.mark.parametrize("live_host", ["LOCALHOST", "localhost.", "[::1]"])
def test_an_unusual_local_spelling_on_the_live_side_is_still_local(live_host):
    assert same_database(
        f"postgresql://owner@{live_host}:5432/investment_ai",
        "postgresql://owner@192.0.2.10:5432/investment_ai",
    )


@pytest.mark.parametrize(
    "target",
    [
        "postgresql://owner:s3cret@LOCALHOST:5432/investment_ai",
        "postgresql://owner:s3cret@localhost.:5432/investment_ai",
        "postgresql://owner:s3cret@127.255.255.254:5432/investment_ai",
        "postgresql://owner:s3cret@[::1]:5432/investment_ai",
        "postgresql://owner:s3cret@[::ffff:127.0.0.1]:5432/investment_ai",
        "postgresql://owner:s3cret@0.0.0.0:5432/investment_ai",
        "postgresql:///investment_ai",
        "postgresql://other:otherpw@127.0.0.1:5432/INVESTMENT_AI",
        "postgresql+psycopg2://owner:s3cret@127.0.0.1/investment_ai",
        "postgresql://owner:s3cret@mac.local:5432/investment_ai",
    ],
)
def test_restore_refuses_every_spelling_of_the_live_database(
    tmp_path, capsys, target
):
    code = main(
        ["restore", "--allow-non-empty", str(_dump(tmp_path))],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": target},
        relations=_fail_if_called,
        runner=_fail_if_called,
    )

    error = capsys.readouterr().err
    assert code == 2
    assert "DATABASE_URL" in error
    assert "s3cret" not in error
    assert "otherpw" not in error


def test_restore_refuses_a_sqlite_target_without_a_traceback(tmp_path, capsys):
    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={
            "DATABASE_URL": LIVE,
            "RESTORE_DATABASE_URL": "sqlite:///tmp/x.db",
        },
        relations=_fail_if_called,
        runner=_fail_if_called,
    )

    error = capsys.readouterr().err
    assert code == 2
    assert "PostgreSQL" in error
    assert "Traceback" not in error


def test_missing_pg_dump_removes_the_empty_file(tmp_path):
    destination = tmp_path / "out.dump"

    def runner(command, env):
        assert destination.exists()
        raise FileNotFoundError(command[0])

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=runner,
    )

    assert code == 1
    assert not destination.exists()


def test_a_file_without_the_custom_header_is_removed(tmp_path, capsys):
    destination = tmp_path / "out.dump"

    def runner(command, env):
        destination.write_bytes(b"-- plain SQL\n")
        return 0, "", ""

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=runner,
    )

    assert code == 1
    assert not destination.exists()
    assert "did not write" in capsys.readouterr().err


@pytest.mark.parametrize("umask", [0o000, 0o002, 0o022, 0o077])
def test_dump_mode_is_0600_for_any_umask(tmp_path, umask):
    destination = tmp_path / "out.dump"
    seen = {}

    def runner(command, env):
        seen["mode"] = stat.S_IMODE(destination.stat().st_mode)
        with destination.open("wb") as handle:
            handle.write(b"PGDMP")
        return 0, "", ""

    previous = os.umask(umask)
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
    assert stat.S_IMODE(destination.stat().st_mode) == 0o600


def test_existing_file_keeps_its_bytes_and_mode(tmp_path, capsys):
    destination = tmp_path / "already.dump"
    destination.write_bytes(b"keep")
    os.chmod(destination, 0o644)

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=_fail_if_called,
    )

    assert code == 2
    assert destination.read_bytes() == b"keep"
    assert stat.S_IMODE(destination.stat().st_mode) == 0o644
    assert "existing" in capsys.readouterr().err


def test_a_dangling_symlink_at_the_output_is_refused(tmp_path):
    victim = tmp_path / "elsewhere" / "victim"
    victim.parent.mkdir()
    destination = tmp_path / "link.dump"
    destination.symlink_to(victim)

    code = main(
        ["backup", "--output", str(destination)],
        environ={"DATABASE_URL": LIVE},
        runner=_fail_if_called,
    )

    assert code == 2
    assert not victim.exists()
    assert destination.is_symlink()


def test_an_existing_default_directory_is_made_private(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setenv("HOME", str(tmp_path))
    directory = default_backup_path("investment_ai", WHEN).parent
    directory.mkdir(parents=True)
    os.chmod(directory, 0o755)

    code = main(
        ["backup"],
        environ={"DATABASE_URL": LIVE},
        now=WHEN,
        runner=_ok_runner([]),
    )

    assert code == 0
    assert stat.S_IMODE(directory.stat().st_mode) == 0o700


def test_a_relative_output_inside_the_repository_is_refused(monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    relative = "qa-probe-relative.dump"

    code = main(
        ["backup", "--output", relative],
        environ={"DATABASE_URL": LIVE},
        runner=_fail_if_called,
    )

    assert code == 2
    assert not (REPO_ROOT / relative).exists()


def test_a_symlinked_directory_into_the_repository_is_refused(tmp_path):
    link = tmp_path / "into-repo"
    link.symlink_to(REPO_ROOT / "docs")

    code = main(
        ["backup", "--output", str(link / "qa-probe.dump")],
        environ={"DATABASE_URL": LIVE},
        runner=_fail_if_called,
    )

    assert code == 2
    assert not (REPO_ROOT / "docs" / "qa-probe.dump").exists()


PARENT_PG = {key: value for key, value in DROPPED.items() if key[:2] == "PG"}
PARENT_PG["PGHOSTADDR"] = "127.0.0.2"


def _record_connect(monkeypatch, seen):
    """Replace psycopg2.connect. Record what it was asked to open and
    which PG* variables libpq would have read at that moment."""
    import psycopg2

    def fake_connect(*args, **kwargs):
        seen.append(
            {
                "kwargs": kwargs,
                "env": {k: v for k, v in os.environ.items() if k[:2] == "PG"},
            }
        )
        raise psycopg2.OperationalError("stop before connecting")

    monkeypatch.setattr(psycopg2, "connect", fake_connect)
    for key, value in PARENT_PG.items():
        monkeypatch.setenv(key, value)


@pytest.mark.parametrize(
    ("url", "host"),
    [
        (
            "postgresql://owner:s3cret@127.0.0.1/investment_ai_restore",
            "127.0.0.1",
        ),
        ("postgresql://owner:s3cret@/investment_ai_restore", None),
    ],
)
def test_the_emptiness_check_opens_what_pg_restore_opens(
    tmp_path, monkeypatch, url, host
):
    seen = []
    _record_connect(monkeypatch, seen)

    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": url},
        runner=_fail_if_called,
    )

    assert code == 1
    [connect] = seen
    assert connect["env"] == {}
    assert connect["kwargs"]["port"] == 5432
    assert connect["kwargs"].get("host") == host
    assert connect["kwargs"]["dbname"] == "investment_ai_restore"
    assert connect["kwargs"]["user"] == "owner"
    assert {key: os.environ[key] for key in PARENT_PG} == PARENT_PG


def test_pg_variables_come_back_after_a_check_that_succeeds(monkeypatch):
    from scripts.postgres_backup import _without_libpq_environment

    for key, value in PARENT_PG.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setenv("NOT_PG_SETTING", "kept")

    with _without_libpq_environment():
        assert [key for key in os.environ if key[:2] == "PG"] == []
        assert os.environ["NOT_PG_SETTING"] == "kept"

    assert {key: os.environ[key] for key in PARENT_PG} == PARENT_PG
    assert os.environ["NOT_PG_SETTING"] == "kept"


def test_an_uncreatable_dump_directory_exits_1_before_pg_dump(
    tmp_path, capsys
):
    blocker = tmp_path / "a-file"
    blocker.write_text("")

    code = main(
        ["backup", "--output", str(blocker / "x.dump")],
        environ={"DATABASE_URL": LIVE},
        runner=_fail_if_called,
    )

    assert code == 1
    assert "Could not create the backup directory." in capsys.readouterr().err


def test_an_uncreatable_dump_file_exits_1_before_pg_dump(tmp_path, capsys):
    locked = tmp_path / "locked"
    locked.mkdir()
    locked.chmod(0o500)
    try:
        code = main(
            ["backup", "--output", str(locked / "x.dump")],
            environ={"DATABASE_URL": LIVE},
            runner=_fail_if_called,
        )
    finally:
        locked.chmod(0o700)

    assert code == 1
    assert "Could not create the dump file." in capsys.readouterr().err
    assert list(locked.iterdir()) == []
