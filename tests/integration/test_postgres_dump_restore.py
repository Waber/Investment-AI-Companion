"""Dump a real PostgreSQL database and restore it into an empty one.

The test creates two databases beside ``TEST_POSTGRES_DSN``. It does
not write the database that name points at, and it does not call a
market-data provider. ``pg_dump`` and ``pg_restore`` must be on
``PATH`` (PostgreSQL 16 client tools in CI).
"""

import os
import re
import stat
import uuid

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine.url import make_url
from sqlalchemy.exc import SQLAlchemyError

from scripts.postgres_backup import main

pytestmark = pytest.mark.integration

_NAME = re.compile(r"^backup_test_[a-z0-9_]+$")
_PROBE = "backup_probe"
_NOTE = "kept-row-spółka"


def _check_name(name):
    if _NAME.fullmatch(name) is None:
        raise RuntimeError("refusing a database name that is not a test name")


def _quoted(name):
    _check_name(name)
    return '"' + name + '"'


def _url_for(admin_url, database):
    return admin_url.set(database=database).render_as_string(
        hide_password=False
    )


@pytest.fixture
def backup_pair(postgres_engine):
    """A source database with one row, and an empty target database."""
    dsn = os.environ["TEST_POSTGRES_DSN"]
    suffix = uuid.uuid4().hex[:8]
    source = f"backup_test_src_{suffix}"
    target = f"backup_test_dst_{suffix}"
    _check_name(source)
    _check_name(target)
    admin_url = make_url(dsn).set(database="postgres")
    admin = create_engine(
        admin_url.render_as_string(hide_password=False),
        isolation_level="AUTOCOMMIT",
    )
    source_engine = None
    try:
        with admin.connect() as connection:
            connection.execute(text(f"CREATE DATABASE {_quoted(source)}"))
            connection.execute(text(f"CREATE DATABASE {_quoted(target)}"))
        source_engine = create_engine(_url_for(admin_url, source))
        with source_engine.begin() as connection:
            connection.execute(
                text(
                    f"CREATE TABLE {_PROBE} ("
                    "id integer PRIMARY KEY, "
                    "note text NOT NULL)"
                )
            )
            connection.execute(
                text(f"INSERT INTO {_PROBE} (id, note) VALUES (1, :note)"),
                {"note": _NOTE},
            )
    except SQLAlchemyError as exc:
        if source_engine is not None:
            source_engine.dispose()
        try:
            with admin.connect() as connection:
                for name in (source, target):
                    connection.execute(
                        text(
                            "DROP DATABASE IF EXISTS "
                            f"{_quoted(name)} WITH (FORCE)"
                        )
                    )
        finally:
            admin.dispose()
        pytest.fail(
            "Could not prepare the backup databases "
            f"({type(exc).__name__}). The role needs permission to "
            "create databases."
        )
    try:
        yield {
            "source_url": _url_for(admin_url, source),
            "target_url": _url_for(admin_url, target),
            "target_name": target,
        }
    finally:
        source_engine.dispose()
        with admin.connect() as connection:
            for name in (source, target):
                connection.execute(
                    text(
                        f"DROP DATABASE IF EXISTS {_quoted(name)} WITH (FORCE)"
                    )
                )
        admin.dispose()


def test_dump_restores_the_known_row_into_an_empty_database(
    backup_pair, tmp_path
):
    dump = tmp_path / "round-trip.dump"
    backup_code = main(
        ["backup", "--output", str(dump)],
        environ={"DATABASE_URL": backup_pair["source_url"]},
    )
    assert backup_code == 0
    assert dump.is_file()
    assert dump.read_bytes().startswith(b"PGDMP")
    assert stat.S_IMODE(dump.stat().st_mode) == 0o600

    restore_code = main(
        ["restore", str(dump)],
        environ={
            "DATABASE_URL": backup_pair["source_url"],
            "RESTORE_DATABASE_URL": backup_pair["target_url"],
        },
    )
    assert restore_code == 0

    target = create_engine(backup_pair["target_url"])
    source = create_engine(backup_pair["source_url"])
    try:
        with target.connect() as connection:
            restored = connection.execute(
                text(f"SELECT id, note FROM {_PROBE}")
            ).fetchall()
        with source.connect() as connection:
            original = connection.execute(
                text(f"SELECT id, note FROM {_PROBE}")
            ).fetchall()
    finally:
        target.dispose()
        source.dispose()

    assert list(restored) == [(1, _NOTE)]
    assert list(original) == [(1, _NOTE)]

    # A second restore must not write over the copy that is no longer
    # empty. The row stays the one that was restored.
    again = main(
        ["restore", str(dump)],
        environ={
            "DATABASE_URL": backup_pair["source_url"],
            "RESTORE_DATABASE_URL": backup_pair["target_url"],
        },
    )
    assert again == 2
    target = create_engine(backup_pair["target_url"])
    try:
        with target.connect() as connection:
            again_rows = connection.execute(
                text(f"SELECT id, note FROM {_PROBE}")
            ).fetchall()
    finally:
        target.dispose()
    assert list(again_rows) == [(1, _NOTE)]


def test_restore_refuses_the_source_database(backup_pair, tmp_path):
    dump = tmp_path / "round-trip.dump"
    assert (
        main(
            ["backup", "--output", str(dump)],
            environ={"DATABASE_URL": backup_pair["source_url"]},
        )
        == 0
    )

    refused = main(
        ["restore", "--allow-non-empty", str(dump)],
        environ={
            "DATABASE_URL": backup_pair["source_url"],
            "RESTORE_DATABASE_URL": backup_pair["source_url"],
        },
    )
    assert refused == 2

    source = create_engine(backup_pair["source_url"])
    try:
        with source.connect() as connection:
            rows = connection.execute(
                text(f"SELECT note FROM {_PROBE}")
            ).fetchall()
    finally:
        source.dispose()
    assert list(rows) == [(_NOTE,)]
