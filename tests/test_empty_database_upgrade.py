"""``alembic upgrade head`` on a database that has no tables.

The chain used to start by altering ``companies``, which startup
created with ``create_all``. An empty database has to reach the same
schema the models describe. The revision ids did not change, so a
later revision still revises the head, ``0013``.
"""

import sys

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from alembic.migration import MigrationContext
from alembic.operations import Operations
from app.core.database import create_db_engine
from app.core.migrations import (
    _check_constraints_match,
    _folded_sql,
    prepare_database,
)
from tests.company_migration import (
    assert_empty_metadata_diff,
    downgrade_base,
    downgrade_to,
    script_head,
    upgrade_head,
    without_unreflectable_ticker_index,
)

_MODEL_CHECK = _folded_sql("instrument_type IN ('STOCK', 'ETF', 'ETC')")


def test_upgrade_head_on_an_empty_sqlite_database_matches_the_models(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'empty.db'}")
    with engine.connect() as connection:
        assert inspect(connection).get_table_names() == []
        connection.rollback()
        upgrade_head(connection)
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
        assert version == script_head()
        assert_empty_metadata_diff(connection)
        connection.execute(
            text(
                "INSERT INTO companies (name, ticker) VALUES ('Kept', 'KEEP')"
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
    engine.dispose()


def _companies_checks(connection):
    return [
        (reflected["name"], _folded_sql(reflected["sqltext"]))
        for reflected in inspect(connection).get_check_constraints("companies")
    ]


def test_upgrade_head_on_sqlite_names_the_instrument_type_check(tmp_path):
    """The CHECK reflects by name with the SQL the model declares.

    Adoption compares CHECK constraints by name and SQL, so a file that
    ``upgrade head`` built must pass the same comparison.
    """
    engine = create_db_engine(f"sqlite:///{tmp_path / 'named.db'}")
    with engine.connect() as connection:
        upgrade_head(connection)

        assert _companies_checks(connection) == [
            ("ck_companies_instrument_type", _MODEL_CHECK)
        ]
        assert _check_constraints_match(connection) is True
    engine.dispose()


def test_a_downgrade_base_round_trip_still_enforces_the_check(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'round_trip.db'}")
    with engine.connect() as connection:
        upgrade_head(connection)
        downgrade_base(connection)
        upgrade_head(connection)

        assert [name for name, _sql in _companies_checks(connection)] == [None]
        with pytest.raises(IntegrityError):
            connection.execute(
                text(
                    "INSERT INTO companies (name, ticker, instrument_type) "
                    "VALUES ('B', 'BOND', 'BOND')"
                )
            )
        connection.rollback()
    engine.dispose()


def test_a_batch_rebuild_of_companies_keeps_the_check(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'rebuilt.db'}")
    with engine.connect() as connection:
        upgrade_head(connection)
        connection.commit()
        connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
        with without_unreflectable_ticker_index():
            operations = Operations(MigrationContext.configure(connection))
            with operations.batch_alter_table("companies", recreate="always"):
                pass
        connection.commit()

        assert _companies_checks(connection) == [
            ("ck_companies_instrument_type", _MODEL_CHECK)
        ]
    engine.dispose()


def test_downgrading_0001_on_an_upgrade_head_file_drops_its_columns(
    tmp_path,
):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'down.db'}")
    with engine.connect() as connection:
        upgrade_head(connection)
        downgrade_to(connection, "0001")
        downgrade_base(connection)

        columns = {
            column["name"]
            for column in inspect(connection).get_columns("companies")
        }
        assert "instrument_type" not in columns
        assert "isin" not in columns
        assert _companies_checks(connection) == []
    engine.dispose()


def test_prepare_database_leaves_sys_path_unchanged(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'path.db'}")
    before = list(sys.path)

    prepare_database(engine)
    prepare_database(engine)

    assert sys.path == before
    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
    engine.dispose()
    assert version == script_head()
