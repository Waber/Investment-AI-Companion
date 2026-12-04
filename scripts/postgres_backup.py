"""Back up and restore the local PostgreSQL database.

The owner's copy of the data lives in PostgreSQL on his Mac.
This command writes a custom-format dump (``pg_dump -Fc``) and
can load that dump into a different, empty database.

The password comes from ``DATABASE_URL`` in the environment, or
from the ``DATABASE_URL`` line in ``.env`` when the variable is
unset. ``pg_dump`` and ``pg_restore`` receive it as ``PGPASSWORD``.
It is not put on the command line, so ``ps`` and the shell history
do not show it. The script does not print it. If a tool writes it
in an error, the script replaces it before printing the error.
The client process is given ``PATH``, ``HOME``, ``LANG``, ``LC_*``,
and ``TMPDIR`` from the parent, plus only the ``PG*`` variables
this command sets. Other ``PG*`` variables are not inherited.
The command ignores ``PG*`` variables everywhere: the restore
emptiness check also connects with none of them set, and a URL
without a port means 5432 for the check and for the tool alike.

The default dump directory is outside the repository:

- macOS: ``~/Library/Application Support/Investment-AI-Companion/backups``
- other systems: ``$XDG_DATA_HOME/investment-ai-companion/backups``,
  or ``~/.local/share/investment-ai-companion/backups``

The file name ends with a UTC timestamp. The file is created with
mode 0600 before ``pg_dump`` writes it, and it is removed unless
the dump succeeds. An existing file is left as it is. A path
inside this repository is refused.

``restore`` reads ``RESTORE_DATABASE_URL`` from the environment or
from ``.env``, or ``--target-url``.
It refuses the database named by ``DATABASE_URL``, including when
that URL uses another loopback host, a different role, or the
same name and port on another address while one side is local.
It refuses a database that already has tables unless
``--allow-non-empty`` is set. That flag does not drop objects.
``pg_restore`` runs in one transaction, so a failed restore leaves
the target unchanged.

Exit 0 means the tool finished. Exit 1 means something failed:
the tool was not on ``PATH``, the tool failed, ``pg_dump`` wrote no
dump, or, before any tool ran, the dump directory or file could
not be created or the restore target could not be opened for the
emptiness check. Exit 2 means the command refused the request
before any tool ran: bad usage, a missing or refused URL, the live
database as the target, a non-empty target, a missing, unreadable, or
non-custom-format dump file, a path inside this repository, or an
existing dump file.

    python -m scripts.postgres_backup backup
    python -m scripts.postgres_backup restore DUMPFILE
"""

import argparse
import ipaddress
import os
import re
import socket
import subprocess
import sys
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, unquote

from dotenv import dotenv_values
from sqlalchemy import create_engine, text
from sqlalchemy.engine.url import make_url
from sqlalchemy.exc import ArgumentError

_REPO_ROOT = Path(__file__).resolve().parents[1]
_CUSTOM_DUMP_HEADER = b"PGDMP"
# Query keys this command understands. Each one becomes a libpq
# environment variable. Anything else is refused so a parameter
# cannot silently change which database is opened.
_QUERY_ENV = {
    "sslmode": "PGSSLMODE",
    "sslrootcert": "PGSSLROOTCERT",
    "sslcert": "PGSSLCERT",
    "sslkey": "PGSSLKEY",
    "sslcrl": "PGSSLCRL",
    "connect_timeout": "PGCONNECT_TIMEOUT",
    "gssencmode": "PGGSSENCMODE",
    "channel_binding": "PGCHANNELBINDING",
    "target_session_attrs": "PGTARGETSESSIONATTRS",
}
# The child process is built from this allowlist, plus LC_* and the
# PG* variables this command sets from the URL. Anything else in the
# parent environment, including PGSERVICEFILE, PGOPTIONS, PGSSLMODE,
# and PGPASSFILE, is not passed on.
_KEPT_ENV_KEYS = frozenset({"PATH", "HOME", "LANG", "TMPDIR"})
_RELATIONS_SQL = text(
    "SELECT n.nspname, c.relname "
    "FROM pg_class AS c "
    "JOIN pg_namespace AS n ON n.oid = c.relnamespace "
    "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') "
    "AND n.nspname NOT LIKE 'pg_toast%' "
    "AND n.nspname NOT LIKE 'pg_temp%' "
    "AND c.relkind IN ('r', 'p', 'v', 'm', 'S', 'f') "
    "ORDER BY n.nspname, c.relname"
)
_MISSING_TOOL = (
    "{tool} was not found on PATH. On macOS, install the PostgreSQL "
    "client tools, for example `brew install libpq`, and add that "
    "bin directory to PATH."
)


class DatabaseUrlError(Exception):
    """The URL is missing, not PostgreSQL, or not safe to pass on.

    The message is fixed text. It holds no part of the URL, so it
    cannot hold the password.
    """


class PgTarget:
    """The connection pieces ``pg_dump`` and ``pg_restore`` need.

    ``engine_url`` is the same parsed URL, for the SQLAlchemy engine
    that checks whether a restore target is empty. ``secrets`` are
    the strings :func:`redact` removes from tool output.
    """

    def __init__(
        self,
        host,
        port,
        username,
        password,
        database,
        extra_env,
        engine_url=None,
        secrets=(),
    ):
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.database = database
        self.extra_env = extra_env
        self.engine_url = engine_url
        self.secrets = tuple(secrets)


def _reject(message):
    raise DatabaseUrlError(message)


def _password_secrets(raw, password):
    """The URL and its password in every spelling output can show.

    ``make_url`` returns the decoded password. The URL holds it as
    typed, which may be percent-encoded. ``make_url`` reads that
    typed text from after the first ``:`` of the user part up to the
    first ``@``. The same slice is kept here only when it decodes to
    the parsed password, so a URL of another shape adds nothing.
    """
    if not password:
        return [raw]
    secrets = [raw, password, quote(password, safe="")]
    userinfo = raw.partition("://")[2].partition("@")[0]
    typed = userinfo.partition(":")[2]
    if typed and unquote(typed) == password:
        secrets.append(typed)
    return secrets


def redact(text, target):
    """Replace ``target``'s password and URL with ``***``.

    The match ignores case, so a tool that changes the case of a
    message still cannot show the password.
    """
    redacted = text
    secrets = {item for item in target.secrets if item}
    for secret in sorted(secrets, key=len, reverse=True):
        redacted = re.sub(
            re.escape(secret), "***", redacted, flags=re.IGNORECASE
        )
    return redacted


def _has_control_character(text):
    return any(not char.isprintable() for char in text)


def _check_database_name(database):
    """Refuse a name that ``pg_dump`` could read as more than a name.

    ``pg_dump --dbname`` and ``pg_restore --dbname`` treat a value
    with ``=``, or one that starts with ``postgresql:`` or
    ``postgres:``, as a connection string whose settings override
    ``--host`` and ``--port``. The live-database check and the tool
    would then look at different databases. ``#`` starts a fragment
    for other URL readers, and a space is almost always a typo.
    """
    if (
        "=" in database
        or "#" in database
        or any(char.isspace() for char in database)
        or _has_control_character(database)
        or database.lower().startswith(("postgresql:", "postgres:"))
    ):
        _reject(
            "The database name in the URL may not contain '=', '#', "
            "or spaces, and may not start with 'postgresql:'. Use a "
            "plain name such as investment_ai_restore."
        )


def parse_postgres_url(url):
    """Read a PostgreSQL URL into host, port, role, and database.

    The URL is parsed once, with SQLAlchemy ``make_url``, the reader
    the app uses. Every check, the client command, the client
    environment, the emptiness check, and the redaction come from
    that one result. ``postgresql+psycopg2://`` and ``postgres://``
    are accepted. The driver name is not passed to ``pg_dump``. An
    omitted port is 5432. Query parameters other than ``sslmode``
    and the other known libpq settings are refused. ``make_url``
    drops a query parameter with an empty value, so it is ignored
    here as it is in the app.
    """
    raw = "" if url is None else str(url).strip()
    if not raw:
        _reject("The database URL must be a PostgreSQL URL.")
    try:
        parsed = make_url(raw)
    except (ArgumentError, ValueError):
        _reject("The database URL could not be read.")
    driver = parsed.drivername.split("+", 1)[0]
    if driver not in {"postgresql", "postgres"}:
        _reject("The database URL must be a PostgreSQL URL.")
    host = parsed.host or ""
    database = parsed.database or ""
    # make_url ends the password at the first "@". With a second "@"
    # in the URL, the rest of the password lands in the host, the
    # database name, or the query, and from there in argv, the dump
    # file name, and messages. Only the text after "@" is looked at
    # in the parsed fields, so a "%40" in the role or password is fine.
    # make_url reads the text before "@" as role and password only
    # when the role has no "/". With "me/x:pw@host" or a ":///" typo,
    # it leaves the username unset and the "@" falls into the database
    # name or the query, taking the password with it. An empty role
    # ("://:pw@host") still parses as "", not None.
    if (
        raw.count("@") > 1
        or "@" in host
        or "@" in database
        or ("@" in raw and parsed.username is None)
    ):
        _reject(
            "The database URL may hold one '@', between the password "
            "and the host. Write an '@' in the password or role name "
            "as %40, and a '/' in the role name as %2F."
        )
    if parsed.port is not None and not 1 <= parsed.port <= 65535:
        _reject("The port in the database URL must be from 1 to 65535.")
    if "," in host:
        # libpq reads "a,b" as a host list. same_database compares
        # one host, so a list could reach the live server.
        _reject(
            "The database URL may name one host only. Remove the comma "
            "from the host."
        )
    if database == "":
        _reject("The database URL must include a database name.")
    _check_database_name(database)
    extra_env = _query_environment(parsed.query)
    passed_on = [host, parsed.username or "", parsed.password or ""]
    if any(_has_control_character(text) for text in passed_on) or any(
        _has_control_character(value) for value in extra_env.values()
    ):
        # subprocess raises "embedded null byte" for a NUL in argv or
        # the environment, and other control characters are typos.
        _reject(
            "The database URL has a control character in the role, "
            "password, host, or query. Remove it."
        )
    if driver == "postgres":
        # SQLAlchemy 2 has no "postgres" dialect. pg_dump accepts
        # both spellings, so the engine gets the one SQLAlchemy knows.
        parsed = parsed.set(drivername="postgresql")
    if parsed.port is None:
        parsed = parsed.set(port=5432)
    return PgTarget(
        host,
        parsed.port,
        parsed.username or "",
        parsed.password or "",
        database,
        extra_env,
        engine_url=parsed,
        secrets=_password_secrets(raw, parsed.password or ""),
    )


def _query_environment(query):
    """libpq environment variables from the parsed query.

    ``make_url`` returns a tuple for a key given twice. Keys are
    compared without case. A message names a key only when it is one
    of this module's own names, never text taken from the URL.
    """
    seen = {}
    for key, value in query.items():
        lowered = key.lower()
        if lowered not in _QUERY_ENV:
            _reject(
                "The database URL has a query parameter this command "
                f"does not accept. Accepted: {', '.join(_QUERY_ENV)}."
            )
        if lowered in seen or isinstance(value, tuple):
            _reject(
                f"The database URL query parameter {lowered!r} is repeated."
            )
        seen[lowered] = value
    return {_QUERY_ENV[key]: value for key, value in seen.items()}


def _connection_args(target):
    arguments = [f"--dbname={target.database}", f"--port={target.port}"]
    if target.host:
        arguments.append(f"--host={target.host}")
    if target.username:
        arguments.append(f"--username={target.username}")
    return arguments


def build_dump_command(url, destination):
    """``pg_dump -Fc`` for ``url``, writing ``destination``.

    The password is not part of the command. Call
    ``child_environment`` for the environment that carries it.
    """
    target = parse_postgres_url(url)
    return [
        "pg_dump",
        "-Fc",
        "--no-password",
        f"--file={destination}",
        *_connection_args(target),
    ]


def build_restore_command(url, dump_path):
    """``pg_restore`` into ``url`` without dropping existing objects.

    ``--single-transaction`` makes a failed restore roll back.
    ``--no-owner`` keeps objects owned by the role in the URL, so
    a dump made by a different role can load on this Mac.
    """
    target = parse_postgres_url(url)
    return [
        "pg_restore",
        "--no-password",
        "--no-owner",
        "--no-privileges",
        "--single-transaction",
        *_connection_args(target),
        str(dump_path),
    ]


def child_environment(url, base_env):
    """Environment for the client tool.

    Only ``PATH``, ``HOME``, ``LANG``, ``LC_*``, and ``TMPDIR`` are
    copied from ``base_env``. ``PGPASSWORD`` is set when the URL has
    a password. SSL and the other known libpq settings are set only
    when the URL's query names them. A parent ``PGSSLMODE``,
    ``PGPASSFILE``, ``PGOPTIONS``, or ``PGSERVICEFILE`` is not copied.
    """
    target = parse_postgres_url(url)
    env = {}
    for key, value in base_env.items():
        if key in _KEPT_ENV_KEYS or key.startswith("LC_"):
            env[key] = value
    if target.password:
        env["PGPASSWORD"] = target.password
    env.update(target.extra_env)
    return env


def _is_local_ip(host):
    """Whether ``host`` is a loopback address, ``0.0.0.0``, or ``::``.

    ``ipaddress`` treats every address in ``127.0.0.0/8`` and ``::1``
    as loopback. ``0.0.0.0`` and ``::`` are not loopback, but a
    client that dials them reaches a server on this machine. libpq
    also accepts the short IPv4 forms ``inet_aton`` reads, such as
    ``127.1``. Reading more spellings as local only makes the
    live-database check refuse more.
    """
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        try:
            address = ipaddress.ip_address(socket.inet_aton(host))
        except (OSError, ValueError):
            return False
    return bool(address.is_loopback or address.is_unspecified)


def _host_key(host):
    lowered = (host or "").lower().rstrip(".")
    if lowered.startswith("[") and lowered.endswith("]"):
        lowered = lowered[1:-1]
    if lowered in {"", "localhost"} or _is_local_ip(lowered):
        return "local"
    return lowered


def same_database(left, right):
    """Whether restoring ``right`` would write the database ``left`` names.

    A Unix socket, ``localhost``, every loopback address
    (``127.0.0.0/8`` and ``::1``, including short forms such as
    ``127.1``), ``0.0.0.0``, and ``::`` are this machine.
    The role is ignored, and the database name is compared without
    case. The same name and port are the live copy when either URL
    is local. Two non-local hosts stay different.
    """
    first = parse_postgres_url(left)
    second = parse_postgres_url(right)
    if first.port != second.port:
        return False
    if first.database.casefold() != second.database.casefold():
        return False
    left_host = _host_key(first.host)
    right_host = _host_key(second.host)
    if left_host == right_host:
        return True
    return left_host == "local" or right_host == "local"


def default_backup_directory():
    """Directory for new dumps. It is outside the repository."""
    home = Path.home()
    if sys.platform == "darwin":
        return (
            home
            / "Library"
            / "Application Support"
            / "Investment-AI-Companion"
            / "backups"
        )
    xdg = os.environ.get("XDG_DATA_HOME", "").strip()
    if xdg:
        return Path(xdg) / "investment-ai-companion" / "backups"
    return home / ".local" / "share" / "investment-ai-companion" / "backups"


def _safe_database_name(database):
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "_", database).strip("_")
    return cleaned or "database"


def default_backup_path(database, now):
    """Timestamped dump path for ``database`` at ``now`` (UTC)."""
    moment = (
        now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    )
    stamp = moment.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = f"investment-ai-{_safe_database_name(database)}-{stamp}.dump"
    return default_backup_directory() / name


def user_relation_names(connection):
    """``schema.table`` names for relations outside the system catalogs.

    A database from ``CREATE DATABASE`` returns an empty list. Tables,
    views, sequences, and foreign tables all count, so a restore does
    not start in a database that already holds objects.
    """
    rows = connection.execute(_RELATIONS_SQL).fetchall()
    return [f"{schema}.{name}" for schema, name in rows]


@contextmanager
def _without_libpq_environment():
    """Remove every ``PG*`` variable from ``os.environ`` for a while.

    psycopg2 runs libpq inside this process, and libpq reads
    ``PGHOST``, ``PGHOSTADDR``, ``PGPORT``, ``PGSERVICE``, and the
    rest from the process environment when it connects. The client
    tool never sees them (:func:`child_environment`), so the check
    must not either. The variables are put back afterwards.
    """
    saved = {
        key: value for key, value in os.environ.items() if key[:2] == "PG"
    }
    for key in saved:
        del os.environ[key]
    try:
        yield
    finally:
        os.environ.update(saved)


def database_relations(url):
    """Open ``url`` and return :func:`user_relation_names`.

    The engine gets the URL :func:`parse_postgres_url` read, with the
    port set, and connects with no ``PG*`` variable in the
    environment. ``pg_restore`` gets the same host, port, role, and
    database, so this check opens the database ``pg_restore`` will.
    """
    with _without_libpq_environment():
        engine = create_engine(parse_postgres_url(url).engine_url)
        try:
            with engine.connect() as connection:
                return user_relation_names(connection)
        finally:
            engine.dispose()


def _parser():
    parser = argparse.ArgumentParser(
        prog="python -m scripts.postgres_backup",
        description=(
            "Back up or restore the local PostgreSQL database. "
            "The password is read from DATABASE_URL and passed to "
            "pg_dump or pg_restore in the environment. It is not "
            "placed on the command line and it is not printed. "
            "backup writes a custom-format dump (pg_dump -Fc). "
            "On macOS the default directory is ~/Library/Application "
            "Support/Investment-AI-Companion/backups/. "
            "restore loads that dump into the empty database named by "
            "RESTORE_DATABASE_URL (environment or .env) or --target-url. "
            "It refuses the "
            "database named by DATABASE_URL. It refuses a database "
            "that already has tables unless --allow-non-empty is set, "
            "and that flag does not drop existing objects."
        ),
    )
    commands = parser.add_subparsers(
        dest="command", required=True, metavar="{backup,restore}"
    )
    backup = commands.add_parser("backup", help="Write a custom-format dump.")
    backup.add_argument(
        "--output",
        help=(
            "Dump file to write. The default is a timestamped file "
            "outside the repository. An existing file is not overwritten."
        ),
    )
    restore = commands.add_parser(
        "restore",
        help="Load a custom-format dump into an empty database.",
    )
    restore.add_argument(
        "dump",
        help="Custom-format dump file to restore.",
    )
    restore.add_argument(
        "--target-url",
        help=(
            "Database to restore into. Overrides RESTORE_DATABASE_URL. "
            "A URL on the command line can appear in shell history "
            "and in ps, so prefer the environment variable."
        ),
    )
    restore.add_argument(
        "--allow-non-empty",
        action="store_true",
        help=(
            "Run even when the target already has tables. "
            "Does not drop those tables, and does not allow the "
            "database named by DATABASE_URL."
        ),
    )
    return parser


def _parse_args(argv):
    try:
        return _parser().parse_args(argv)
    except SystemExit as exc:
        if exc.code is None:
            return 0
        if isinstance(exc.code, int):
            return exc.code
        return 2


def _lookup_sources(environ, env_file):
    """Where ``DATABASE_URL`` is read from.

    A caller that passes ``environ`` is isolating the command from
    the process environment and from ``.env``, unless it also passes
    ``env_file``. The command-line default uses the process
    environment and then ``.env`` in the current directory.
    """
    if environ is None:
        file_path = Path.cwd() / ".env" if env_file is None else env_file
        return os.environ, file_path
    return environ, env_file


def _env_file_value(env_file, key):
    """One value from ``env_file``. Other keys in the file are ignored."""
    if env_file is None or not Path(env_file).is_file():
        return ""
    values = dotenv_values(env_file)
    if not values:
        return ""
    stored = values.get(key)
    if stored is None:
        return ""
    return str(stored).strip()


def database_url_from(lookup, env_file):
    """``DATABASE_URL`` from ``lookup``, then from ``env_file``.

    Only that one key is read from the file. Other secrets in the
    file stay there.
    """
    raw = (lookup.get("DATABASE_URL") or "").strip()
    if raw:
        return raw
    return _env_file_value(env_file, "DATABASE_URL")


def _inside_repository(path):
    try:
        path.resolve().relative_to(_REPO_ROOT)
    except ValueError:
        return False
    return True


def _remove_partial(path):
    try:
        path.unlink(missing_ok=True)
    except OSError:
        return


def _create_private_file(path):
    """Create an empty ``path`` with mode 0600, or raise if it exists.

    ``O_EXCL`` refuses a file that is already there, so a check-then-
    create race cannot overwrite a dump. The mode is 0600 before
    ``pg_dump`` writes. Group and other bits are absent, so the
    process umask cannot turn the new file into 0644.
    """
    descriptor = os.open(
        path,
        os.O_CREAT | os.O_EXCL | os.O_WRONLY,
        0o600,
    )
    os.close(descriptor)


def _read_header(path):
    """The first bytes of ``path``. Raises ``OSError``."""
    with path.open("rb") as handle:
        return handle.read(len(_CUSTOM_DUMP_HEADER))


def _is_custom_dump(path):
    try:
        return _read_header(path) == _CUSTOM_DUMP_HEADER
    except OSError:
        return False


def _print_tool_error(tool, stderr, url):
    print(f"{tool} failed.", file=sys.stderr)
    cleaned = redact(stderr or "", parse_postgres_url(url)).strip()
    if cleaned:
        print(cleaned, file=sys.stderr)


def _run_tool(runner, command, env, url):
    """Run ``command``. Return ``(returncode, stderr)`` or an exit int.

    An int return means the caller should exit with that code. The
    tool was missing, or it did not return the usual three values.
    """
    try:
        result = runner(command, env)
    except FileNotFoundError:
        print(_MISSING_TOOL.format(tool=command[0]), file=sys.stderr)
        return 1
    if not isinstance(result, tuple) or len(result) != 3:
        print(f"{command[0]} failed.", file=sys.stderr)
        return 1
    returncode, _stdout, stderr = result
    if returncode != 0:
        _print_tool_error(command[0], stderr, url)
        return 1
    return (0, stderr)


def run_command(command, env):
    """Run the client tool. The password stays in ``env``."""
    completed = subprocess.run(
        command,
        env=env,
        check=False,
        capture_output=True,
        text=True,
    )
    return completed.returncode, completed.stdout or "", completed.stderr or ""


def _backup(args, source_url, now, runner):
    try:
        target = parse_postgres_url(source_url)
        if args.output:
            destination = Path(args.output)
        else:
            destination = default_backup_path(
                target.database,
                datetime.now(timezone.utc) if now is None else now,
            )
    except DatabaseUrlError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if _inside_repository(destination):
        print(
            "Refusing to write a dump inside the repository. "
            "Choose a path outside it.",
            file=sys.stderr,
        )
        return 2
    try:
        destination.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        print("Could not create the backup directory.", file=sys.stderr)
        return 1
    if args.output is None:
        os.chmod(destination.parent, 0o700)
    try:
        _create_private_file(destination)
    except FileExistsError:
        print(
            "Refusing to overwrite an existing dump file.",
            file=sys.stderr,
        )
        return 2
    except OSError:
        print("Could not create the dump file.", file=sys.stderr)
        return 1
    succeeded = False
    try:
        command = build_dump_command(source_url, destination)
        env = child_environment(source_url, os.environ)
        outcome = _run_tool(runner, command, env, source_url)
        if isinstance(outcome, int):
            return outcome
        if not _is_custom_dump(destination):
            print("pg_dump did not write a dump file.", file=sys.stderr)
            return 1
        succeeded = True
        print(f"Wrote {destination}")
        return 0
    finally:
        if not succeeded:
            _remove_partial(destination)


def _target_url(args, lookup, env_file):
    chosen = (args.target_url or "").strip()
    if chosen:
        return chosen
    raw = (lookup.get("RESTORE_DATABASE_URL") or "").strip()
    if raw:
        return raw
    return _env_file_value(env_file, "RESTORE_DATABASE_URL")


def _restore(args, source_url, lookup, env_file, runner, relations):
    target_url = _target_url(args, lookup, env_file)
    if not target_url:
        print(
            "Set RESTORE_DATABASE_URL to an empty database, in the "
            "environment or in .env, or pass --target-url. A URL on "
            "the command line can appear in shell history and in ps, "
            "so prefer the environment variable or .env.",
            file=sys.stderr,
        )
        return 2
    try:
        if same_database(source_url, target_url):
            print(
                "Refusing to restore into the database named by "
                "DATABASE_URL. Create a new empty database and set "
                "RESTORE_DATABASE_URL to that database. This command "
                "does not write the live database.",
                file=sys.stderr,
            )
            return 2
        parse_postgres_url(target_url)
    except DatabaseUrlError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    dump = Path(args.dump)
    if not dump.is_file():
        print("The dump file does not exist.", file=sys.stderr)
        return 2
    try:
        header = _read_header(dump)
    except OSError:
        print("The dump file could not be read.", file=sys.stderr)
        return 2
    if header != _CUSTOM_DUMP_HEADER:
        print(
            "The dump file is not a PostgreSQL custom-format dump.",
            file=sys.stderr,
        )
        return 2
    try:
        names = relations(target_url)
    except Exception:
        # The driver message repeats the URL, password included.
        # The printed line does not.
        print(
            "Could not connect to the target database. "
            "Create an empty database and check RESTORE_DATABASE_URL.",
            file=sys.stderr,
        )
        return 1
    if names and not args.allow_non_empty:
        shown = ", ".join(names[:5])
        extra = len(names) - 5
        if extra > 0:
            shown = f"{shown}, and {extra} more"
        print(
            "Refusing to restore: the target database is not empty "
            f"({shown}). Create a new empty database, or pass "
            "--allow-non-empty if you have checked this target. "
            "That flag does not drop existing objects, and this "
            "command still refuses the database named by DATABASE_URL.",
            file=sys.stderr,
        )
        return 2
    command = build_restore_command(target_url, dump)
    env = child_environment(target_url, os.environ)
    outcome = _run_tool(runner, command, env, target_url)
    if isinstance(outcome, int):
        return outcome
    database = parse_postgres_url(target_url).database
    print(f"Restored into database {database}.")
    return 0


def main(
    argv=None,
    *,
    environ=None,
    now=None,
    runner=None,
    relations=None,
    env_file=None,
):
    """Run backup or restore. See the module docstring for exit codes."""
    if argv is None:
        argv = sys.argv[1:]
    parsed = _parse_args(list(argv))
    if isinstance(parsed, int):
        return parsed
    lookup, file_path = _lookup_sources(environ, env_file)
    source_url = database_url_from(lookup, file_path)
    if not source_url:
        print(
            "Set DATABASE_URL to the PostgreSQL database, "
            "or put DATABASE_URL in .env. The password is not printed.",
            file=sys.stderr,
        )
        return 2
    tool = run_command if runner is None else runner
    if parsed.command == "backup":
        return _backup(parsed, source_url, now, tool)
    relation_lookup = database_relations if relations is None else relations
    return _restore(
        parsed, source_url, lookup, file_path, tool, relation_lookup
    )


if __name__ == "__main__":
    sys.exit(main())
