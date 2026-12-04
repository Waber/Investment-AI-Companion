"""Text typed as the password never leaves the password field.

SQLAlchemy ``make_url`` reads the part between ``://`` and ``@`` as
the role and password only when the role has no ``/``. Otherwise the
``@`` is read as part of the database name or the query, and the
password goes with it. These tests cover that shape, a fuzzed set of
URL shapes, the spellings redaction must hide, and the port range.
Nothing connects to PostgreSQL or runs pg_dump.
"""

import random
from datetime import datetime, timezone

import pytest

import scripts.postgres_backup as postgres_backup
from scripts.postgres_backup import (
    DatabaseUrlError,
    build_dump_command,
    build_restore_command,
    child_environment,
    default_backup_path,
    main,
    parse_postgres_url,
)

LIVE = "postgresql://owner:s3cret@127.0.0.1:5432/investment_ai"
MARKER = "leak9"

ROLE_SLASH_URLS = [
    "postgresql://me/x:Leak9?ss@127.0.0.1/investment_ai",
    "postgresql:///x:Leak9@127.0.0.1/investment_ai",
    "postgresql://me/x:Leak9@127.0.0.1:5432/investment_ai",
    "postgresql://127.0.0.1/investment_ai?sslmode=Leak9@host",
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


@pytest.mark.parametrize("url", ROLE_SLASH_URLS)
@pytest.mark.parametrize("output", [True, False])
def test_backup_refuses_an_at_sign_outside_the_user_part(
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
    assert "%2F" in printed.err
    assert MARKER not in _everything(calls, printed)
    assert not (tmp_path / "b").exists()


@pytest.mark.parametrize("url", ROLE_SLASH_URLS)
def test_restore_refuses_an_at_sign_outside_the_user_part(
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
    assert MARKER not in _everything(calls, printed)


def test_an_empty_role_before_the_at_sign_is_still_accepted():
    target = parse_postgres_url("postgresql://:pw@127.0.0.1/investment_ai")

    assert target.username == ""
    assert target.password == "pw"
    assert target.host == "127.0.0.1"


_ROLE_CHARS = "abc/?.#=& "
_PASSWORD_CHARS = "QZqz/:?#%=&. "
_RIGHT_SIDES = [
    "127.0.0.1/investment_ai",
    "localhost:5432/investment_ai",
    "h/db?sslmode=disable",
    "/investment_ai",
    "h:5432/a/b",
    "h/db?sslmode=x/y",
    "[::1]/db",
]


def _random_url(rng):
    role = "".join(rng.choice(_ROLE_CHARS) for _ in range(rng.randint(0, 5)))
    password = "".join(
        rng.choice(_PASSWORD_CHARS) for _ in range(rng.randint(1, 8))
    )
    password += rng.choice("QZqz")
    scheme = rng.choice(["postgresql", "postgres", "postgresql+psycopg2"])
    slashes = rng.choice(["://", "://", ":///"])
    return f"{scheme}{slashes}{role}:{password}@{rng.choice(_RIGHT_SIDES)}"


# One URL per refusal parse_postgres_url can raise. None of them holds
# the fuzzed password, so their messages are the fixed texts.
_REFUSAL_EXAMPLES = [
    "",
    "mysql://o:p@h/db",
    "postgresql://o:p@h:x/db",
    "postgresql://me/x:p@h/db",
    "postgresql://o:p@h:0/db",
    "postgresql://o:p@a,b/db",
    "postgresql://o:p@h",
    "postgresql://o:p@h/a b",
    "postgresql://o:p\x01@h/db",
    "postgresql://o:p@h/db?foo=1",
    "postgresql://o:p@h/db?sslmode=a&sslmode=b",
]


def _refusal_message(url):
    with pytest.raises(DatabaseUrlError) as refused:
        parse_postgres_url(url)
    return str(refused.value)


def test_fuzzed_url_shapes_keep_the_password_out_of_every_field():
    """Q and Z appear only in the password, so they must appear nowhere
    else: not in argv, not in an environment value other than
    PGPASSWORD, and not in the default file name. A refusal message
    must be one of the fixed texts."""
    fixed_messages = {_refusal_message(url) for url in _REFUSAL_EXAMPLES}
    rng = random.Random(176)
    moment = datetime(2026, 12, 4, tzinfo=timezone.utc)
    accepted = 0
    for _ in range(3000):
        url = _random_url(rng)
        try:
            target = parse_postgres_url(url)
        except DatabaseUrlError as refused:
            assert str(refused) in fixed_messages, url
            continue
        accepted += 1
        seen = build_dump_command(url, "/d/out.dump")
        seen += build_restore_command(url, "/d/in.dump")
        env = child_environment(url, {})
        env.pop("PGPASSWORD", None)
        seen += list(env.values())
        name = default_backup_path(target.database, moment).name
        seen.append(name.replace("20261204T000000Z", ""))
        assert not set("qz") & set(" ".join(seen).lower()), url
    assert accepted > 100


def _echo_runner(spelling):
    def runner(command, env):
        return 1, "", f"pg_dump: authentication failed for {spelling}"

    return runner


@pytest.mark.parametrize(
    ("typed", "echoed"),
    [
        ("p%40ss?w", "p%40ss?w"),
        ("pa?ss", "pa%3Fss"),
        ("pa?ss", "pa%3fss"),
    ],
)
def test_the_typed_and_encoded_spellings_are_redacted(
    tmp_path, capsys, typed, echoed
):
    url = f"postgresql://owner:{typed}@127.0.0.1:5432/investment_ai"

    code = main(
        ["backup", "--output", str(tmp_path / "out.dump")],
        environ={"DATABASE_URL": url},
        runner=_echo_runner(echoed),
    )

    printed = capsys.readouterr()
    assert code == 1
    assert "authentication failed for ***" in printed.err
    assert echoed.lower() not in (printed.out + printed.err).lower()


@pytest.mark.parametrize("port", ["0", "65536", "99999"])
def test_a_port_outside_1_to_65535_is_refused(port):
    url = f"postgresql://owner:pw@127.0.0.1:{port}/investment_ai"

    with pytest.raises(DatabaseUrlError) as caught:
        parse_postgres_url(url)

    assert "1 to 65535" in str(caught.value)
    assert port not in str(caught.value)


@pytest.mark.parametrize("port", ["1", "65535"])
def test_the_ends_of_the_port_range_are_accepted(port):
    url = f"postgresql://owner:pw@127.0.0.1:{port}/investment_ai"

    assert parse_postgres_url(url).port == int(port)
