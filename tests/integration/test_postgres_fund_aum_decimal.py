"""AUM decimals on PostgreSQL: the API round trip and revision 0012.

The public schema stays on ``create_all``. The migration uses its
own schema and drops it, including the Alembic version table.
"""

from decimal import Decimal

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    downgrade_to,
    upgrade_to,
)
from tests.test_fund_aum_decimal import (
    _AUM_JSON,
    _AUM_TEXT,
    _CAP_JSON,
    _TENTH_JSON,
    _body,
    _fund,
)
from tests.test_fund_aum_migration import _EXACT, _version

pytestmark = pytest.mark.integration

SCHEMA = "fund_aum_0012"


@pytest.mark.asyncio
async def test_postgres_api_returns_an_aum_a_float_cannot_hold(
    postgres_client,
):
    """The same strings as the SQLite API test, stored in NUMERIC."""
    company_id = await _fund(postgres_client)
    url = f"/api/v1/instruments/{company_id}/fund-attributes"
    created = await postgres_client.post(url, json=_body())
    assert created.status_code == 201, created.text
    assert created.json()["aum"] == _AUM_JSON
    assert Decimal(created.json()["aum"]) == Decimal(_AUM_TEXT)

    tenth = await postgres_client.put(url, json=_body(aum="0.1"))
    assert tenth.status_code == 200, tenth.text
    assert tenth.json()["aum"] == _TENTH_JSON

    cap = await postgres_client.put(url, json=_body(aum="1e15"))
    assert cap.status_code == 200, cap.text
    assert cap.json()["aum"] == _CAP_JSON


def test_0012_keeps_existing_aum_values_on_postgresql(postgres_engine):
    """FLOAT becomes NUMERIC(24, 8). The amounts survive both ways."""
    with postgres_engine.connect() as connection:
        connection.execute(text(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE"))
        connection.execute(text(f"CREATE SCHEMA {SCHEMA}"))
        connection.execute(text(f"SET search_path TO {SCHEMA}"))
        connection.commit()
        try:
            connection.execute(text(LEGACY_COMPANIES))
            connection.execute(text(LEGACY_METRICS))
            connection.commit()
            upgrade_to(connection, "0011")
            connection.commit()
            connection.execute(
                text(
                    "INSERT INTO companies "
                    "(id, name, ticker, instrument_type) "
                    "VALUES (1, 'Fund', 'FUND', 'ETF')"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO fund_attributes "
                    "(company_id, issuer, aum, as_of) "
                    "VALUES (1, 'Kept', NULL, '2026-09-30')"
                )
            )
            for offset, (_name, raw, _expected) in enumerate(_EXACT, start=2):
                connection.execute(
                    text(
                        "INSERT INTO companies "
                        "(id, name, ticker, instrument_type) "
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

            upgrade_to(connection, "0012")
            connection.commit()
            assert _version(connection) == "0012"
            columns = {
                column["name"]: str(column["type"]).upper()
                for column in inspect(connection).get_columns(
                    "fund_attributes"
                )
            }
            assert columns["aum"] == "NUMERIC(24, 8)"
            missing = connection.execute(
                text("SELECT aum FROM fund_attributes WHERE company_id = 1")
            ).scalar()
            assert missing is None
            for offset, (_name, _raw, expected) in enumerate(_EXACT, start=2):
                stored = connection.execute(
                    text(
                        "SELECT aum FROM fund_attributes "
                        "WHERE company_id = :id"
                    ),
                    {"id": offset},
                ).scalar()
                assert stored == Decimal(expected)

            connection.execute(
                text(
                    "INSERT INTO companies "
                    "(id, name, ticker, instrument_type) "
                    "VALUES (9, 'Fund', 'NEG', 'ETF')"
                )
            )
            with pytest.raises(IntegrityError):
                with connection.begin_nested():
                    connection.execute(
                        text(
                            "INSERT INTO fund_attributes (company_id, aum) "
                            "VALUES (9, -1)"
                        )
                    )

            downgrade_to(connection, "0011")
            connection.commit()
            assert _version(connection) == "0011"
            downgraded = {
                column["name"]: str(column["type"]).upper()
                for column in inspect(connection).get_columns(
                    "fund_attributes"
                )
            }
            assert (
                "DOUBLE" in downgraded["aum"] or "FLOAT" in downgraded["aum"]
            )
            kept = connection.execute(
                text("SELECT issuer FROM fund_attributes WHERE company_id = 1")
            ).scalar()
            assert kept == "Kept"

            upgrade_to(connection, "0012")
            connection.commit()
            for offset, (_name, _raw, expected) in enumerate(_EXACT, start=2):
                stored = connection.execute(
                    text(
                        "SELECT aum FROM fund_attributes "
                        "WHERE company_id = :id"
                    ),
                    {"id": offset},
                ).scalar()
                assert stored == Decimal(expected)
        finally:
            connection.rollback()
            connection.execute(text("SET search_path TO public"))
            connection.execute(text(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE"))
            connection.commit()
