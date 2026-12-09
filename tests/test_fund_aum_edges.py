"""Edges of the exact AUM found in the QA and security review of #167.

The migration boundaries and rounding, the exact text on the page, the
repository checks on the seed path, and a stored cell that is not a
decimal.
"""

from decimal import Decimal

import pytest
from sqlalchemy import text

import app.instrument_score as instrument_score
from app.core.database import create_db_engine
from app.models.company import CompanyCreate
from app.repositories.company_repository import CompanyRepository
from app.repositories.fund_attributes_repository import (
    FundAttributesRepository,
)
from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    upgrade_to,
)
from tests.test_instrument_score import ON
from tests.ui_html import plain


def _version(connection):
    return connection.execute(
        text("SELECT version_num FROM alembic_version")
    ).scalar()


def _legacy_db(tmp_path, amounts):
    """A SQLite database at 0011 with one float AUM row per amount."""
    engine = create_db_engine(f"sqlite:///{tmp_path / 'qa.db'}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
    with engine.connect() as connection:
        upgrade_to(connection, "0011")
        connection.commit()
        for index, amount in enumerate(amounts, start=1):
            connection.execute(
                text(
                    "INSERT INTO companies"
                    " (id, name, ticker, instrument_type)"
                    " VALUES (:id, 'Fund', :ticker, 'ETF')"
                ),
                {"id": index, "ticker": f"Q{index}"},
            )
            connection.execute(
                text(
                    "INSERT INTO fund_attributes (id, company_id, aum) "
                    "VALUES (:id, :id, :aum)"
                ),
                {"id": index, "aum": amount},
            )
        connection.commit()
    return engine


def test_legacy_aum_of_exactly_1e16_aborts_sqlite(tmp_path):
    """1e16 is the smallest float that does not fit Numeric(24, 8)."""
    engine = _legacy_db(tmp_path, [1e16])
    try:
        with pytest.raises(RuntimeError) as error:
            with engine.connect() as connection:
                upgrade_to(connection, "0012")
        assert type(error.value).__name__ == "OversizedAumError"
        assert "fund_attributes ids 1 have" in str(error.value)
        with engine.connect() as connection:
            assert _version(connection) == "0011"
    finally:
        engine.dispose()


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (0.123456785, "0.12345678"),
        (0.123456775, "0.12345678"),
        (0.123456795, "0.12345680"),
    ],
)
def test_sqlite_upgrade_rounds_the_ninth_place_half_even(
    tmp_path, raw, expected
):
    """The module docstring says the SQLite path quantizes half-even."""
    engine = _legacy_db(tmp_path, [raw])
    try:
        with engine.connect() as connection:
            upgrade_to(connection, "0012")
            connection.commit()
            stored = connection.execute(
                text("SELECT aum FROM fund_attributes WHERE id = 1")
            ).scalar()
        assert stored == expected
    finally:
        engine.dispose()


async def _fund(client, ticker, aum):
    created = await client.post(
        "/api/v1/companies/",
        json={
            "name": "Fund",
            "ticker": ticker,
            "instrument_type": "ETF",
            "currency": "EUR",
        },
    )
    assert created.status_code == 201, created.text
    company_id = created.json()["id"]
    attributes = await client.post(
        f"/api/v1/instruments/{company_id}/fund-attributes",
        json={
            "aum": aum,
            "aum_currency": "EUR",
            "aum_as_of": ON.isoformat(),
            "as_of": ON.isoformat(),
        },
    )
    assert attributes.status_code == 201, attributes.text
    return company_id, attributes.json()


@pytest.mark.asyncio
async def test_score_section_prints_the_exact_aum(client, monkeypatch):
    """A float would print ...123,4568 for this amount."""
    monkeypatch.setattr(instrument_score, "utc_today", lambda: ON)
    company_id, _ = await _fund(client, "QSCORE", "1234567890123.4567")
    page = await client.get(f"/ui/instruments/{company_id}")
    assert page.status_code == 200
    html = plain(page.text)
    start = html.index('<section class="score"')
    end = html.index("</section>", start)
    section = html[start:end]
    assert "1 234 567 890 123,4567 EUR" in section
    assert "123,4568" not in section


@pytest.mark.asyncio
async def test_detail_page_prints_the_exact_aum(client):
    """The fund block, not the score section."""
    company_id, _ = await _fund(client, "QDETAIL", "1234567890123.4567")
    page = await client.get(f"/ui/instruments/{company_id}")
    assert page.status_code == 200
    html = plain(page.text)
    start = html.index('data-field="fund-aum"')
    end = html.index("</dd>", start)
    cell = html[start:end]
    assert "1 234 567 890 123,4567" in cell


@pytest.mark.asyncio
async def test_zero_aum_round_trips_as_zero(client):
    """JSON, the SQLite cell, and the edit form all keep zero."""
    company_id, body = await _fund(client, "QZERO", 0)
    assert body["aum"] == "0.00000000"
    session = client.app.state.testing_session_local()
    try:
        stored = session.execute(
            text("SELECT aum FROM fund_attributes WHERE company_id = :id"),
            {"id": company_id},
        ).scalar()
    finally:
        session.close()
    assert stored == "0.00000000"
    edit = await client.get(f"/ui/companies/{company_id}/fund-attributes/edit")
    assert edit.status_code == 200
    assert 'name="aum"' in edit.text
    assert 'value="0"' in edit.text


@pytest.mark.asyncio
async def test_edit_form_does_not_show_the_unreadable_sentinel(client):
    """A stored cell that is not a decimal is missing data on the form too."""
    company_id, body = await _fund(client, "QBAD", "10")
    session = client.app.state.testing_session_local()
    try:
        session.execute(
            text("UPDATE fund_attributes SET aum = :aum WHERE id = :id"),
            {"aum": "1e+308", "id": body["id"]},
        )
        session.commit()
    finally:
        session.close()
    edit = await client.get(f"/ui/companies/{company_id}/fund-attributes/edit")
    assert edit.status_code == 200
    assert "UnreadableAum" not in edit.text


@pytest.mark.asyncio
async def test_edit_form_rounds_a_stored_tiny_exponent(client):
    """``1e-50000000`` rounds to zero. Printed in full it is 50 MB."""
    company_id, body = await _fund(client, "QTINY", "10")
    session = client.app.state.testing_session_local()
    try:
        session.execute(
            text("UPDATE fund_attributes SET aum = :aum WHERE id = :id"),
            {"aum": "1e-50000000", "id": body["id"]},
        )
        session.commit()
    finally:
        session.close()
    edit = await client.get(f"/ui/companies/{company_id}/fund-attributes/edit")
    assert edit.status_code == 200
    assert len(edit.text) < 100_000
    assert 'value="0"' in edit.text


@pytest.mark.asyncio
@pytest.mark.parametrize("aum", ["١٢٣", "１２３"])
async def test_api_rejects_non_ascii_digits(client, aum):
    """master answered 422 (Pydantic float). TER still answers 422."""
    created = await client.post(
        "/api/v1/companies/",
        json={
            "name": "Fund",
            "ticker": f"QU{ord(aum[0]) % 97}",
            "instrument_type": "ETF",
        },
    )
    company_id = created.json()["id"]
    response = await client.post(
        f"/api/v1/instruments/{company_id}/fund-attributes",
        json={
            "aum": aum,
            "aum_currency": "EUR",
            "aum_as_of": "2026-09-30",
            "as_of": "2026-09-30",
        },
    )
    assert response.status_code == 422, response.text


@pytest.mark.asyncio
async def test_api_rejects_an_aum_with_digit_separators(client):
    created = await client.post(
        "/api/v1/companies/",
        json={"name": "Fund", "ticker": "QUSEP", "instrument_type": "ETF"},
    )
    company_id = created.json()["id"]
    response = await client.post(
        f"/api/v1/instruments/{company_id}/fund-attributes",
        json={
            "aum": "1_000",
            "aum_currency": "EUR",
            "aum_as_of": "2026-09-30",
            "as_of": "2026-09-30",
        },
    )
    assert response.status_code == 422, response.text
    assert response.json()["detail"][0]["loc"] == ["body", "aum"]


def _repo_fund(tmp_path):
    from sqlalchemy.orm import sessionmaker

    from app.core.database import Base

    engine = create_db_engine(f"sqlite:///{tmp_path / 'repo.db'}")
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, autoflush=False, autocommit=False)()
    fund = CompanyRepository(session).create(
        CompanyCreate(name="Fund", ticker="QREPO", instrument_type="ETF")
    )
    return engine, session, fund


@pytest.mark.parametrize(
    ("bad", "message"),
    [
        (Decimal("-1"), "aum must not be negative"),
        ("-0.5", "aum must not be negative"),
        (True, "aum must be a number"),
        ("abc", "aum must be a number"),
        (object(), "aum must be a number"),
        ("١٢٣", "aum must be a number"),
        ("1_000", "aum must be a number"),
    ],
    ids=[
        "negative-decimal",
        "negative-text",
        "bool",
        "junk-text",
        "object",
        "non-ascii-digits",
        "digit-separators",
    ],
)
def test_repository_rejects_each_bad_aum(tmp_path, bad, message):
    """The seed path calls the repository with a raw dict, no model."""
    engine, session, fund = _repo_fund(tmp_path)
    try:
        with pytest.raises(ValueError, match=message):
            FundAttributesRepository(session).create(
                fund.id,
                {
                    "aum": bad,
                    "aum_currency": "EUR",
                    "aum_as_of": "2026-09-30",
                    "as_of": "2026-09-30",
                },
            )
    finally:
        session.close()
        engine.dispose()


def test_legacy_junk_text_aborts_sqlite(tmp_path):
    """A REAL column can still hold text SQLite could not convert."""
    engine = _legacy_db(tmp_path, [10.5, "abc", b"\x01"])
    try:
        with pytest.raises(RuntimeError) as error:
            with engine.connect() as connection:
                upgrade_to(connection, "0012")
        assert type(error.value).__name__ == "OversizedAumError"
        assert "fund_attributes ids 2, 3 have" in str(error.value)
        with engine.connect() as connection:
            assert _version(connection) == "0011"
    finally:
        engine.dispose()


def test_downgrade_keeps_the_nearest_float(tmp_path):
    """Downgrade is lossy by design. It still keeps the nearest float."""
    from tests.company_migration import downgrade_to

    engine = _legacy_db(tmp_path, [1.0])
    try:
        with engine.connect() as connection:
            upgrade_to(connection, "0012")
            connection.commit()
            connection.execute(
                text(
                    "UPDATE fund_attributes"
                    " SET aum = '1234567890123.45670000' WHERE id = 1"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO companies"
                    " (id, name, ticker, instrument_type) VALUES"
                    " (2, 'Fund', 'Q2', 'ETF'), (3, 'Fund', 'Q3', 'ETF')"
                )
            )
            connection.execute(
                text(
                    "INSERT INTO fund_attributes (id, company_id, aum) VALUES "
                    "(2, 2, '0.12345678'), (3, 3, NULL)"
                )
            )
            connection.commit()
            downgrade_to(connection, "0011")
            connection.commit()
            rows = dict(
                connection.execute(
                    text("SELECT id, aum FROM fund_attributes ORDER BY id")
                ).all()
            )
            types = dict(
                connection.execute(
                    text("SELECT id, typeof(aum) FROM fund_attributes")
                ).all()
            )
        assert rows == {1: 1234567890123.4567, 2: 0.12345678, 3: None}
        assert types == {1: "real", 2: "real", 3: "null"}
    finally:
        engine.dispose()


async def _post_aum(client, ticker, aum):
    created = await client.post(
        "/api/v1/companies/",
        json={"name": "Fund", "ticker": ticker, "instrument_type": "ETF"},
    )
    company_id = created.json()["id"]
    return await client.post(
        f"/api/v1/instruments/{company_id}/fund-attributes",
        json={
            "aum": aum,
            "aum_currency": "EUR",
            "aum_as_of": "2026-09-30",
            "as_of": "2026-09-30",
        },
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "aum",
    [
        "1000000000000000.000000004",
        "9999999999999999.999999999",
        "1e16",
        1e20,
        10**20,
        "1e30",
    ],
    ids=[
        "text-rounds-down-to-1e15",
        "text-rounds-to-1e16",
        "text-1e16",
        "float-1e20",
        "int-1e20",
        "text-1e30",
    ],
)
async def test_api_names_the_cap_for_any_finite_amount_above_it(client, aum):
    """Above 1e20 quantizing to 8 places overflows the 28-digit context.

    Just below 1e16, a ninth decimal rounds up to 1e16, which does not
    fit Numeric(24, 8). The answer is still the cap in both cases, not
    "not a finite decimal" or the column type. An amount above 1e15 that
    would round down to it is above the cap too.
    """
    response = await _post_aum(client, f"QCAP{len(str(aum))}", aum)
    assert response.status_code == 422, response.text
    assert "aum must not be greater than 1e15" in response.text
    assert "finite" not in response.text


@pytest.mark.asyncio
async def test_api_refuses_a_boolean_aum(client):
    """``True`` is an ``int``; without the check it is stored as 1."""
    response = await _post_aum(client, "QBOOL", True)
    assert response.status_code == 422, response.text


@pytest.mark.parametrize(
    "bad",
    [
        Decimal("1000000000000000.000000004"),
        Decimal("9999999999999999.999999999"),
        Decimal("1e20"),
        "1e30",
    ],
    ids=[
        "decimal-rounds-down-to-1e15",
        "decimal-rounds-to-1e16",
        "decimal-1e20",
        "text-1e30",
    ],
)
def test_repository_names_the_cap_for_any_finite_amount_above_it(
    tmp_path, bad
):
    engine, session, fund = _repo_fund(tmp_path)
    try:
        with pytest.raises(ValueError, match="greater than 1e15"):
            FundAttributesRepository(session).create(
                fund.id,
                {
                    "aum": bad,
                    "aum_currency": "EUR",
                    "aum_as_of": "2026-09-30",
                    "as_of": "2026-09-30",
                },
            )
    finally:
        session.close()
        engine.dispose()


@pytest.mark.parametrize("value", ["abc", Decimal("1e16")])
def test_the_aum_column_refuses_a_value_it_cannot_store(value):
    from sqlalchemy.dialects import sqlite

    from app.models.aum_amount import AumAmount

    with pytest.raises(ValueError, match="aum is not a finite decimal"):
        AumAmount().process_bind_param(value, sqlite.dialect())


def test_the_aum_column_binds_its_largest_amount():
    from sqlalchemy.dialects import sqlite

    from app.models.aum_amount import AumAmount

    largest = Decimal("9999999999999999.99999999")

    assert AumAmount().process_bind_param(largest, sqlite.dialect()) == (
        "9999999999999999.99999999"
    )


@pytest.mark.parametrize(
    "cell",
    ["1_000", "\u0661\u0662", "\xa012", " 12", "12\n"],
    ids=["separator", "arabic_indic", "no_break_space", "lead", "trail"],
)
def test_the_aum_column_reads_a_cell_that_is_not_plain_as_unreadable(cell):
    from sqlalchemy.dialects import sqlite

    from app.models.aum_amount import AumAmount, UnreadableAum

    value = AumAmount().process_result_value(cell, sqlite.dialect())

    assert isinstance(value, UnreadableAum)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "cell",
    ["1_000", "\u0661\u0662", "\xa012"],
    ids=["separator", "arabic_indic", "no_break_space"],
)
async def test_api_returns_null_for_a_stored_aum_that_is_not_plain(
    client, cell
):
    company_id, body = await _fund(client, "QPLN", "10")
    session = client.app.state.testing_session_local()
    try:
        session.execute(
            text("UPDATE fund_attributes SET aum = :aum WHERE id = :id"),
            {"aum": cell, "id": body["id"]},
        )
        session.commit()
    finally:
        session.close()

    response = await client.get(
        f"/api/v1/instruments/{company_id}/fund-attributes"
    )

    assert response.status_code == 200, response.text
    assert response.json()["aum"] is None
