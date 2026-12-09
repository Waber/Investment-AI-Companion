"""Revenue, net income, assets, liabilities, and equity are exact decimals."""

from decimal import Decimal

import pytest
from sqlalchemy import text

from app.models.database_models import FinancialMetricsDB
from app.models.financial_metrics import STATEMENT_AMOUNT_MAX, FinancialMetrics
from app.models.statement_amount import (
    StatementAmount,
    UnreadableStatementAmount,
    statement_amount_to_json,
)

METRICS = "/api/v1/financial-metrics/"
_WIDE = "123456789012345678.12345678"
_ORIGIN = {"origin": "http://127.0.0.1"}


async def _company(client):
    created = await client.post(
        "/api/v1/companies/",
        json={"name": "Exact Co", "ticker": "EXACT", "currency": "IDR"},
    )
    assert created.status_code == 201
    return created.json()["id"]


async def _metrics(client, company_id, **amounts):
    created = await client.post(
        METRICS,
        json={
            "company_id": company_id,
            "period_end": "2025-12-31T00:00:00Z",
            "period_type": "annual",
            **amounts,
        },
    )
    assert created.status_code == 201, created.text
    return created.json()


def _stored_cell(client, metrics_id, column):
    with client.app.state.testing_session_local() as db:
        return db.execute(
            text(f"SELECT {column} FROM financial_metrics WHERE id = :id"),
            {"id": metrics_id},
        ).scalar()


@pytest.mark.asyncio
async def test_api_returns_an_amount_a_float_cannot_hold(client):
    company_id = await _company(client)

    created = await _metrics(
        client,
        company_id,
        revenue=_WIDE,
        net_income=-0.1,
        total_assets=1000000,
        total_liabilities="1e18",
        total_equity="-0",
        roe=0.25,
    )

    assert created["revenue"] == _WIDE
    assert created["net_income"] == "-0.10000000"
    assert created["total_assets"] == "1000000.00000000"
    assert created["total_liabilities"] == "1000000000000000000.00000000"
    assert created["total_equity"] == "0.00000000"
    assert created["roe"] == 0.25
    again = await client.get(f"{METRICS}{created['id']}")
    assert again.json() == created
    listed = await client.get(f"{METRICS}company/{company_id}")
    assert listed.json() == [created]
    assert _stored_cell(client, created["id"], "revenue") == _WIDE
    with client.app.state.testing_session_local() as db:
        row = db.get(FinancialMetricsDB, created["id"])
        assert row.revenue == Decimal(_WIDE)
        assert isinstance(row.net_income, Decimal)
        assert row.total_equity == 0
        assert not row.total_equity.is_signed()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "value",
    [
        "1000000000000000000.00000001",
        "1000000000000000000.0000000001",
        "-1e19",
        True,
        "١٢",
        "abc",
        "1e400",
    ],
    ids=[
        "above_cap",
        "twenty_nine_digits",
        "below_cap",
        "boolean",
        "non_ascii",
        "text",
        "huge",
    ],
)
async def test_api_refuses_an_amount_it_cannot_store(client, value):
    company_id = await _company(client)

    response = await client.post(
        METRICS,
        json={
            "company_id": company_id,
            "period_end": "2025-12-31T00:00:00Z",
            "period_type": "annual",
            "revenue": value,
        },
    )

    assert response.status_code == 422, response.text
    assert response.json()["detail"][0]["loc"] == ["body", "revenue"]
    with client.app.state.testing_session_local() as db:
        assert db.query(FinancialMetricsDB).count() == 0


@pytest.mark.asyncio
async def test_api_update_keeps_the_exact_amount(client):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="1")

    updated = await client.put(
        f"{METRICS}{created['id']}", json={"total_equity": _WIDE}
    )

    assert updated.status_code == 200, updated.text
    assert updated.json()["total_equity"] == _WIDE
    assert updated.json()["revenue"] == "1.00000000"


@pytest.mark.asyncio
async def test_an_unreadable_stored_amount_is_missing_not_500(client):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="10")
    with client.app.state.testing_session_local() as db:
        db.execute(
            text(
                "UPDATE financial_metrics SET revenue = 'abc', "
                "net_income = '1e999', total_assets = :separator, "
                "total_liabilities = :digits, total_equity = :space "
                "WHERE id = :id"
            ),
            {
                "id": created["id"],
                "separator": "1_000",
                "digits": "\u0661\u0662",
                "space": "\xa012",
            },
        )
        db.commit()

    response = await client.get(f"{METRICS}{created['id']}")

    assert response.status_code == 200, response.text
    assert response.json()["revenue"] is None
    assert response.json()["net_income"] is None
    assert response.json()["total_assets"] is None
    assert response.json()["total_liabilities"] is None
    assert response.json()["total_equity"] is None
    page = await client.get(f"/ui/instruments/{company_id}")
    assert page.status_code == 200
    assert "Unreadable" not in page.text
    edit = await client.get(
        f"/ui/companies/{company_id}/metrics/{created['id']}/edit"
    )
    assert edit.status_code == 200
    assert "Unreadable" not in edit.text


@pytest.mark.asyncio
async def test_ui_shows_and_edits_the_exact_amount(client):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue=_WIDE, roe=0.5)

    page = await client.get(f"/ui/instruments/{company_id}")
    edit = await client.get(
        f"/ui/companies/{company_id}/metrics/{created['id']}/edit"
    )

    cell = page.text.split('data-field="revenue"')[1].split("</td>")[0]
    assert cell.strip().endswith(
        "123\u00a0456\u00a0789\u00a0012\u00a0345\u00a0678,1235 IDR"
    )
    assert f'value="{_WIDE}"' in edit.text
    saved = await client.post(
        f"/ui/companies/{company_id}/metrics/{created['id']}/edit",
        data={
            "period_end": "2025-12-31T00:00:00",
            "revenue": _WIDE,
            "net_income": "-2.5",
            "roe": "0.5",
        },
        headers=_ORIGIN,
    )
    assert saved.status_code == 303, saved.text
    assert _stored_cell(client, created["id"], "revenue") == _WIDE
    assert _stored_cell(client, created["id"], "net_income") == "-2.50000000"


def test_the_read_model_does_not_apply_the_write_cap():
    row = {
        "id": 1,
        "company_id": 1,
        "period_end": "2025-12-31T00:00:00Z",
        "period_type": "annual",
        "revenue": Decimal("99999999999999999999.99999999"),
        "net_income": UnreadableStatementAmount(),
    }

    model = FinancialMetrics.model_validate(row)

    assert model.revenue > STATEMENT_AMOUNT_MAX
    assert model.net_income is None
    assert model.model_dump(mode="json")["revenue"] == (
        "99999999999999999999.99999999"
    )


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0.1, "0.10000000"),
        (Decimal("-0"), "0.00000000"),
        (12, "12.00000000"),
        (Decimal("1e-50"), "0.00000000"),
        (Decimal("-1e-9"), "0.00000000"),
        (Decimal("0.000000025"), "0.00000002"),
        (1.000000015, "1.00000002"),
    ],
)
def test_the_sqlite_column_stores_the_canonical_text(value, expected):
    from sqlalchemy.dialects import sqlite

    assert StatementAmount().process_bind_param(value, sqlite.dialect()) == (
        expected
    )


@pytest.mark.parametrize("value", ["1e20", True, "nan", Decimal("Infinity")])
def test_the_column_refuses_what_it_cannot_store(value):
    from sqlalchemy.dialects import postgresql

    with pytest.raises(ValueError, match="amount is not a finite decimal"):
        StatementAmount().process_bind_param(value, postgresql.dialect())


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        ("12.5", Decimal("12.50000000")),
        (Decimal("7"), Decimal("7.00000000")),
        (None, None),
    ],
)
def test_the_column_reads_a_cell_as_a_decimal(cell, expected):
    from sqlalchemy.dialects import sqlite

    assert StatementAmount().process_result_value(cell, sqlite.dialect()) == (
        expected
    )


@pytest.mark.parametrize(
    "cell",
    ["-0", "-0.00000000", "-0.000000001", Decimal("-0E-8"), -0.0],
    ids=["minus_zero", "minus_zero_places", "rounds_to_zero", "pg", "float"],
)
def test_the_column_reads_negative_zero_as_zero(cell):
    from sqlalchemy.dialects import postgresql, sqlite

    for dialect in (sqlite.dialect(), postgresql.dialect()):
        value = StatementAmount().process_result_value(cell, dialect)

        assert value == 0
        assert not value.is_signed()
        assert format(value, "f") == "0"


_NOT_PLAIN = ["1_000", "\u0661\u0662", "\xa012", " 12", "12\n"]
_NOT_PLAIN_IDS = [
    "separator",
    "arabic_indic",
    "no_break_space",
    "lead",
    "trail",
]


@pytest.mark.parametrize(
    "cell",
    ["abc", "1e20", "NaN", *_NOT_PLAIN],
    ids=["abc", "1e20", "nan", *_NOT_PLAIN_IDS],
)
def test_the_column_reads_a_bad_cell_as_unreadable(cell):
    from sqlalchemy.dialects import sqlite

    value = StatementAmount().process_result_value(cell, sqlite.dialect())

    assert isinstance(value, UnreadableStatementAmount)
    assert repr(value) == "UnreadableStatementAmount()"


def test_statement_amount_json_is_fixed_point():
    assert statement_amount_to_json(Decimal("1E-8")) == "0.00000001"
    assert statement_amount_to_json(Decimal("5E+3")) == "5000.00000000"


def test_postgresql_gets_the_exact_numeric():
    from sqlalchemy.dialects import postgresql

    dialect = postgresql.dialect()
    column = StatementAmount()

    assert column.process_bind_param(Decimal("1.5"), dialect) == Decimal(
        "1.50000000"
    )
    assert str(column.load_dialect_impl(dialect)) == "NUMERIC(28, 8)"
