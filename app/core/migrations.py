"""Build or record the schema with Alembic.

An empty database runs ``upgrade head``. The revisions from ``0001``
to the head (``0013``) create the tables the models describe.

A database that already has ``alembic_version`` and is behind head
runs ``upgrade head`` only when the caller asks for it
(``upgrade_versioned=True``, which ``setup_database.py`` passes to
``init_db``). Application startup keeps ``init_db``'s ``False``: it
stops with
``DatabaseNotAtHeadError`` so the owner can take a backup and run the
upgrade on purpose. A revision these scripts do not have raises
``DatabaseAheadOfCodeError`` on both paths. A revision with no other
tables raises ``VersionWithoutTablesError``; an ``alembic_version``
table with no row and no other tables is empty. Tables with an
``alembic_version`` that has no row are at base: an upgrade still
starts there, unless the tables already match the models, which
raises ``EmptyVersionTableError``. Adoption refuses that state too.

Tables without ``alembic_version`` are not migrated on their own.
Replaying ``0001`` would alter tables that ``create_all`` already
built in their final shape, and later revisions rebuild some of
those tables. ``adopt_existing`` compares the live schema with the
models. A match runs ``stamp head`` and leaves every row in place.
A mismatch changes nothing. Stamping ``0001`` and upgrading would
be the wrong record: the tables are already at head.

The comparison and the stamp use one connection but two transactions:
each catalog read is rolled back before Alembic opens its own. A
schema change made by another client between the two is not seen.
Adoption is a one-off owner step on a database nothing else writes to.
"""

import re
import warnings
from collections.abc import Callable
from pathlib import Path

from sqlalchemy import CheckConstraint, bindparam, inspect, text
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.exc import SAWarning

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from app.models.database_models import Base

ROOT = Path(__file__).resolve().parents[2]

_REFLECTION_SKIPPED = (
    "Skipped unsupported reflection of "
    "expression-based index uq_companies_ticker"
)
_AUTOGENERATE_SKIPPED = (
    "autogenerate skipping metadata-specified "
    "expression-based index 'uq_companies_ticker'"
)

# A single-quoted SQL literal. A doubled quote ('') is an escaped quote.
_SQL_LITERAL = re.compile(r"('(?:[^']|'')*')")

# Quoted text SQLite allows in a CREATE statement: a literal, or an
# identifier in double quotes or backticks. A comment marker inside
# one of them is not a comment.
_SQL_QUOTED = re.compile(
    "|".join(
        (
            r"'(?:[^']|'')*'",
            r'"(?:[^"]|"")*"',
            r"`(?:[^`]|``)*`",
        )
    )
)

# Any whole word in a trigger or view, including words inside a
# string. A false match only refuses adoption.
_SQL_WORD = re.compile(r"\w+")

_SQLITE_UPPER_TICKER = (
    "createuniqueindexuq_companies_tickeroncompanies(upper(ticker))"
)

# Current PostgreSQL writes the table in pg_indexes with its schema.
# Older versions leave the schema out when it is on the search_path.
# Both spellings are accepted; anything after the key list, such as
# WHERE or INCLUDE, is not.
_POSTGRES_UPPER_TICKER = (
    "CREATE UNIQUE INDEX uq_companies_ticker ON {table} "
    "USING btree (upper((ticker)::text))"
)

_COMPARED = (
    "tables, columns, column types, nullability, server defaults, "
    "primary keys (on PostgreSQL also the sequence or identity of each "
    "id), indexes, unique constraints, foreign keys, and CHECK "
    "constraints (the names, and on SQLite also the SQL text)"
)

_NO_MANUAL_STAMP = (
    "Do not run `alembic stamp head` by hand on tables that do not "
    "match: every later upgrade would skip the revisions that stamp "
    "records as applied. A database an older version built is stamped "
    "with the head of that version, then upgraded, as README describes."
)

UNVERSIONED_MESSAGE = (
    "This database has tables and no alembic_version. Nothing was "
    "changed. An empty database is built with `alembic upgrade head`. "
    "A database whose tables already match this version is recorded "
    "with `python setup_database.py --adopt-existing`. That command "
    "compares " + _COMPARED + " with the models, then runs "
    "`alembic stamp head` and keeps the existing rows. A mismatch "
    "is refused and nothing is changed. Do not add instrument_type or "
    "isin by hand: that skips the ck_companies_instrument_type CHECK, "
    "the uq_companies_isin unique index, and `alembic stamp head`. "
    + _NO_MANUAL_STAMP
    + " Do not run `alembic upgrade head` on a database that already "
    "has the current tables."
)

MISMATCH_MESSAGE = (
    "This database has tables and no alembic_version, and those tables "
    "do not match the current models. Nothing was changed. "
    "`python setup_database.py --adopt-existing` runs `alembic stamp "
    "head` only when " + _COMPARED + " already match. An older "
    "database is not adopted by this command. " + _NO_MANUAL_STAMP
)


COMMENT_MESSAGE = (
    "This database has tables and no alembic_version, and the stored "
    "SQL of a table or index this version compares contains a SQL "
    "comment (-- or /*). Nothing was changed. SQLite keeps the "
    "CREATE text as written, and a comment can read like a constraint "
    "that the table does not have, so such a database is not adopted. "
    "Rebuild those tables without the comments, or build a new "
    "database with `alembic upgrade head` and copy the rows into it. "
    + _NO_MANUAL_STAMP
)

TRIGGER_OR_VIEW_MESSAGE = (
    "This database has tables and no alembic_version, and it has a "
    "trigger or a view that uses a table this version compares. "
    "Nothing was changed. The schema check does not compare triggers "
    "or views, and a later revision that rebuilds a table on SQLite "
    "does not keep that table's triggers, so such a database is not "
    "adopted. Drop the trigger or view, adopt the database, then "
    "create it again if you still need it. " + _NO_MANUAL_STAMP
)

NOT_AT_HEAD_MESSAGE = (
    "This database has an Alembic version that is not the head of this "
    "version. Application startup and `python -m app.core.init_db` do "
    "not migrate an existing database. Nothing was changed. Take a "
    "backup first: "
    "`python -m scripts.postgres_backup backup` for PostgreSQL (see "
    "docs/postgres-backup.md), or a copy of the SQLite file. Then run "
    "`python setup_database.py`, which runs `alembic upgrade head`, "
    "and start the application again."
)

ADOPT_VERSIONED_MESSAGE = (
    "This database already has an Alembic version, and it is not the "
    "head of this version. --adopt-existing only records a database "
    "that has tables and no alembic_version, so nothing was changed. "
    "Take a backup first: `python -m scripts.postgres_backup backup` "
    "for PostgreSQL (see docs/postgres-backup.md), or a copy of the "
    "SQLite file. Then run `python setup_database.py` without "
    "--adopt-existing, which runs `alembic upgrade head`."
)

NOTHING_TO_ADOPT_MESSAGE = (
    "This database has no tables, so --adopt-existing has nothing to "
    "record. Nothing was changed. Run `python setup_database.py` "
    "without --adopt-existing: it builds an empty database with "
    "`alembic upgrade head`."
)

VERSION_WITHOUT_TABLES_MESSAGE = (
    "This database records an Alembic revision and has no other "
    "tables. Nothing was changed. The revision says the tables were "
    "built, so `alembic upgrade head` would not build them again. "
    "Check that DATABASE_URL names the database you meant, and on "
    "PostgreSQL the schema. If the tables are gone, restore a backup. "
    "To build new tables here instead, drop the alembic_version table, "
    "then run `python setup_database.py`."
)

EMPTY_VERSION_ADOPT_MESSAGE = (
    "This database has tables and an alembic_version table with no "
    "revision in it, for example after `alembic stamp base`. Nothing "
    "was changed. --adopt-existing only records a database that has no "
    "alembic_version table. If the tables already match this version, "
    "take a backup, drop the empty alembic_version table, and run "
    "`python setup_database.py --adopt-existing` again. If an older "
    "version built them, stamp the revision they really have, as "
    "README describes, and run `python setup_database.py` without "
    "--adopt-existing. " + _NO_MANUAL_STAMP
)

EMPTY_VERSION_MATCHING_MESSAGE = (
    "This database has tables that already match this version and an "
    "alembic_version table with no revision in it, for example after "
    "`alembic stamp base`. Nothing was changed. `alembic upgrade head` "
    "would start from base and fail on tables that already exist. Take "
    "a backup, drop the empty alembic_version table, then run "
    "`python setup_database.py --adopt-existing`, which compares the "
    "tables with the models and runs `alembic stamp head`."
)

AHEAD_OF_CODE_MESSAGE = (
    "This database records an Alembic revision that this version of the "
    "code does not have, so a newer version of the code built or "
    "upgraded it. Nothing was changed. Switch to that newer version of "
    "the code, or restore a backup taken before that upgrade."
)

OPEN_TRANSACTION_MESSAGE = (
    "prepare_database was given a connection with an open transaction. "
    "Nothing was changed. Commit or roll back that transaction first: "
    "the migration runs in a transaction of its own."
)


class DatabaseAheadOfCodeError(RuntimeError):
    """``alembic_version`` names a revision this code does not have.

    A newer version of the code applied it. Nothing ran: no revision
    here can upgrade or downgrade from a revision it cannot find.
    """


class DatabaseNotAtHeadError(RuntimeError):
    """Startup found a versioned database that is not at head.

    Nothing ran. The upgrade is an explicit step after a backup.
    """


class OpenTransactionError(RuntimeError):
    """The connection passed in already had a transaction open.

    Rolling it back would discard the caller's uncommitted work, so
    nothing is read or migrated.
    """


class UnversionedDatabaseError(RuntimeError):
    """Tables exist and ``alembic_version`` does not.

    Startup raises this instead of guessing which revision the tables
    came from. The database is left as it was.
    """


class VersionWithoutTablesError(RuntimeError):
    """``alembic_version`` has a revision and there are no other tables."""


class EmptyVersionTableError(RuntimeError):
    """Tables exist and ``alembic_version`` has no revision row."""


class SchemaMismatchError(RuntimeError):
    """Adoption was requested and the tables are not the current models.

    Nothing was stamped and no revision ran.
    """


def prepare_database(
    bind,
    *,
    adopt_existing: bool = False,
    upgrade_versioned: bool = False,
    report: Callable[[str], None] | None = None,
) -> None:
    """Upgrade ``bind`` to head, or stamp head when adoption matches.

    ``upgrade_versioned=False`` still builds an empty database, and a
    database at head is left alone. A versioned database behind head
    raises ``DatabaseNotAtHeadError`` instead of being upgraded.
    ``adopt_existing=True`` only stamps: it refuses an empty database
    and a versioned database behind head, whatever
    ``upgrade_versioned`` says.

    ``report`` receives one line before each step that writes, and a
    line when there is nothing to do. The default prints nothing.

    ``bind`` is an Engine, or a Connection that has no open
    transaction. A connection with an open transaction raises
    ``OpenTransactionError``. A connection is used as it is,
    including its ``search_path``, and it is not closed here.
    """
    say = report if report is not None else _silent
    if isinstance(bind, Connection):
        if bind.in_transaction():
            raise OpenTransactionError(OPEN_TRANSACTION_MESSAGE)
        _prepare_connection(
            bind,
            adopt_existing=adopt_existing,
            upgrade_versioned=upgrade_versioned,
            say=say,
        )
        return
    if not isinstance(bind, Engine):
        raise TypeError("prepare_database expects an Engine or a Connection")
    with bind.connect() as connection:
        _prepare_connection(
            connection,
            adopt_existing=adopt_existing,
            upgrade_versioned=upgrade_versioned,
            say=say,
        )


def _silent(_line: str) -> None:
    pass


def _prepare_connection(connection, *, adopt_existing, upgrade_versioned, say):
    names = set(inspect(connection).get_table_names())
    _end_read(connection)
    user_tables = names - {"alembic_version"}
    config = _config(connection)
    if not user_tables:
        if "alembic_version" in names and _recorded_revisions(connection):
            raise VersionWithoutTablesError(VERSION_WITHOUT_TABLES_MESSAGE)
        if adopt_existing:
            raise SchemaMismatchError(NOTHING_TO_ADOPT_MESSAGE)
        say("The database has no tables. Running `alembic upgrade head`...")
        command.upgrade(config, "head")
        return
    if "alembic_version" not in names:
        _adopt(connection, config, adopt_existing=adopt_existing, say=say)
        return
    current, heads = _revisions(connection, config)
    if set(current) == set(heads):
        say(f"The database is already at the Alembic head {_named(heads)}.")
        return
    if not current:
        _refuse_an_empty_version_table(connection, adopt_existing)
    if adopt_existing:
        raise DatabaseNotAtHeadError(ADOPT_VERSIONED_MESSAGE)
    if not upgrade_versioned:
        raise DatabaseNotAtHeadError(NOT_AT_HEAD_MESSAGE)
    say(
        f"Current revision {_named(current)}, head {_named(heads)}. "
        "Running `alembic upgrade head`..."
    )
    command.upgrade(config, "head")


def _adopt(connection, config, *, adopt_existing, say):
    if not adopt_existing:
        raise UnversionedDatabaseError(UNVERSIONED_MESSAGE)
    say(
        "Checking the existing tables against the models before "
        "`alembic stamp head`..."
    )
    if _sqlite_schema_has_comment(connection):
        raise SchemaMismatchError(COMMENT_MESSAGE)
    if _sqlite_trigger_or_view_uses_a_compared_table(connection):
        raise SchemaMismatchError(TRIGGER_OR_VIEW_MESSAGE)
    if not _schema_matches_models(connection):
        raise SchemaMismatchError(MISMATCH_MESSAGE)
    say("The tables match the models. Running `alembic stamp head`...")
    command.stamp(config, "head")


def _refuse_an_empty_version_table(connection, adopt_existing):
    if adopt_existing:
        raise EmptyVersionTableError(EMPTY_VERSION_ADOPT_MESSAGE)
    if _schema_matches_models(connection):
        raise EmptyVersionTableError(EMPTY_VERSION_MATCHING_MESSAGE)


def _named(revisions):
    return ", ".join(sorted(revisions)) or "base"


def _revisions(connection, config):
    """The revisions ``alembic_version`` records, and the script heads.

    A revision the script directory does not know raises
    ``DatabaseAheadOfCodeError``. Without this check the caller would
    get the "behind head" advice, and the upgrade it suggests fails
    with Alembic's "Can't locate revision".
    """
    current = _recorded_revisions(connection)
    script = ScriptDirectory.from_config(config)
    known = {revision.revision for revision in script.walk_revisions()}
    if not set(current) <= known:
        raise DatabaseAheadOfCodeError(AHEAD_OF_CODE_MESSAGE)
    return tuple(current), tuple(script.get_heads())


def _recorded_revisions(connection):
    try:
        return MigrationContext.configure(connection).get_current_heads()
    finally:
        _end_read(connection)


def _config(connection):
    config = Config(str(ROOT / "alembic.ini"))
    # alembic.ini says "script_location = alembic", which Alembic
    # resolves against the working directory, not the ini file.
    config.set_main_option("script_location", str(ROOT / "alembic"))
    # alembic.ini also says "prepend_sys_path = .", which inserts the
    # working directory at the front of sys.path on every call. This
    # process already imports app, and env.py is loaded by file path.
    config.set_main_option("prepend_sys_path", "")
    config.attributes["connection"] = connection
    return config


def _end_read(connection):
    """Close the transaction a catalog read in this module opened.

    ``prepare_database`` refuses a connection that arrives with a
    transaction open, so the only transaction here is the read's.
    Revisions 0007 and 0013 refuse to rebuild a SQLite table while a
    transaction is open, so the read is rolled back before Alembic
    starts its own.
    """
    if connection.in_transaction():
        connection.rollback()


def _sqlite_schema_has_comment(connection):
    """True when a compared table or index has a comment in its SQL.

    SQLite reflects CHECK constraints by reading the stored
    ``CREATE TABLE`` text, and ``_upper_ticker_index_present`` reads
    the stored ``CREATE INDEX`` text. Neither skips comments, so
    ``-- CONSTRAINT ck_x CHECK (...)`` reflects as a live, named
    CHECK. Refusing any comment is simpler and safer than parsing
    one out. PostgreSQL rewrites the definitions it stores, so it is
    not checked.
    """
    if connection.dialect.name != "sqlite":
        return False
    tables = [table.name for table in Base.metadata.sorted_tables]
    try:
        rows = connection.execute(
            text(
                "SELECT sql FROM sqlite_master "
                "WHERE type IN ('table', 'index') "
                "AND tbl_name IN :tables AND sql IS NOT NULL"
            ).bindparams(bindparam("tables", expanding=True)),
            {"tables": tables},
        ).scalars()
        return any(_has_sql_comment(sql) for sql in rows)
    finally:
        _end_read(connection)


def _sqlite_trigger_or_view_uses_a_compared_table(connection):
    if connection.dialect.name != "sqlite":
        return False
    compared = {table.name for table in Base.metadata.sorted_tables}
    try:
        rows = connection.execute(
            text(
                "SELECT tbl_name, sql FROM sqlite_master "
                "WHERE type IN ('trigger', 'view')"
            )
        ).all()
    finally:
        _end_read(connection)
    return any(
        not compared.isdisjoint(_SQL_WORD.findall(f"{owner} {sql}".lower()))
        for owner, sql in rows
    )


def _has_sql_comment(sql):
    """True when ``--`` or ``/*`` appears outside quoted text."""
    unquoted = _SQL_QUOTED.sub(" ", sql)
    return "--" in unquoted or "/*" in unquoted


def _schema_matches_models(connection):
    try:
        if _metadata_diff(connection):
            return False
        return (
            _primary_keys_match(connection)
            and _upper_ticker_index_present(connection)
            and _check_constraints_match(connection)
        )
    finally:
        _end_read(connection)


def _primary_keys_match(connection):
    inspector = inspect(connection)
    dialect = connection.dialect.name
    for table in Base.metadata.sorted_tables:
        live = inspector.get_pk_constraint(table.name)["constrained_columns"]
        if list(live) != [column.name for column in table.primary_key]:
            return False
        serial = table.autoincrement_column
        if serial is None:
            continue
        if dialect == "postgresql" and not _generates_ids(
            inspector.get_columns(table.name),
            serial.name,
            _owned_sequence(connection, table.name, serial.name),
        ):
            return False
        if dialect == "sqlite" and not _is_rowid_alias(
            connection, table.name, serial.name
        ):
            return False
    return True


def _owned_sequence(connection, table_name, column_name):
    return connection.execute(
        text("SELECT pg_get_serial_sequence(:table, :column)::regclass::text"),
        {"table": table_name, "column": column_name},
    ).scalar()


def _generates_ids(columns, column_name, sequence):
    for column in columns:
        if column["name"] == column_name:
            if column.get("identity"):
                return True
            own = f"nextval('{sequence}'::regclass)"
            return sequence is not None and column.get("default") == own
    return False


def _is_rowid_alias(connection, table_name, column_name):
    quoted = connection.dialect.identifier_preparer.quote(table_name)
    declared = {
        row[1]: row[2]
        for row in connection.exec_driver_sql(f"PRAGMA table_info({quoted})")
    }
    if declared.get(column_name, "").upper() != "INTEGER":
        return False
    indexes = connection.exec_driver_sql(f"PRAGMA index_list({quoted})")
    return all(row[3] != "pk" for row in indexes)


def _metadata_diff(connection):
    """Autogenerate operations that would make the database match.

    SQLite cannot reflect ``uq_companies_ticker``. That warning is
    hidden here, and ``_upper_ticker_index_present`` checks the
    catalog instead. Any other warning still surfaces.
    """
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message=_REFLECTION_SKIPPED,
            category=SAWarning,
        )
        warnings.filterwarnings(
            "ignore",
            message=_AUTOGENERATE_SKIPPED,
            category=UserWarning,
        )
        context = MigrationContext.configure(
            connection, opts={"compare_server_default": True}
        )
        return compare_metadata(context, Base.metadata)


def _check_constraints_match(connection):
    """True when each table has exactly the models' CHECK constraints.

    Autogenerate does not compare CHECK constraints at all. The names
    are compared on both dialects, and an unnamed or extra CHECK is a
    mismatch. SQLite stores the ``CREATE TABLE`` text, so the SQL is
    compared there too, with case and whitespace folded outside
    quoted literals. PostgreSQL stores a rewritten form (``IN (...)``
    comes back as ``= ANY (ARRAY[...])``), so on PostgreSQL only the
    names are compared.
    """
    inspector = inspect(connection)
    dialect = connection.dialect
    for table in Base.metadata.sorted_tables:
        expected = {
            constraint.name: _folded_sql(
                constraint.sqltext.compile(
                    dialect=dialect, compile_kwargs={"literal_binds": True}
                )
            )
            for constraint in table.constraints
            if isinstance(constraint, CheckConstraint)
        }
        live = {
            reflected["name"]: _folded_sql(reflected["sqltext"])
            for reflected in inspector.get_check_constraints(table.name)
        }
        if dialect.name != "sqlite":
            expected = dict.fromkeys(expected)
            live = dict.fromkeys(live)
        if live != expected:
            return False
    return True


def _folded_sql(sql):
    """Drop whitespace and lowercase, except inside quoted literals.

    ``'STOCK'`` and ``'stock'`` are different values, so a CHECK that
    lists one must not match a CHECK that lists the other. Splitting on
    a capture group keeps the literals at the odd positions.
    """
    parts = _SQL_LITERAL.split(str(sql))
    return "".join(
        part if index % 2 else "".join(part.split()).lower()
        for index, part in enumerate(parts)
    )


def _upper_ticker_index_present(connection):
    """True when ``uq_companies_ticker`` is exactly the models' index.

    The autogenerate diff does not include this index on SQLite.
    A database that is missing it must not be stamped as head. The
    whole definition is compared, so a composite, partial, or collated
    index with the same name is a mismatch.
    """
    if connection.dialect.name == "sqlite":
        sql = connection.execute(
            text(
                "SELECT sql FROM sqlite_master "
                "WHERE type = 'index' AND name = 'uq_companies_ticker'"
            )
        ).scalar()
        return sql is not None and _folded_sql(sql) == _SQLITE_UPPER_TICKER
    row = connection.execute(
        text(
            "SELECT indexdef, quote_ident(current_schema()) FROM pg_indexes "
            "WHERE schemaname = current_schema() "
            "AND tablename = 'companies' "
            "AND indexname = 'uq_companies_ticker'"
        )
    ).first()
    if row is None:
        return False
    indexdef, schema = row
    return indexdef in {
        _POSTGRES_UPPER_TICKER.format(table=table)
        for table in ("companies", f"{schema}.companies")
    }
