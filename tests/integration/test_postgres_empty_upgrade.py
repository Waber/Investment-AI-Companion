"""Empty PostgreSQL databases are built by ``alembic upgrade head``.

The public schema stays on ``create_all``. This test uses its own
schema and drops it, including the Alembic version table.
"""

import pytest
from sqlalchemy import text

from app.core.database import Base
from app.core.init_db import init_db
from app.core.migrations import SchemaMismatchError, UnversionedDatabaseError
from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    assert_empty_metadata_diff,
    downgrade_base,
    script_head,
    upgrade_head,
    upgrade_to,
)

pytestmark = pytest.mark.integration

SCHEMA = "empty_database_upgrade"


def _scratch(connection):
    connection.execute(text(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE"))
    connection.execute(text(f"CREATE SCHEMA {SCHEMA}"))
    connection.execute(text(f"SET search_path TO {SCHEMA}"))
    connection.commit()


def _drop(connection):
    connection.rollback()
    connection.execute(text("SET search_path TO public"))
    connection.execute(text(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE"))
    connection.commit()


def _version(connection):
    return connection.execute(
        text("SELECT version_num FROM alembic_version")
    ).scalar()


def test_upgrade_head_on_an_empty_postgres_database_matches_the_models(
    postgres_engine,
):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            upgrade_head(connection)
            assert _version(connection) == script_head()
            assert_empty_metadata_diff(connection)
            connection.execute(
                text(
                    "INSERT INTO companies (name, ticker) "
                    "VALUES ('Kept', 'KEEP')"
                )
            )
            connection.commit()
            downgrade_base(connection)
            upgrade_head(connection)
            assert_empty_metadata_diff(connection)
            row = connection.execute(
                text(
                    "SELECT name, ticker, instrument_type FROM companies "
                    "WHERE ticker = 'KEEP'"
                )
            ).one()
            assert row == ("Kept", "KEEP", "STOCK")
        finally:
            _drop(connection)


def test_postgres_init_db_upgrades_an_empty_schema(postgres_engine):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            init_db(bind=connection)
            assert _version(connection) == script_head()
            assert_empty_metadata_diff(connection)
        finally:
            _drop(connection)


def test_postgres_unversioned_schema_is_not_changed(postgres_engine):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            Base.metadata.create_all(bind=connection)
            connection.execute(
                text(
                    "INSERT INTO companies (name, ticker) "
                    "VALUES ('Kept', 'KEEP')"
                )
            )
            connection.commit()
            with pytest.raises(UnversionedDatabaseError) as error:
                init_db(bind=connection)
            assert "Nothing was changed" in str(error.value)
            assert (
                connection.execute(
                    text("SELECT ticker FROM companies")
                ).scalar()
                == "KEEP"
            )
            names = connection.execute(
                text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = current_schema() "
                    "AND table_name = 'alembic_version'"
                )
            ).scalar()
            assert names is None
        finally:
            _drop(connection)


def test_postgres_adopt_existing_keeps_rows(postgres_engine):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            Base.metadata.create_all(bind=connection)
            connection.execute(
                text(
                    "INSERT INTO companies (name, ticker) "
                    "VALUES ('Kept', 'KEEP')"
                )
            )
            connection.commit()
            init_db(bind=connection, adopt_existing=True)
            assert _version(connection) == script_head()
            row = connection.execute(
                text(
                    "SELECT name, ticker FROM companies WHERE ticker = 'KEEP'"
                )
            ).one()
            assert row == ("Kept", "KEEP")
            assert_empty_metadata_diff(connection)
        finally:
            _drop(connection)


def test_postgres_adopt_existing_rejects_a_mismatch(postgres_engine):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            connection.execute(
                text(
                    "CREATE TABLE companies ("
                    "id integer PRIMARY KEY, "
                    "name varchar(255) NOT NULL, "
                    "ticker varchar(20) NOT NULL)"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO companies (id, name, ticker) "
                    "VALUES (1, 'Old', 'OLD')"
                )
            )
            connection.commit()
            with pytest.raises(SchemaMismatchError) as error:
                init_db(bind=connection, adopt_existing=True)
            assert "Nothing was changed" in str(error.value)
            assert (
                connection.execute(text("SELECT name FROM companies")).scalar()
                == "Old"
            )
            version = connection.execute(
                text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = current_schema() "
                    "AND table_name = 'alembic_version'"
                )
            ).scalar()
            assert version is None
        finally:
            _drop(connection)


@pytest.mark.parametrize(
    "change",
    [
        "ALTER TABLE companies DROP CONSTRAINT ck_companies_instrument_type",
        "DROP INDEX uq_companies_ticker",
        "ALTER TABLE companies ALTER COLUMN source DROP DEFAULT",
        "ALTER TABLE watchlist_items DROP CONSTRAINT watchlist_items_pkey",
        "ALTER TABLE watchlist_items ALTER COLUMN id DROP DEFAULT",
    ],
    ids=[
        "missing_check",
        "missing_upper_ticker_index",
        "missing_default",
        "missing_primary_key",
        "id_without_sequence_default",
    ],
)
def test_postgres_adopt_existing_refuses_a_partial_match(
    postgres_engine, change
):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            Base.metadata.create_all(bind=connection)
            connection.execute(text(change))
            connection.commit()
            with pytest.raises(SchemaMismatchError):
                init_db(bind=connection, adopt_existing=True)
            connection.rollback()
            version = connection.execute(
                text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = current_schema() "
                    "AND table_name = 'alembic_version'"
                )
            ).scalar()
            assert version is None
        finally:
            _drop(connection)


@pytest.mark.parametrize(
    "sequence",
    ["companies_id_seq", "loose_id_seq"],
    ids=["another_tables_sequence", "unowned_sequence"],
)
def test_postgres_adopt_existing_refuses_an_id_from_another_sequence(
    postgres_engine, sequence
):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            Base.metadata.create_all(bind=connection)
            connection.execute(text("CREATE SEQUENCE loose_id_seq"))
            connection.execute(
                text(
                    "ALTER TABLE watchlist_items ALTER COLUMN id "
                    f"SET DEFAULT nextval('{sequence}')"
                )
            )
            connection.commit()
            with pytest.raises(SchemaMismatchError):
                init_db(bind=connection, adopt_existing=True)
            connection.rollback()
            version = connection.execute(
                text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = current_schema() "
                    "AND table_name = 'alembic_version'"
                )
            ).scalar()
            assert version is None
        finally:
            _drop(connection)


@pytest.mark.parametrize(
    "replacement",
    [
        "CREATE UNIQUE INDEX uq_companies_ticker "
        "ON companies (upper(ticker), id)",
        "CREATE UNIQUE INDEX uq_companies_ticker "
        "ON companies (upper(ticker)) WHERE is_active",
        "CREATE UNIQUE INDEX uq_companies_ticker "
        "ON companies (upper(ticker)) INCLUDE (id)",
    ],
    ids=["composite", "partial", "include"],
)
def test_postgres_adopt_existing_refuses_a_weaker_upper_ticker_index(
    postgres_engine, replacement
):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            Base.metadata.create_all(bind=connection)
            connection.execute(text("DROP INDEX uq_companies_ticker"))
            connection.execute(text(replacement))
            connection.commit()
            with pytest.raises(SchemaMismatchError):
                init_db(bind=connection, adopt_existing=True)
            connection.rollback()
            version = connection.execute(
                text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = current_schema() "
                    "AND table_name = 'alembic_version'"
                )
            ).scalar()
            assert version is None
        finally:
            _drop(connection)


def test_postgres_versioned_schema_upgrades_without_adoption(postgres_engine):
    with postgres_engine.connect() as connection:
        _scratch(connection)
        try:
            connection.execute(text(LEGACY_COMPANIES))
            connection.execute(text(LEGACY_METRICS))
            connection.commit()
            upgrade_to(connection, "0008")
            assert _version(connection) == "0008"
            connection.commit()
            init_db(bind=connection, upgrade_versioned=True)
            assert _version(connection) == script_head()
        finally:
            _drop(connection)
