"""A fund's AUM is an exact decimal, on the way in and the way out.

A float cannot hold ``0.1`` or ``1234567890123.45``. The API returns
the same fixed-point string a price uses: 8 digits after the decimal
point, never a JSON number. SQLite runs this file. PostgreSQL runs
the same round trip in
``tests/integration/test_postgres_fund_aum_decimal.py``.
"""

from decimal import Decimal

import pytest
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, create_db_engine
from app.models.company import CompanyCreate
from app.models.fund_attributes import AUM_MAX
from app.repositories.company_repository import CompanyRepository
from app.repositories.fund_attributes_repository import (
    FundAttributesRepository,
)

# 16 digits before the point and 8 after. Numeric(20, 8) stops at
# 1e12, below the AUM cap of 1e15.
_AUM_TEXT = "1234567890123.45"
_AUM_JSON = "1234567890123.45000000"
_TENTH_JSON = "0.10000000"
_CAP_JSON = "1000000000000000.00000000"


def _body(**overrides):
    payload = {
        "issuer": "Demo Issuer",
        "ter": 0.0022,
        "aum": _AUM_TEXT,
        "aum_currency": "EUR",
        "aum_as_of": "2026-09-30",
        "as_of": "2026-09-30",
    }
    payload.update(overrides)
    return payload


async def _fund(client):
    created = await client.post(
        "/api/v1/companies/",
        json={"name": "Fund", "ticker": "AUMX", "instrument_type": "ETF"},
    )
    assert created.status_code == 201
    return created.json()["id"]


@pytest.mark.asyncio
async def test_api_returns_an_aum_a_float_cannot_hold(client):
    """POST a decimal string and read the same amount back.

    The response is the 8-place string, on create and on GET. A JSON
    number ``0.1`` is accepted and stored as that same tenth, not as
    the binary expansion. ``1e15`` is the cap and is exact.
    """
    assert isinstance(AUM_MAX, Decimal)
    assert AUM_MAX == Decimal("1e15")
    company_id = await _fund(client)
    url = f"/api/v1/instruments/{company_id}/fund-attributes"

    created = await client.post(url, json=_body())
    assert created.status_code == 201, created.text
    assert created.json()["aum"] == _AUM_JSON
    assert Decimal(created.json()["aum"]) == Decimal(_AUM_TEXT)
    assert type(created.json()["aum"]) is str

    again = await client.get(url)
    assert again.status_code == 200
    assert again.json()["aum"] == _AUM_JSON

    detail = await client.get(f"/api/v1/instruments/{company_id}")
    assert detail.json()["fund_attributes"]["aum"] == _AUM_JSON

    tenth = await client.put(url, json=_body(aum=0.1))
    assert tenth.status_code == 200, tenth.text
    assert tenth.json()["aum"] == _TENTH_JSON
    assert Decimal(tenth.json()["aum"]) == Decimal("0.1")

    cap = await client.put(url, json=_body(aum="1000000000000000"))
    assert cap.status_code == 200, cap.text
    assert cap.json()["aum"] == _CAP_JSON


@pytest.mark.asyncio
async def test_sqlite_stores_the_eight_place_text(client):
    """The cell is the 8-place string, not a shortened ``normalize()``.

    The ORM reads the text back as a ``Decimal``, so this check uses
    SQL and sees the bytes SQLite stored.
    """
    company_id = await _fund(client)
    url = f"/api/v1/instruments/{company_id}/fund-attributes"
    created = await client.post(url, json=_body(aum="0.1"))
    assert created.status_code == 201, created.text
    session = client.app.state.testing_session_local()
    try:
        stored = session.execute(
            text("SELECT aum FROM fund_attributes WHERE company_id = :id"),
            {"id": company_id},
        ).scalar()
    finally:
        session.close()
    assert stored == "0.10000000"
    assert type(stored) is str


def test_non_finite_aum_is_not_reported_as_negative():
    """NaN and infinity are not negative amounts."""
    engine = create_db_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, autoflush=False, autocommit=False)()
    try:
        fund = CompanyRepository(session).create(
            CompanyCreate(
                name="Fund",
                ticker="FIN",
                instrument_type="ETF",
                currency="EUR",
            )
        )
        repo = FundAttributesRepository(session)
        payload = {
            "aum_currency": "EUR",
            "aum_as_of": "2026-09-30",
            "as_of": "2026-09-30",
        }
        for bad in (float("nan"), float("inf"), float("-inf"), Decimal("NaN")):
            with pytest.raises(
                ValueError, match="aum must be finite"
            ) as error:
                repo.create(fund.id, {**payload, "aum": bad})
            assert "negative" not in str(error.value)
    finally:
        session.close()
        engine.dispose()
