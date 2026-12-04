"""No parsed URL field can carry a piece of the password.

SQLAlchemy ``make_url`` ends the password at the first ``@``. When a
password holds an unencoded ``@``, the rest of it lands in the host,
the database name, or the query. These tests check that such a URL
is refused before any part of it reaches a command line, a file
name, or a message. They also cover characters that ``subprocess``
cannot pass on and a libpq host list. Nothing connects to
PostgreSQL or runs pg_dump.
"""

import pytest

import scripts.postgres_backup as postgres_backup
from scripts.postgres_backup import (
    DatabaseUrlError,
    main,
    parse_postgres_url,
    redact,
)

LIVE = "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai"
MARKER = "leak9"

SPLIT_PASSWORDS = [
    "postgresql://owner:abc@/Leak9@127.0.0.1:5432/investment_ai",
    "postgresql://owner:abc@Leak9/ghi@127.0.0.1/x",
    "postgresql://owner:ab@Leak9/investment_ai?sslmode=c@d",
    "postgresql://owner:ab@Leak9:5432/investment_ai?x@y=1",
    "postgresql://me@Leak9:pw@127.0.0.1:5432/investment_ai",
]


def _dump(tmp_path):
    path = tmp_path / "backup.dump"
    path.write_bytes(b"PGDMP\x01rest")
    return path


def _recording_runner(calls):
    def runner(command, env):
        calls.append((list(command), dict(env)))
        return 1, "", f"pg_dump: failed for {command} {env}"

    return runner


def _everything(calls, printed):
    seen = printed.out + printed.err
    for command, env in calls:
        seen += " ".join(command) + " ".join(env.values())
    return seen.lower()


@pytest.mark.parametrize("url", SPLIT_PASSWORDS)
@pytest.mark.parametrize("output", [True, False])
def test_backup_refuses_a_password_split_by_an_at_sign(
    tmp_path, monkeypatch, capsys, url, output
):
    monkeypatch.setattr(
        postgres_backup, "default_backup_directory", lambda: tmp_path / "b"
    )
    calls = []
    argv = ["backup"]
    if output:
        argv += ["--output", str(tmp_path / "out.dump")]

    code = main(
        argv,
        environ={"DATABASE_URL": url},
        runner=_recording_runner(calls),
    )

    printed = capsys.readouterr()
    assert code == 2
    assert calls == []
    assert "%40" in printed.err
    assert MARKER not in _everything(calls, printed)
    assert not (tmp_path / "b").exists()


@pytest.mark.parametrize("url", SPLIT_PASSWORDS)
def test_restore_refuses_a_target_password_split_by_an_at_sign(
    tmp_path, capsys, url
):
    calls = []

    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={"DATABASE_URL": LIVE, "RESTORE_DATABASE_URL": url},
        relations=lambda target: [],
        runner=_recording_runner(calls),
    )

    printed = capsys.readouterr()
    assert code == 2
    assert calls == []
    assert "%40" in printed.err
    assert MARKER not in _everything(calls, printed)


@pytest.mark.parametrize(
    "url",
    [
        "postgresql://localhost/investment@ai",
        "postgresql://owner:s3cret@localhost/investment@ai",
    ],
)
def test_an_at_sign_in_the_database_name_is_refused(url):
    with pytest.raises(DatabaseUrlError) as caught:
        parse_postgres_url(url)

    assert "%40" in str(caught.value)


def test_encoded_at_signs_are_read_as_part_of_their_field():
    target = parse_postgres_url(
        "postgresql://me%40corp:pa%40ss@127.0.0.1:5432/investment_ai"
    )

    assert target.username == "me@corp"
    assert target.password == "pa@ss"
    assert target.host == "127.0.0.1"
    assert target.database == "investment_ai"


@pytest.mark.parametrize(
    "url",
    [
        "postgresql://owner:ab%00cd@127.0.0.1:5432/investment_ai",
        "postgresql://owner:ab%07cd@127.0.0.1:5432/investment_ai",
        "postgresql://owner:ab\x00cd@127.0.0.1:5432/investment_ai",
        "postgresql://ow%00ner:s3cret@127.0.0.1:5432/investment_ai",
        "postgresql://ow%09ner:s3cret@127.0.0.1:5432/investment_ai",
        "postgresql://owner:s3cret@127.0\x00.0.1:5432/investment_ai",
        "postgresql://owner:s3cret@127.0\x1b.0.1:5432/investment_ai",
        "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai"
        "?sslmode=re%00quire",
    ],
)
def test_a_control_character_is_refused_before_any_tool_runs(
    tmp_path, capsys, url
):
    calls = []

    code = main(
        ["backup", "--output", str(tmp_path / "out.dump")],
        environ={"DATABASE_URL": url},
        runner=_recording_runner(calls),
    )

    printed = capsys.readouterr()
    assert code == 2
    assert calls == []
    assert "control character" in printed.err
    assert "\x00" not in printed.err


def test_a_space_in_the_password_is_still_accepted():
    target = parse_postgres_url(
        "postgresql://owner:two words@127.0.0.1:5432/investment_ai"
    )

    assert target.password == "two words"


# libpq reads "a,b" as a list of hosts and tries each in turn. The
# live-database check compares one host, so a list could hide the
# live server behind a first host that does not answer.
def test_restore_refuses_a_host_list(tmp_path, capsys):
    calls = []
    live = "postgresql://owner:s3cret@db.example:5432/investment_ai"
    target = (
        "postgresql://owner:s3cret@bogus.invalid,db.example:5432/"
        "investment_ai"
    )

    code = main(
        ["restore", str(_dump(tmp_path))],
        environ={"DATABASE_URL": live, "RESTORE_DATABASE_URL": target},
        relations=lambda url: [],
        runner=_recording_runner(calls),
    )

    assert code == 2
    assert calls == []
    assert "one host" in capsys.readouterr().err


def test_redaction_ignores_the_case_of_the_password():
    target = parse_postgres_url(
        "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai"
    )

    assert redact("bad password S3CRET here", target) == (
        "bad password *** here"
    )


@pytest.mark.parametrize(
    "database",
    ["postgres:x", "POSTGRES://x", "PostgreSQL:x", "inv\x07ai", "inv\x00ai"],
)
def test_a_database_name_libpq_could_read_otherwise_is_refused(database):
    with pytest.raises(DatabaseUrlError) as caught:
        parse_postgres_url(f"postgresql://o:p@127.0.0.1:5432/{database}")

    assert "database name" in str(caught.value)


def test_restore_reads_only_the_header_of_a_large_dump(tmp_path, monkeypatch):
    dump = tmp_path / "large.dump"
    dump.write_bytes(b"PGDMP" + b"\x00" * 1_000_000)
    read_sizes = []
    original_open = type(dump).open

    class CountingHandle:
        def __init__(self, handle):
            self._handle = handle

        def read(self, *args):
            data = self._handle.read(*args)
            read_sizes.append(len(data))
            return data

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self._handle.close()
            return False

        def __getattr__(self, name):
            return getattr(self._handle, name)

    def counting_open(self, *args, **kwargs):
        handle = original_open(self, *args, **kwargs)
        if self == dump:
            return CountingHandle(handle)
        return handle

    monkeypatch.setattr(type(dump), "open", counting_open)

    code = main(
        ["restore", str(dump)],
        environ={
            "DATABASE_URL": LIVE,
            "RESTORE_DATABASE_URL": (
                "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai_r"
            ),
        },
        relations=lambda url: [],
        runner=lambda command, env: (0, "", ""),
    )

    assert code == 0
    assert read_sizes
    assert sum(read_sizes) <= 16
