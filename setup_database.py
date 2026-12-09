#!/usr/bin/env python3
"""Migrate the database to head, and optionally load sample companies.

``python setup_database.py`` runs ``alembic upgrade head`` and does not
load sample rows. ``python setup_database.py --adopt-existing`` records
an unversioned database whose tables already match this version.
``python setup_database.py --seed`` loads AAPL, MSFT, and TSLA into an
empty SQLite file. A PostgreSQL URL, any other non-SQLite URL, and a
database that already has a company are refused unless
``--allow-sample-seed`` is passed. The refusal exits with status 1 and
writes no sample rows.

Do not run ``--seed`` on the real database. The override is the
command-line flag only. An environment variable cannot turn it on.
"""

import argparse
import sys

from sqlalchemy import inspect, text
from sqlalchemy.engine.url import make_url

from app.core.config import settings

# PostgreSQL is the real local database. ``postgres://`` is the libpq
# alias; SQLAlchemy reports that scheme as ``postgres``, not
# ``postgresql``. A driver suffix (``postgresql+psycopg2``) still
# reports the backend ``postgresql``.
_POSTGRES_BACKENDS = frozenset({"postgresql", "postgres"})

_POSTGRES_MESSAGE = (
    "Refusing to seed a PostgreSQL database. "
    "--seed loads sample companies (AAPL, MSFT, TSLA) and must not "
    "run against the real database. Create the tables without "
    "--seed, then import real instruments. "
    "No sample rows were written. "
    "Pass --allow-sample-seed only for a throwaway database."
)
_COMPANIES_MESSAGE = (
    "Refusing to seed a database that already has companies. "
    "--seed loads sample companies (AAPL, MSFT, TSLA). "
    "No sample rows were written. "
    "Pass --allow-sample-seed only for a throwaway database."
)
_NOT_SQLITE_MESSAGE = (
    "Refusing to seed because DATABASE_URL is not a SQLite "
    "database. --seed loads sample companies (AAPL, MSFT, TSLA) "
    "and is only for an empty throwaway SQLite file. "
    "No sample rows were written. "
    "Pass --allow-sample-seed only for a throwaway database."
)
_UNREADABLE_MESSAGE = (
    "Refusing to seed because DATABASE_URL could not be read. "
    "No sample rows were written."
)
_CHECK_MESSAGE = (
    "Refusing to seed because the database could not be checked "
    "for existing companies. No sample rows were written."
)
_SETUP_FAILED_MESSAGE = "Database setup failed. No sample rows were written."
_FAILED_AFTER_SEED_MESSAGE = (
    "Database setup failed after the sample rows were written. "
    "AAPL, MSFT, and TSLA are stored."
)
_OVERRIDE_WITHOUT_SEED_MESSAGE = (
    "--allow-sample-seed needs --seed. Without --seed no sample rows "
    "are loaded, so there is nothing to override."
)


def failure_pointer(exc: BaseException) -> str:
    """Fixed text that points the owner at the troubleshooting tips.

    Only the class name is used, for example ``OperationalError``.
    A class name comes from code, not from the database. ``str(exc)``
    can hold the URL and password, so it is never part of this line.
    """
    return (
        f"Error type: {type(exc).__name__}. "
        "See Troubleshooting in DATABASE_SETUP.md."
    )


class SeedRefused(RuntimeError):
    """``--seed`` stopped before it wrote sample rows."""


def sample_seed_block_reason(database_url: str) -> str | None:
    """Why ``--seed`` must stop, or None when the URL is SQLite.

    The URL itself is never part of the message. A password in
    ``DATABASE_URL`` must not land in the terminal or in a log of
    this command. A value that cannot be parsed is refused too:
    an unreadable URL is not treated as a throwaway SQLite file.
    """
    try:
        backend = make_url(database_url.strip()).get_backend_name().lower()
    except Exception:
        return _UNREADABLE_MESSAGE
    if backend in _POSTGRES_BACKENDS:
        return _POSTGRES_MESSAGE
    if backend != "sqlite":
        return _NOT_SQLITE_MESSAGE
    return None


def database_has_companies(db_engine) -> bool:
    """True when ``companies`` exists and holds at least one row.

    A missing table is an empty database, so the caller may create
    tables and seed. Any error while looking is a refusal. The
    error from the driver can contain the URL, so it is not copied
    into the message.
    """
    try:
        with db_engine.connect() as connection:
            inspector = inspect(connection)
            if "companies" not in inspector.get_table_names():
                return False
            row = connection.execute(
                text("SELECT 1 FROM companies LIMIT 1")
            ).first()
        return row is not None
    except Exception as exc:
        raise SeedRefused(_CHECK_MESSAGE) from exc


def open_database():
    """Import the engine only after a refused ``--seed`` has returned.

    Importing ``app.core.database`` builds the engine from
    ``DATABASE_URL``. Creating tables then connects. A refused
    ``--seed`` returns before this import, so the command does not
    contact that database.
    """
    from app.core.database import SessionLocal, engine
    from app.core.init_db import init_db, seed_sample_data

    return engine, SessionLocal, init_db, seed_sample_data


def printable_setup_errors() -> tuple[type[Exception], ...]:
    """Setup errors whose message may be printed as it is.

    Each type here has fixed text that tells the owner which
    migration to run and holds no URL, host, or SQL. Every other
    error prints the fixed failure line and ``failure_pointer(exc)``,
    never ``str(exc)``. Add a new type of that kind to this tuple and
    nowhere else.

    The import is lazy for the reason given in ``open_database``:
    ``app.core.init_db`` imports the engine.
    """
    from app.core.init_db import CompanySchemaError, ThesisSchemaError
    from app.core.migrations import (
        DatabaseAheadOfCodeError,
        DatabaseNotAtHeadError,
        EmptyVersionTableError,
        SchemaMismatchError,
        UnversionedDatabaseError,
        VersionWithoutTablesError,
    )

    return (
        CompanySchemaError,
        ThesisSchemaError,
        DatabaseAheadOfCodeError,
        DatabaseNotAtHeadError,
        EmptyVersionTableError,
        SchemaMismatchError,
        UnversionedDatabaseError,
        VersionWithoutTablesError,
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Setup database for Investment AI Companion",
        # A prefix of --allow-sample-seed must not count as the
        # override. --a, --allow, and --allow-s are unknown arguments.
        allow_abbrev=False,
    )
    parser.add_argument(
        "--seed",
        action="store_true",
        help=(
            "Load sample companies into an empty SQLite file. "
            "Refused for PostgreSQL and for a database that "
            "already has companies."
        ),
    )
    parser.add_argument(
        "--allow-sample-seed",
        action="store_true",
        help=(
            "Load sample companies even when DATABASE_URL is "
            "PostgreSQL or the database already has companies. "
            "Throwaway databases only. Needs --seed. An existing "
            "company is still left unchanged."
        ),
    )
    parser.add_argument(
        "--adopt-existing",
        action="store_true",
        help=(
            "Record an unversioned database whose tables already match "
            "this version. Refuses a database that does not match, an "
            "empty database, and a versioned database behind head."
        ),
    )
    return parser


def _progress(line: str) -> None:
    print(f"📋 {line}")


def _refuse(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def main(argv: list[str] | None = None) -> None:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.allow_sample_seed and not args.seed:
        # parser.error prints the usage line and exits with status 2,
        # the same as any other bad argument.
        parser.error(_OVERRIDE_WITHOUT_SEED_MESSAGE)
    # URL check before open_database(), so a PostgreSQL --seed does
    # not import the engine and does not connect.
    if args.seed and not args.allow_sample_seed:
        reason = sample_seed_block_reason(settings.DATABASE_URL)
        if reason is not None:
            _refuse(reason)

    printable: tuple[type[Exception], ...] = ()
    # Set once the sample rows are committed. A later error, such as a
    # BrokenPipeError from a success print piped into ``head``, then
    # gets a failure line that says the rows are stored.
    seeded = False
    try:
        engine, session_local, init_db, seed_sample_data = open_database()
        printable = printable_setup_errors()
        if args.seed and not args.allow_sample_seed:
            if database_has_companies(engine):
                _refuse(_COMPANIES_MESSAGE)

        print("🚀 Setting up database for Investment AI Companion...")
        init_db(
            adopt_existing=args.adopt_existing,
            upgrade_versioned=True,
            report=_progress,
        )

        if args.seed:
            print("🌱 Seeding database with sample data...")
            db = session_local()
            try:
                seeded = seed_sample_data(db) is True
            finally:
                db.close()
            if seeded:
                print("Sample data seeded successfully!")
        else:
            print(
                "The schema is ready. Do not run "
                "python setup_database.py --seed "
                "on the real database. Import real instruments instead."
            )

        print("\n🎉 Database setup complete!")
        print(
            "You can now run the application with: "
            "python -m uvicorn main:app --host 127.0.0.1 --reload"
        )
    except SeedRefused as refused:
        _refuse(str(refused))
    except Exception as exc:
        # The driver message can include the host and a SQL statement.
        # Keep it off the terminal. The process still exits non-zero.
        print(
            _FAILED_AFTER_SEED_MESSAGE if seeded else _SETUP_FAILED_MESSAGE,
            file=sys.stderr,
        )
        if isinstance(exc, printable):
            print(str(exc), file=sys.stderr)
        else:
            print(failure_pointer(exc), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
