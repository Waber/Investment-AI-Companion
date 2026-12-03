"""``alembic upgrade head`` on a database that has no tables.

The chain used to start by altering ``companies``, which startup
created with ``create_all``. An empty database has to reach the same
schema the models describe. Revision ids stay ``0001`` through
``0011``: a later revision still revises ``0011``.
"""

from sqlalchemy import inspect, text

from app.core.database import create_db_engine
from tests.company_migration import (
    assert_empty_metadata_diff,
    downgrade_base,
    script_head,
    upgrade_head,
)


def test_upgrade_head_on_an_empty_sqlite_database_matches_the_models(tmp_path):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'empty.db'}")
    with engine.connect() as connection:
        assert inspect(connection).get_table_names() == []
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
