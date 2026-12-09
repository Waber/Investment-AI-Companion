"""Revision 0012 on SQLite: AUM moves from FLOAT to exact text.

PostgreSQL runs the same steps in
``tests/integration/test_postgres_fund_aum_decimal.py``.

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


def test_0012_revises_0011_and_0013_revises_0012():
    """0012 revises 0011. 0013, the head, revises 0012."""
    script = ScriptDirectory.from_config(Config("alembic.ini"))
    assert script.get_heads() == ["0013"]
    assert script.get_revision("0013").down_revision == "0012"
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


# Exact in float64, and still inside Numeric(24, 8). A cast through
# SQLite's own text (``1.0e+16``) would reject them.
_SHORT_REPR = (
    (9999999999999998, "9999999999999998.00000000"),
    (9999999999999996, "9999999999999996.00000000"),
    (10.25, "10.25000000"),
    (0.1, "0.10000000"),
)


def _companies(connection, rows):
    for company_id, ticker in rows:
        connection.execute(
            text(
                "INSERT INTO companies (id, name, ticker, instrument_type) "
                "VALUES (:id, 'Fund', :ticker, 'ETF')"
            ),
            {"id": company_id, "ticker": ticker},
        )


def test_0012_keeps_a_float_whose_short_repr_fits(tmp_path):
    """``9999999999999998`` is exact in float64 and below ``1e16``.

    SQLite's ``CAST(aum AS TEXT)`` prints ``1.0e+16``, which does not
    fit. The upgrade must store the short repr, eight places after
    the point. Ordinary fractions use that same path.
    """
    engine = create_db_engine(f"sqlite:///{tmp_path / 'wide.db'}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
    connection = engine.connect()
    try:
        upgrade_to(connection, "0011")
        connection.commit()
        _companies(
            connection,
            [(index, f"W{index}") for index in range(1, len(_SHORT_REPR) + 1)],
        )
        for index, (raw, _expected) in enumerate(_SHORT_REPR, start=1):
            connection.execute(
                text(
                    "INSERT INTO fund_attributes (company_id, aum) "
                    "VALUES (:id, :aum)"
                ),
                {"id": index, "aum": raw},
            )
        connection.commit()
        upgrade_to(connection, "0012")
        connection.commit()
        assert _version(connection) == "0012"
        for index, (_raw, expected) in enumerate(_SHORT_REPR, start=1):
            stored = connection.execute(
                text("SELECT aum FROM fund_attributes WHERE company_id = :id"),
                {"id": index},
            ).scalar()
            assert stored == expected
    finally:
        connection.close()
        engine.dispose()


def test_non_finite_and_overflow_legacy_aum_abort_sqlite(tmp_path):
    """NaN, infinity, and a value outside Numeric(24, 8) stop 0012.

    The version stays ``0011`` and the float cells are unchanged.
    A fitting row is not named. Deleting the preflight would store
    the overflow as text and this test would not see
    ``OversizedAumError``.
    """
    engine = create_db_engine(f"sqlite:///{tmp_path / 'bad.db'}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
    with engine.connect() as connection:
        upgrade_to(connection, "0011")
        connection.commit()
        _companies(
            connection, [(1, "GOOD"), (2, "NAN"), (3, "INF"), (4, "BIG")]
        )
        connection.execute(
            text(
                "INSERT INTO fund_attributes (id, company_id, aum) VALUES "
                "(1, 1, 10.5), (2, 2, 'NaN'), (3, 3, 1e999), (4, 4, 1e20)"
            )
        )
        connection.commit()
        before = connection.execute(
            text("SELECT id, aum FROM fund_attributes ORDER BY id")
        ).all()

    with pytest.raises(RuntimeError) as error:
        with engine.connect() as connection:
            upgrade_to(connection, "0012")

    assert type(error.value).__name__ == "OversizedAumError"
    assert str(error.value) == (
        "fund_attributes ids 2, 3, 4 have an AUM outside "
        "Numeric(24, 8) or an AUM that is not finite. "
        "This upgrade did not change those rows."
    )
    with engine.connect() as connection:
        assert _version(connection) == "0011"
        kind = str(
            {
                column["name"]: column["type"]
                for column in inspect(connection).get_columns(
                    "fund_attributes"
                )
            }["aum"]
        ).upper()
        assert "FLOAT" in kind
        after = connection.execute(
            text("SELECT id, aum FROM fund_attributes ORDER BY id")
        ).all()
        assert after == before
    engine.dispose()
