"""The score section on the instrument page (#35, UI part).

The page builds the score from the same functions as
``GET /api/v1/instruments/{id}/score``. It does not call the API over
HTTP. The tests read the HTML: the total, the coverage, the weight-set
version, and one row per component and per stored figure. The sum of
the contributions shown is the total shown, so a reader can redo it.
"""

import json
import re
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path

import pytest

import app.api.scores as scores_api
from app.models.company import CompanyCreate
from app.models.database_models import (
    RECORD_SOURCE_DEMO,
    FinancialMetricsDB,
    ScoreWeightsDB,
)
from app.models.price_bar import PriceBarCreate
from app.repositories.company_repository import CompanyRepository
from app.repositories.fund_attributes_repository import (
    FundAttributesRepository,
)
from app.repositories.price_bar_repository import PriceBarRepository
from app.ui import score_view
from tests.test_instrument_score import ON, STATEMENT_FRESH, STATEMENT_STALE
from tests.ui_html import plain

_ENGLISH = "en"
# Advice words that must never appear in the score section, in either
# language. ``kup`` and ``hold`` are whole words, so "kupon" and
# "threshold" would not match.
_ADVICE = re.compile(
    r"\b("
    r"buy|sell|hold|strong buy|recommendation|recommend|recommended|"
    r"signal|outperform|underperform|overweight|underweight|"
    r"kupuj|kup|kupić|sprzedaj|sprzedać|trzymaj|"
    r"rekomendacja|rekomendacje|rekomendujemy|rekomenduj|"
    r"sygnał|sygnal|okazja|przeszacowan\w*|niedoszacowan\w*"
    r")\b",
    re.IGNORECASE,
)
# Traffic-light styling: a class or inline style that colours the score
# as good or bad.
_TRAFFIC_LIGHT = re.compile(
    r"(?<![a-z])(red|green|amber|yellow|good|bad|positive|negative|"
    r"danger|success|warning|traffic)(?![a-z])",
    re.IGNORECASE,
)


@pytest.fixture(autouse=True)
def _frozen_score_date(monkeypatch):
    monkeypatch.setattr(score_view, "utc_today", lambda: ON)
    monkeypatch.setattr(scores_api, "utc_today", lambda: ON)


def _session(client):
    return client.app.state.testing_session_local()


def _midnight(day):
    return datetime(day.year, day.month, day.day, tzinfo=timezone.utc)


def _stock(session, ticker, period_end=STATEMENT_FRESH, **fields):
    """A manual stock with one annual row, or none when no fields."""
    company = CompanyRepository(session).create(
        CompanyCreate(
            name=ticker,
            ticker=ticker,
            instrument_type="STOCK",
            currency="EUR",
        )
    )
    if fields:
        session.add(
            FinancialMetricsDB(
                company_id=company.id,
                period_end=_midnight(period_end),
                period_type="annual",
                **fields,
            )
        )
        session.commit()
    return company.id


_HAND = {
    "roe": 0.1,
    "net_margin": 0.2,
    "pe_ratio": 20,
    "pb_ratio": 3,
    "debt_to_equity": 100,
    "current_ratio": 1.25,
    "revenue_growth": 0.05,
}


def _hand_stock(client, ticker="SCORE", **overrides):
    """The stock behind the hand-worked 56.25 total in docs/scoring.md."""
    fields = {**_HAND, **overrides}
    fields = {key: value for key, value in fields.items() if value is not None}
    session = _session(client)
    try:
        return _stock(session, ticker, **fields)
    finally:
        session.close()


def _demo_v2_entry(ticker):
    fixture = json.loads(
        Path("fixtures/demo-v2.json").read_text(encoding="utf-8")
    )
    return next(
        item
        for item in fixture["companies"]
        if item["company"]["ticker"] == ticker
    )


def _demo_fund(client, ticker):
    """A demo-v2 fund with its attribute row and its weekly prices."""
    entry = _demo_v2_entry(ticker)
    session = _session(client)
    try:
        company = CompanyRepository(session).create(
            CompanyCreate(**entry["company"]),
            record_source=RECORD_SOURCE_DEMO,
            is_synthetic=True,
        )
        attributes = dict(entry["attributes"])
        attributes.pop("source", None)
        FundAttributesRepository(session).create(
            company.id,
            attributes,
            record_source=RECORD_SOURCE_DEMO,
            is_synthetic=True,
        )
        PriceBarRepository(session).upsert_many(
            company.id, [PriceBarCreate(**row) for row in entry["prices"]]
        )
        return company.id
    finally:
        session.close()


def _section(html):
    """The score section only. The page disclaimer is outside it."""
    start = html.index('<section class="score"')
    end = html.index("</section>", start)
    stop = end + len("</section>")
    return html[start:stop]


def _text(fragment):
    """Visible text with tags removed and spaces collapsed."""
    without_tags = re.sub(r"<[^>]+>", " ", fragment)
    return " ".join(plain(without_tags).split())


def _field(section, name):
    match = re.search(
        rf'<(?:dd|p|td)[^>]*data-score="{name}"[^>]*>(.*?)</(?:dd|p|td)>',
        section,
        re.DOTALL,
    )
    assert match is not None, name
    return _text(match.group(1))


def _row(section, attribute, name):
    match = re.search(
        rf'<tr[^>]*data-{attribute}="{name}"[^>]*>(.*?)</tr>',
        section,
        re.DOTALL,
    )
    assert match is not None, name
    return match.group(1)


def _cell(row, name):
    match = re.search(
        rf'<td[^>]*data-score="{name}"[^>]*>(.*?)</td>', row, re.DOTALL
    )
    assert match is not None, name
    return _text(match.group(1))


def _number(text, language="pl"):
    """``56,25`` (Polish) or ``56.25`` (English) as a ``Decimal``."""
    cleaned = text.replace("%", "").replace(" ", "").strip()
    if language == "pl":
        cleaned = cleaned.replace(",", ".")
    else:
        cleaned = cleaned.replace(",", "")
    return Decimal(cleaned)


async def _page(client, company_id, language=None):
    """The detail page. ``language`` sets the cookie on the client."""
    if language is None:
        client.cookies.delete("ui_lang")
    else:
        client.cookies.set("ui_lang", language)
    response = await client.get(f"/ui/instruments/{company_id}")
    assert response.status_code == 200
    return response.text


@pytest.mark.asyncio
async def test_stock_section_shows_the_hand_worked_total(client):
    company_id = _hand_stock(client)

    section = _section(await _page(client, company_id))

    assert "Ocena instrumentu" in section
    assert _field(section, "total") == "56,25"
    assert _field(section, "coverage") == "4 z 4 składników"
    assert _field(section, "weight-set") == ("wersja 1, domyślne równe wagi")
    assert _field(section, "scored-on") == "30.09.2026"
    assert _field(section, "oldest") == "31.03.2025"
    assert _field(section, "sum") == "18,75 + 12,50 + 12,50 + 12,50 = 56,25"
    profitability = _row(section, "component", "profitability")
    assert "Rentowność" in _text(profitability)
    assert _cell(profitability, "normalized") == "75,00"
    assert _cell(profitability, "weight") == "1"
    assert _cell(profitability, "share") == "25,00%"
    assert _cell(profitability, "contribution") == "18,75"
    assert _cell(profitability, "as-of") == "31.03.2025"
    assert _cell(profitability, "source") == "wpis ręczny"
    roe = _row(section, "input", "roe")
    assert "ROE" in _text(roe)
    assert _cell(roe, "value") == "0,1"
    assert _cell(roe, "normalized") == "50,00"
    assert _cell(roe, "source") == "wpis ręczny"
    assert _cell(roe, "as-of") == "31.03.2025"
    debt = _row(section, "input", "debt_to_equity")
    assert _cell(debt, "value") == "100"
    assert _cell(debt, "normalized") == "50,00"


@pytest.mark.asyncio
async def test_section_never_shows_the_word_manual(client):
    """A manual row's source id stays off the page, as elsewhere."""
    company_id = _hand_stock(client)

    section = _section(await _page(client, company_id))

    assert "manual" not in section.casefold()


@pytest.mark.asyncio
async def test_total_is_the_sum_of_the_contributions_shown(client):
    """Redo the total by hand from the page: share times score, summed.

    Weights 3, 1 and 1 with growth missing: 75 * 3/5 + 50/5 + 50/5.
    """
    company_id = _hand_stock(client, revenue_growth=None)
    saved = await client.put(
        "/api/v1/score-weights/STOCK",
        json={
            "weights": {
                "profitability": 3,
                "valuation": 1,
                "balance_sheet": 1,
                "growth": 1,
            }
        },
    )
    assert saved.status_code == 200

    section = _section(await _page(client, company_id))

    total = _number(_field(section, "total"))
    assert total == Decimal("65.00")
    contributions = []
    for name in ("profitability", "valuation", "balance_sheet"):
        row = _row(section, "component", name)
        share = _number(_cell(row, "share")) / 100
        normalized = _number(_cell(row, "normalized"))
        contribution = _number(_cell(row, "contribution"))
        assert abs(share * normalized - contribution) <= Decimal("0.01")
        contributions.append(contribution)
    assert sum(contributions) == total
    assert _cell(_row(section, "component", "profitability"), "share") == (
        "60,00%"
    )
    assert _field(section, "weight-set") == "wersja 2"
    assert _field(section, "coverage") == "3 z 4 składników"


@pytest.mark.asyncio
async def test_missing_component_says_no_data_and_left_out(client):
    company_id = _hand_stock(client, revenue_growth=None)

    section = _section(await _page(client, company_id))

    assert _field(section, "total") == "58,33"
    assert _field(section, "coverage") == "3 z 4 składników"
    growth = _row(section, "component", "growth")
    assert _cell(growth, "normalized") == "brak danych"
    assert _cell(growth, "contribution") == "pominięty w wyniku"
    assert _cell(growth, "share") == ""
    assert _cell(growth, "weight") == "1"
    revenue = _row(section, "input", "revenue_growth")
    assert _cell(revenue, "value") == "brak danych"
    assert _cell(revenue, "normalized") == "brak danych"
    assert _cell(_row(section, "component", "valuation"), "share") == (
        "33,33%"
    )
    assert "niepełnym pokryciu" in section


@pytest.mark.asyncio
async def test_stale_figure_shows_its_date_and_the_reason(client):
    session = _session(client)
    try:
        company_id = _stock(
            session, "OLD", period_end=STATEMENT_STALE, roe=0.1
        )
    finally:
        session.close()

    section = _section(await _page(client, company_id))

    roe = _row(section, "input", "roe")
    assert _cell(roe, "value") == "0,1"
    assert _cell(roe, "normalized") == "brak danych: dane nieaktualne"
    assert _cell(roe, "as-of") == "30.03.2025"
    assert "548 dni" in section


@pytest.mark.asyncio
async def test_no_score_is_not_a_zero(client):
    session = _session(client)
    try:
        company_id = _stock(session, "EMPTY")
    finally:
        session.close()

    section = _section(await _page(client, company_id))

    assert _field(section, "total") == (
        "brak oceny Żaden składnik nie ma użytecznych danych. "
        "To nie jest wynik 0."
    )
    assert _field(section, "coverage") == "0 z 4 składników"
    assert _field(section, "oldest") == "brak danych"
    assert 'data-score="sum"' not in section
    for name in ("profitability", "valuation", "balance_sheet", "growth"):
        row = _row(section, "component", name)
        assert _cell(row, "contribution") == "pominięty w wyniku"


@pytest.mark.asyncio
async def test_zero_weight_component_is_shown_but_not_in_the_total(client):
    company_id = _hand_stock(client)
    await client.put(
        "/api/v1/score-weights/STOCK",
        json={
            "weights": {
                "profitability": 0,
                "valuation": 1,
                "balance_sheet": 1,
                "growth": 1,
            }
        },
    )

    section = _section(await _page(client, company_id))

    profitability = _row(section, "component", "profitability")
    assert _cell(profitability, "normalized") == "75,00"
    assert _cell(profitability, "weight") == "0"
    assert _cell(profitability, "contribution") == (
        "waga 0, nie wchodzi do wyniku"
    )
    assert _field(section, "total") == "50,00"
    assert _field(section, "coverage") == "3 z 4 składników"


@pytest.mark.asyncio
async def test_demo_fund_with_partial_coverage(client):
    """``DEMO_ETF_GPW``: no TER, AUM in PLN, prices still fresh."""
    company_id = _demo_fund(client, "DEMO_ETF_GPW")

    section = _section(await _page(client, company_id))

    assert _field(section, "coverage") == "2 z 4 składników"
    assert "dane syntetyczne" in section
    cost = _row(section, "component", "cost")
    assert _cell(cost, "normalized") == "brak danych"
    assert _cell(cost, "contribution") == "pominięty w wyniku"
    aum = _row(section, "input", "aum")
    assert _cell(aum, "value") == "250 000 000 PLN"
    assert _cell(aum, "normalized") == (
        "brak danych: waluta inna niż EUR, USD"
    )
    assert _cell(aum, "source") == "demo"
    volatility = _row(section, "input", "volatility")
    assert _cell(volatility, "value").endswith("%")
    assert "Zakres" in _cell(volatility, "as-of")
    assert _cell(_row(section, "component", "volatility"), "source") == "demo"
    assert "1 EUR liczy się jak 1 USD" in section
    assert "92 dni" in section
    assert "366 dni" in section


@pytest.mark.asyncio
async def test_fund_ter_is_a_percent_like_the_fund_block(client):
    company_id = _demo_fund(client, "DEMO_ETF_WORLD")

    section = _section(await _page(client, company_id))

    ter = _row(section, "input", "ter")
    entry = _demo_v2_entry("DEMO_ETF_WORLD")
    percent = Decimal(str(entry["attributes"]["ter"])) * 100
    shown = format(percent.normalize(), "f").replace(".", ",")
    assert _cell(ter, "value") == f"{shown}%"


@pytest.mark.asyncio
async def test_english_section(client):
    company_id = _hand_stock(client, revenue_growth=None)

    section = _section(await _page(client, company_id, _ENGLISH))

    assert "Instrument score" in section
    assert _field(section, "total") == "58.33"
    assert _field(section, "coverage") == "3 of 4 components"
    assert _field(section, "weight-set") == (
        "version 1, default equal weights"
    )
    assert _field(section, "scored-on") == "Sep 30, 2026"
    growth = _row(section, "component", "growth")
    assert _cell(growth, "normalized") == "no data"
    assert _cell(growth, "contribution") == "left out of the total"
    assert _cell(_row(section, "input", "roe"), "source") == (
        "entered by hand"
    )
    assert "manual" not in section.casefold()


@pytest.mark.asyncio
async def test_score_is_not_presented_as_comparable_across_types(client):
    stock_id = _hand_stock(client)
    fund_id = _demo_fund(client, "DEMO_ETF_GPW")

    stock = _section(await _page(client, stock_id))
    fund = _section(await _page(client, fund_id, _ENGLISH))

    assert _field(stock, "scope") == (
        "Ta ocena dotyczy typu akcja. Każdy typ ma własne składniki "
        "i wagi, więc nie porównuj jej z oceną instrumentu innego typu."
    )
    assert _field(fund, "scope") == (
        "This score is for the type ETF. Each type has its own "
        "components and weights, so do not compare it with the score "
        "of an instrument of another type."
    )


@pytest.mark.parametrize("language", [None, _ENGLISH])
@pytest.mark.asyncio
async def test_section_has_no_advice_words_or_traffic_lights(client, language):
    stock_id = _hand_stock(client)
    partial_id = _hand_stock(client, "PART", revenue_growth=None)
    fund_id = _demo_fund(client, "DEMO_ETF_GPW")
    session = _session(client)
    try:
        empty_id = _stock(session, "EMPTY")
    finally:
        session.close()

    for company_id in (stock_id, partial_id, fund_id, empty_id):
        section = _section(await _page(client, company_id, language))
        assert _ADVICE.findall(_text(section)) == []
        for attribute in re.findall(
            r'(?:class|style|data-[a-z-]+)="([^"]*)"', section
        ):
            assert _TRAFFIC_LIGHT.search(attribute) is None, attribute
        assert "not investment advice" not in section.casefold()
        assert "nie jest poradą" not in section.casefold()


@pytest.mark.asyncio
async def test_page_numbers_match_the_json_score(client):
    """Same computation as the API: the total, coverage, and parts."""
    stock_id = _hand_stock(client, revenue_growth=None)
    fund_id = _demo_fund(client, "DEMO_ETF_GPW")

    for company_id in (stock_id, fund_id):
        body = (
            await client.get(f"/api/v1/instruments/{company_id}/score")
        ).json()
        section = _section(await _page(client, company_id))
        assert _number(_field(section, "total")) == Decimal(body["total"])
        assert _field(section, "coverage").startswith(
            f"{body['coverage']['available']} z "
            f"{body['coverage']['total']} "
        )
        assert f"wersja {body['weight_set_version']}" in _field(
            section, "weight-set"
        )
        for part in body["components"]:
            row = _row(section, "component", part["name"])
            if part["contribution"] is None:
                continue
            assert _number(_cell(row, "contribution")) == Decimal(
                part["contribution"]
            )
            assert _number(_cell(row, "normalized")) == Decimal(
                part["normalized"]
            )


@pytest.mark.asyncio
async def test_unreadable_weight_set_does_not_break_the_page(client):
    company_id = _hand_stock(client)
    session = _session(client)
    try:
        session.add(
            ScoreWeightsDB(instrument_type="STOCK", version=2, weights="{")
        )
        session.commit()
    finally:
        session.close()

    html = await _page(client, company_id)
    section = _section(html)

    assert _field(section, "unavailable") == (
        "Nie udało się odczytać zestawu wag, więc ocena jest niedostępna."
    )
    assert 'data-score="total"' not in section
    assert "Szczegóły instrumentu" in html


@pytest.mark.asyncio
async def test_section_is_labelled_for_assistive_technology(client):
    company_id = _hand_stock(client)

    section = _section(await _page(client, company_id))

    assert 'aria-labelledby="score-title"' in section
    assert '<h2 id="score-title">' in section
    assert "<caption>" in section
    assert section.count('scope="col"') == 8


def test_build_returns_none_for_an_unknown_type():
    class _Company:
        id = 1
        instrument_type = "BOND"

    assert score_view.build(None, _Company(), today=date(2026, 9, 30)) is None
