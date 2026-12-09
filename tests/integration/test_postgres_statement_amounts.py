"""Statement amounts on PostgreSQL: the API round trip and revision 0013."""

from decimal import Decimal

import pytest
from sqlalchemy import inspect, text

from tests.company_migration import (
    assert_empty_metadata_diff,
    downgrade_to,
    upgrade_to,
)
from tests.test_financial_amount_migration import (
    COLUMNS,
    SHARED_EXACT,
    TIE,
    _version,
)
from tests.test_statement_amounts import _WIDE

pytestmark = pytest.mark.integration

SCHEMA = "statement_amounts_0013"
TIE_AWAY_FROM_ZERO = ("1.00000003", None, None, None, None)
EXACT = SHARED_EXACT + ((TIE, TIE_AWAY_FROM_ZERO),)


def _scratch(connection, schema):
    connection.execute(text(f"DROP SCHEMA IF EXISTS {schema} CASCADE"))
    connection.execute(text(f"CREATE SCHEMA {schema}"))
    connection.execute(text(f"SET search_path TO {schema}"))
    connection.commit()


def _drop(connection, schema):
    connection.rollback()
    connection.execute(text("SET search_path TO public"))
    connection.execute(text(f"DROP SCHEMA IF EXISTS {schema} CASCADE"))
    connection.commit()


def _at_0012(connection):
    upgrade_to(connection, "0012")
    connection.commit()
    connection.execute(
        text("INSERT INTO companies (id, name, ticker) VALUES (1, 'K', 'K')")
    )


def _insert(connection, row_id, values):
    connection.execute(
        text(
            "INSERT INTO financial_metrics (id, company_id, period_end, "
            "period_type, revenue, net_income, total_assets, "
            "total_liabilities, total_equity) VALUES (:id, 1, :end, "
            "'annual', :revenue, :net_income, :total_assets, "
            ":total_liabilities, :total_equity)"
        ),
        {
            "id": row_id,
            "end": f"20{10 + row_id}-12-31 00:00:00+00",
            **dict(zip(COLUMNS, values)),
        },
    )


def _stored(connection, row_id):
    return tuple(
        connection.execute(
            text(
                "SELECT revenue, net_income, total_assets, "
                "total_liabilities, total_equity FROM financial_metrics "
                "WHERE id = :id"
            ),
            {"id": row_id},
        ).one()
    )


def _types(connection):
    return {
        column["name"]: str(column["type"]).upper()
        for column in inspect(connection).get_columns("financial_metrics")
    }


def _decimals(expected):
    return tuple(None if item is None else Decimal(item) for item in expected)


@pytest.mark.asyncio
async def test_postgres_api_returns_an_amount_a_float_cannot_hold(
    postgres_client,
):
    company = await postgres_client.post(
        "/api/v1/companies/", json={"name": "Exact", "ticker": "EXACTPG"}
    )
    assert company.status_code == 201, company.text
    created = await postgres_client.post(
        "/api/v1/financial-metrics/",
        json={
            "company_id": company.json()["id"],
            "period_end": "2025-12-31T00:00:00Z",
            "period_type": "annual",
            "revenue": _WIDE,
            "total_equity": "-0",
            "net_income": -0.1,
        },
    )
    assert created.status_code == 201, created.text
    assert created.json()["revenue"] == _WIDE
    assert created.json()["total_equity"] == "0.00000000"
    assert created.json()["net_income"] == "-0.10000000"
    again = await postgres_client.get(
        f"/api/v1/financial-metrics/{created.json()['id']}"
    )
    assert again.json() == created.json()


def test_0013_converts_float_amounts_on_postgresql(postgres_engine):
    with postgres_engine.connect() as connection:
        _scratch(connection, SCHEMA)
        try:
            _at_0012(connection)
            for row_id, (raw, _expected) in enumerate(EXACT, start=1):
                _insert(connection, row_id, raw)
            _insert(connection, 9, (None,) * 5)
            connection.commit()

            upgrade_to(connection, "0013")
            connection.commit()

            assert _version(connection) == "0013"
            types = _types(connection)
            for column in COLUMNS:
                assert types[column] == "NUMERIC(28, 8)"
            for row_id, (_raw, expected) in enumerate(EXACT, start=1):
                assert _stored(connection, row_id) == _decimals(expected)
            assert _stored(connection, 9) == (None,) * 5
            assert_empty_metadata_diff(connection)

            downgrade_to(connection, "0012")
            connection.commit()
            assert _version(connection) == "0012"
            downgraded = _types(connection)["revenue"]
            assert "DOUBLE" in downgraded or "FLOAT" in downgraded
            assert _stored(connection, 1)[0] == 383285000000.0

            upgrade_to(connection, "0013")
            connection.commit()
            for row_id, (_raw, expected) in enumerate(EXACT, start=1):
                assert _stored(connection, row_id) == _decimals(expected)
        finally:
            _drop(connection, SCHEMA)


def test_0013_keeps_short_reprs_with_extra_float_digits_zero(
    postgres_engine,
):
    schema = f"{SCHEMA}_digits"
    with postgres_engine.connect() as connection:
        _scratch(connection, schema)
        connection.execute(text("SET extra_float_digits = 0"))
        connection.commit()
        try:
            _at_0012(connection)
            _insert(connection, 1, EXACT[2][0])
            connection.commit()

            upgrade_to(connection, "0013")
            connection.commit()

            assert _stored(connection, 1) == _decimals(EXACT[2][1])
        finally:
            _drop(connection, schema)


@pytest.mark.parametrize(
    "bad",
    ["'NaN'::float8", "'Infinity'::float8", "'-Infinity'::float8", "1e20"],
    ids=["nan", "infinity", "minus_infinity", "limit"],
)
def test_0013_refuses_an_amount_that_does_not_fit_on_postgresql(
    postgres_engine, bad
):
    schema = f"{SCHEMA}_bad"
    with postgres_engine.connect() as connection:
        _scratch(connection, schema)
        try:
            _at_0012(connection)
            _insert(connection, 1, (10.5, None, None, None, None))
            _insert(connection, 2, (1.0, None, None, None, None))
            _insert(connection, 3, (None, None, None, None, 2.0))
            connection.execute(
                text(
                    f"UPDATE financial_metrics SET total_equity = {bad} "
                    "WHERE id = 3"
                )
            )
            connection.execute(
                text(
                    f"UPDATE financial_metrics SET net_income = {bad} "
                    "WHERE id = 2"
                )
            )
            connection.commit()
            before = connection.execute(
                text(
                    "SELECT id, revenue::text, net_income::text, "
                    "total_equity::text FROM financial_metrics ORDER BY id"
                )
            ).all()

            with pytest.raises(RuntimeError) as error:
                upgrade_to(connection, "0013")
            connection.rollback()

            assert (
                type(error.value).__name__ == "OversizedStatementAmountError"
            )
            assert "financial_metrics ids 2, 3 have" in str(error.value)
            assert _version(connection) == "0012"
            assert "NUMERIC" not in _types(connection)["revenue"]
            after = connection.execute(
                text(
                    "SELECT id, revenue::text, net_income::text, "
                    "total_equity::text FROM financial_metrics ORDER BY id"
                )
            ).all()
            assert after == before
        finally:
            _drop(connection, schema)
