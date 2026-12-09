"""Statement amounts a caller sends: the cap, overflow, and the spelling."""

from decimal import Decimal

import pytest
from sqlalchemy import text

from app.models.database_models import FinancialMetricsDB
from app.models.financial_metrics import FinancialMetricsWrite

METRICS = "/api/v1/financial-metrics/"
_ORIGIN = {"origin": "http://127.0.0.1"}
_OVERFLOW = ["1e999999999", "-1E+425000000", "9" * 2_000_000]
_OVERFLOW_IDS = ["huge_exponent", "minus_huge_exponent", "two_million_digits"]
# Starlette refuses a form field above 1024 KB with HTTP 400 before the
# form is read. One million digits still overflows ``abs``.
_FORM_OVERFLOW = [*_OVERFLOW[:2], "9" * 1_000_000]
_FORM_OVERFLOW_IDS = [*_OVERFLOW_IDS[:2], "one_million_digits"]
_CAP_PL = "Podaj kwotę od -1e18 do 1e18 albo zostaw pole puste."
_CAP_EN = "Enter an amount from -1e18 to 1e18, or leave the field empty."


async def _company(client):
    created = await client.post(
        "/api/v1/companies/",
        json={"name": "Input Co", "ticker": "INPUT", "currency": "USD"},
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


def _count(client):
    with client.app.state.testing_session_local() as db:
        return db.query(FinancialMetricsDB).count()


def _row(client, metrics_id):
    with client.app.state.testing_session_local() as db:
        return tuple(
            db.execute(
                text(
                    "SELECT revenue, net_income, total_equity, updated_at "
                    "FROM financial_metrics WHERE id = :id"
                ),
                {"id": metrics_id},
            ).one()
        )


async def _ui_create(client, company_id, revenue):
    return await client.post(
        f"/ui/companies/{company_id}/metrics",
        data={
            "period_end": "2024-06-30T00:00:00",
            "period_type": "quarterly",
            "revenue": revenue,
        },
        headers=_ORIGIN,
    )


async def _ui_edit(client, company_id, metrics_id, revenue):
    return await client.post(
        f"/ui/companies/{company_id}/metrics/{metrics_id}/edit",
        data={"period_end": "2025-12-31T00:00:00", "revenue": revenue},
        headers=_ORIGIN,
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("value", _OVERFLOW, ids=_OVERFLOW_IDS)
async def test_api_create_refuses_an_overflowing_amount(client, value):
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

    assert response.status_code == 422, response.text[:500]
    detail = response.json()["detail"][0]
    assert detail["loc"] == ["body", "revenue"]
    assert "amount must be from -1e18 to 1e18" in detail["msg"]
    assert _count(client) == 0


@pytest.mark.asyncio
@pytest.mark.parametrize("value", _OVERFLOW, ids=_OVERFLOW_IDS)
async def test_api_update_refuses_an_overflowing_amount(client, value):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="7")
    before = _row(client, created["id"])

    response = await client.put(
        f"{METRICS}{created['id']}", json={"net_income": value}
    )

    assert response.status_code == 422, response.text[:500]
    assert response.json()["detail"][0]["loc"] == ["body", "net_income"]
    assert _row(client, created["id"]) == before


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "value",
    [
        "1000000000000000000.00000001",
        "1000000000000000000.0000000001",
        "-2e18",
    ],
    ids=["just_above_cap", "twenty_nine_digits", "below_minus_cap"],
)
async def test_api_update_refuses_an_amount_above_the_cap(client, value):
    company_id = await _company(client)
    created = await _metrics(client, company_id, total_equity="5")
    before = _row(client, created["id"])

    response = await client.put(
        f"{METRICS}{created['id']}", json={"total_equity": value}
    )

    assert response.status_code == 422, response.text
    detail = response.json()["detail"][0]
    assert detail["loc"] == ["body", "total_equity"]
    assert "amount must be from -1e18 to 1e18" in detail["msg"]
    assert _row(client, created["id"]) == before


@pytest.mark.asyncio
@pytest.mark.parametrize("value", _FORM_OVERFLOW, ids=_FORM_OVERFLOW_IDS)
async def test_ui_create_refuses_an_overflowing_amount(client, value):
    company_id = await _company(client)

    response = await _ui_create(client, company_id, value)

    assert response.status_code == 422
    assert "text/html" in response.headers["content-type"]
    assert _CAP_PL in response.text
    assert _count(client) == 0


@pytest.mark.asyncio
@pytest.mark.parametrize("value", _FORM_OVERFLOW, ids=_FORM_OVERFLOW_IDS)
async def test_ui_edit_refuses_an_overflowing_amount(client, value):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="7")
    before = _row(client, created["id"])

    response = await _ui_edit(client, company_id, created["id"], value)

    assert response.status_code == 422
    assert _CAP_PL in response.text
    assert _row(client, created["id"]) == before


@pytest.mark.asyncio
async def test_ui_refuses_a_form_field_above_the_starlette_limit(client):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="7")
    before = _row(client, created["id"])

    posted = await _ui_create(client, company_id, _OVERFLOW[2])
    edited = await _ui_edit(client, company_id, created["id"], _OVERFLOW[2])

    assert posted.status_code == 400
    assert edited.status_code == 400
    assert _count(client) == 1
    assert _row(client, created["id"]) == before


@pytest.mark.asyncio
@pytest.mark.parametrize("language", ["pl", "en"])
async def test_ui_edit_names_the_cap_for_an_amount_above_it(client, language):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="7")
    before = _row(client, created["id"])
    client.cookies.set("ui_lang", language)

    response = await _ui_edit(client, company_id, created["id"], "2e18")

    assert response.status_code == 422
    assert (_CAP_PL if language == "pl" else _CAP_EN) in response.text
    assert "Podaj skończoną liczbę" not in response.text
    assert "Enter a finite number" not in response.text
    assert _row(client, created["id"]) == before


@pytest.mark.asyncio
async def test_ui_edit_of_a_stored_row_above_the_cap_names_the_cap(client):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="7")
    with client.app.state.testing_session_local() as db:
        db.execute(
            text(
                "UPDATE financial_metrics SET revenue = "
                "'50000000000000000000.00000000' WHERE id = :id"
            ),
            {"id": created["id"]},
        )
        db.commit()

    edit = await client.get(
        f"/ui/companies/{company_id}/metrics/{created['id']}/edit"
    )
    assert 'value="50000000000000000000"' in edit.text
    response = await _ui_edit(
        client, company_id, created["id"], "50000000000000000000"
    )

    assert response.status_code == 422
    assert _CAP_PL in response.text


@pytest.mark.asyncio
@pytest.mark.parametrize("value", ["1_000", "1_0.5", "_1"])
async def test_api_refuses_an_amount_with_an_underscore(client, value):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="7")
    before = _row(client, created["id"])

    posted = await client.post(
        METRICS,
        json={
            "company_id": company_id,
            "period_end": "2024-12-31T00:00:00Z",
            "period_type": "annual",
            "revenue": value,
        },
    )
    put = await client.put(
        f"{METRICS}{created['id']}", json={"revenue": value}
    )

    for response in (posted, put):
        assert response.status_code == 422, response.text
        assert response.json()["detail"][0]["loc"] == ["body", "revenue"]
    assert _count(client) == 1
    assert _row(client, created["id"]) == before


@pytest.mark.asyncio
async def test_ui_refuses_an_amount_with_an_underscore(client):
    company_id = await _company(client)
    created = await _metrics(client, company_id, revenue="7")
    before = _row(client, created["id"])

    posted = await _ui_create(client, company_id, "1_000")
    edited = await _ui_edit(client, company_id, created["id"], "1_000")

    for response in (posted, edited):
        assert response.status_code == 422
        assert "Podaj skończoną liczbę albo zostaw pole puste." in (
            response.text
        )
    assert _count(client) == 1
    assert _row(client, created["id"]) == before


@pytest.mark.asyncio
async def test_api_rounds_a_tie_half_even(client):
    company_id = await _company(client)

    created = await _metrics(client, company_id, revenue="0.000000025")

    assert created["revenue"] == "0.00000002"


def test_an_arithmetic_error_in_the_cap_check_is_a_value_error():
    with pytest.raises(ValueError, match="amount must be from -1e18 to 1e18"):
        FinancialMetricsWrite._amount_fits(Decimal("sNaN"))
