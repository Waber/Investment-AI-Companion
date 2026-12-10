"""Unversioned databases are adopted only when the schema matches."""

import pytest
from sqlalchemy import inspect, text

from app.core.database import Base, create_db_engine
from app.core.init_db import init_db
from app.core.migrations import (
    DatabaseNotAtHeadError,
    OpenTransactionError,
    SchemaMismatchError,
    UnversionedDatabaseError,
    prepare_database,
)
from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    script_head,
    upgrade_to,
)


def _version(connection):
    names = inspect(connection).get_table_names()
    if "alembic_version" not in names:
        return None
    return connection.execute(
        text("SELECT version_num FROM alembic_version")
    ).scalar()


def test_adopt_existing_keeps_rows_from_a_current_create_all_database(
    tmp_path,
):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'current.db'}")
    Base.metadata.create_all(bind=engine)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO companies (name, ticker) VALUES ('Kept', 'KEEP')"
            )
        )

    init_db(bind=engine, adopt_existing=True)

    with engine.connect() as connection:
        assert _version(connection) == script_head()
        row = connection.execute(
            text("SELECT name, ticker FROM companies WHERE ticker = 'KEEP'")
        ).one()
        assert row == ("Kept", "KEEP")
    engine.dispose()


def test_adopt_existing_rejects_a_mismatched_schema(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE companies ("
                "id INTEGER PRIMARY KEY, "
                "name VARCHAR(255) NOT NULL, "
                "ticker VARCHAR(20) NOT NULL)"
            )
        )
        connection.execute(
            text("INSERT INTO companies (name, ticker) VALUES ('Old', 'OLD')")
        )

    try:
        init_db(bind=engine, adopt_existing=True)
    except SchemaMismatchError as error:
        assert "Nothing was changed" in str(error)
    else:
        raise AssertionError("mismatched schema was adopted")

    with engine.connect() as connection:
        assert _version(connection) is None
        columns = {
            column["name"]
            for column in inspect(connection).get_columns("companies")
        }
        assert columns == {"id", "name", "ticker"}
        assert (
            connection.execute(text("SELECT name FROM companies")).scalar()
            == "Old"
        )
    engine.dispose()


def test_unversioned_database_without_the_flag_is_unchanged(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'plain.db'}")
    Base.metadata.create_all(bind=engine)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO companies (name, ticker) VALUES ('Kept', 'KEEP')"
            )
        )

    try:
        init_db(bind=engine)
    except UnversionedDatabaseError as error:
        assert "Nothing was changed" in str(error)
        assert "--adopt-existing" in str(error)
    else:
        raise AssertionError("unversioned database was migrated")

    with engine.connect() as connection:
        assert _version(connection) is None
        assert (
            connection.execute(text("SELECT ticker FROM companies")).scalar()
            == "KEEP"
        )
    engine.dispose()


def test_versioned_database_upgrades_without_adoption(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'mid.db'}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
    with engine.connect() as connection:
        upgrade_to(connection, "0008")
        assert _version(connection) == "0008"

    init_db(bind=engine, upgrade_versioned=True)

    with engine.connect() as connection:
        assert _version(connection) == script_head()
    engine.dispose()


def test_prepare_database_does_not_upgrade_a_versioned_database_by_default(
    tmp_path,
):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'behind.db'}")
    with engine.connect() as connection:
        upgrade_to(connection, "0012")

    with pytest.raises(DatabaseNotAtHeadError):
        prepare_database(engine)

    with engine.connect() as connection:
        assert _version(connection) == "0012"
    engine.dispose()


def test_prepare_database_rejects_a_non_engine():
    with pytest.raises(TypeError):
        prepare_database(object())


def test_init_db_uses_the_given_engine_not_settings(tmp_path, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(
        settings,
        "DATABASE_URL",
        "postgresql://postgres:postgres@127.0.0.1:1/not_used",
    )
    engine = create_db_engine(f"sqlite:///{tmp_path / 'private.db'}")
    init_db(bind=engine)
    with engine.connect() as connection:
        assert _version(connection) == script_head()
    engine.dispose()


def test_init_db_finds_the_revisions_from_another_directory(
    tmp_path, monkeypatch
):
    """``alembic.ini`` names ``script_location`` relative to the root.

    Startup from an IDE or a service manager may not run in the
    repository root. The revisions are still found.
    """
    head = script_head()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    engine = create_db_engine(f"sqlite:///{tmp_path / 'cwd.db'}")
    init_db(bind=engine)
    with engine.connect() as connection:
        assert _version(connection) == head
    engine.dispose()


def test_prepare_database_leaves_a_caller_transaction_alone(tmp_path):
    """Uncommitted work on the given connection is not rolled back.

    The function refuses to run instead, and the caller's commit
    still stores the row.
    """
    engine = create_db_engine(f"sqlite:///{tmp_path / 'caller.db'}")
    init_db(bind=engine)
    with engine.connect() as connection:
        connection.execute(
            text(
                "INSERT INTO companies (name, ticker) VALUES ('Kept', 'KEEP')"
            )
        )
        with pytest.raises(OpenTransactionError) as error:
            prepare_database(connection)
        assert "Nothing was changed" in str(error.value)
        connection.commit()
    with engine.connect() as connection:
        assert (
            connection.execute(text("SELECT ticker FROM companies")).scalar()
            == "KEEP"
        )
    engine.dispose()


def test_prepare_database_accepts_a_connection_with_no_transaction(
    tmp_path,
):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'connection.db'}")
    with engine.connect() as connection:
        prepare_database(connection)
        assert _version(connection) == script_head()
    engine.dispose()
