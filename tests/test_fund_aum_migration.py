"""Revision 0012 on SQLite: AUM moves from FLOAT to exact text.

PostgreSQL runs the same steps in
``tests/integration/test_postgres_fund_aum_migration.py``.

A stored float is rewritten to the canonical 8-place string. Null
stays null. Downgrade returns the column to FLOAT. The company row
stays. One head remains.
"""

from decimal import Decimal

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from alembic.config import Config
from alembic.script import ScriptDirectory
from app.core.database import create_db_engine
from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    downgrade_to,
    upgrade_to,
)

# Values a float column can store. 0.1 is the classic inexact binary
# fraction. The upgrade must come back as the decimal 0.1, not the
# expansion. 1e15 is the application cap and must survive whole.
_EXACT = (
    ("tenth", 0.1, "0.10000000"),
    ("whole", 1250000000, "1250000000.00000000"),
    ("cap", 1000000000000000, "1000000000000000.00000000"),
    ("zero", 0, "0.00000000"),
)


def _version(connection):
    return connection.execute(
        text("SELECT version_num FROM alembic_version")
    ).scalar()


def _prepare(tmp_path):
    """A database at 0011 with one ETF and one float AUM row per case."""
    engine = create_db_engine(f"sqlite:///{tmp_path / 'aum.db'}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
    connection = engine.connect()
    upgrade_to(connection, "0011")
    connection.commit()
    connection.execute(
        text(
            "INSERT INTO companies (id, name, ticker, instrument_type) "
            "VALUES (1, 'Fund', 'FUND', 'ETF')"
        )
    )
    connection.execute(
        text(
            "INSERT INTO fund_attributes (company_id, issuer, aum, as_of) "
            "VALUES (1, 'Kept', NULL, '2026-09-30')"
        )
    )
    for offset, (_name, raw, _text) in enumerate(_EXACT, start=2):
        connection.execute(
            text(
                "INSERT INTO companies (id, name, ticker, instrument_type) "
                "VALUES (:id, 'Fund', :ticker, 'ETF')"
            ),
            {"id": offset, "ticker": f"F{offset}"},
        )
        connection.execute(
            text(
                "INSERT INTO fund_attributes (company_id, aum) "
                "VALUES (:id, :aum)"
            ),
            {"id": offset, "aum": raw},
        )
    connection.commit()
    return engine, connection


def test_alembic_head_is_0012_revising_0011():
    """One head. 0012 revises 0011. 0011 still revises 0010."""
    script = ScriptDirectory.from_config(Config("alembic.ini"))
    assert script.get_heads() == ["0012"]
    assert script.get_revision("0012").down_revision == "0011"
    assert script.get_revision("0011").down_revision == "0010"


def test_0012_keeps_existing_aum_values_and_downgrade_restores_float(
    tmp_path,
):
    """Upgrade rewrites each float. Downgrade keeps the rows.

    The column is TEXT after the upgrade, so SQLite does not store
    the amount as a binary float. A negative insert is still rejected.
    A second upgrade of the downgraded rows writes the same text.
    """
    engine, connection = _prepare(tmp_path)
    try:
        upgrade_to(connection, "0012")
        connection.commit()
        assert _version(connection) == "0012"
        columns = {
            column["name"]: str(column["type"]).upper()
            for column in inspect(connection).get_columns("fund_attributes")
        }
        assert "TEXT" in columns["aum"]
        assert "FLOAT" not in columns["aum"]

        missing = connection.execute(
            text("SELECT aum FROM fund_attributes WHERE company_id = 1")
        ).scalar()
        assert missing is None
        for offset, (_name, _raw, expected) in enumerate(_EXACT, start=2):
            stored = connection.execute(
                text("SELECT aum FROM fund_attributes WHERE company_id = :id"),
                {"id": offset},
            ).scalar()
            assert stored == expected
            assert Decimal(stored) == Decimal(expected)

        connection.execute(
            text(
                "INSERT INTO companies (id, name, ticker, instrument_type) "
                "VALUES (9, 'Fund', 'NEG', 'ETF')"
            )
        )
        with pytest.raises(IntegrityError):
            connection.execute(
                text(
                    "INSERT INTO fund_attributes (company_id, aum) "
                    "VALUES (9, -1)"
                )
            )
        connection.rollback()
        assert _version(connection) == "0012"

        downgrade_to(connection, "0011")
        connection.commit()
        assert _version(connection) == "0011"
        downgraded = {
            column["name"]: str(column["type"]).upper()
            for column in inspect(connection).get_columns("fund_attributes")
        }
        assert "FLOAT" in downgraded["aum"]
        kept = connection.execute(
            text("SELECT issuer FROM fund_attributes WHERE company_id = 1")
        ).scalar()
        assert kept == "Kept"
        company = connection.execute(
            text("SELECT ticker FROM companies WHERE id = 1")
        ).scalar()
        assert company == "FUND"

        upgrade_to(connection, "0012")
        connection.commit()
        for offset, (_name, _raw, expected) in enumerate(_EXACT, start=2):
            stored = connection.execute(
                text("SELECT aum FROM fund_attributes WHERE company_id = :id"),
                {"id": offset},
            ).scalar()
            assert stored == expected
    finally:
        connection.close()
        engine.dispose()
