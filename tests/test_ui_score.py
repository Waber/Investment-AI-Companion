"""The score section on the instrument page (#35, UI part).

The page builds the score from the same functions as
``GET /api/v1/instruments/{id}/score``. It does not call the API over
HTTP. The tests read the HTML: the total, the coverage, the weight-set
version, and one row per component and per stored figure. The sum of
the contributions shown is the total shown, so a reader can redo it.
"""

import json
import re
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest

import app.instrument_score as instrument_score
from app.models.company import CompanyCreate
from app.models.database_models import (
    RECORD_SOURCE_DEMO,
    RECORD_SOURCE_YAHOO,
    FinancialMetricsDB,
    ScoreWeightsDB,
)
from app.models.price_bar import PriceBarCreate
from app.repositories.company_repository import CompanyRepository
from app.repositories.fund_attributes_repository import (
    FundAttributesRepository,
)
from app.repositories.price_bar_repository import PriceBarRepository
from app.scoring import SIZE_CURRENCIES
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
    r"sygnał|sygnal|okazja|przeszacowan\w*|niedoszacowan\w*|"
    r"undervalued|overvalued|buying|selling|sprzedaż|kupno"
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
    monkeypatch.setattr(instrument_score, "utc_today", lambda: ON)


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
    assert _cell(roe, "value") == "10%"
    assert _cell(roe, "normalized") == "50,00"
    assert _cell(roe, "source") == "wpis ręczny"
    assert _cell(roe, "as-of") == "31.03.2025"
    debt = _row(section, "input", "debt_to_equity")
    assert _cell(debt, "value") == "100%"
    assert _cell(debt, "normalized") == "50,00"
    assert "niepełnym pokryciu" not in section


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
    assert _field(section, "sum") == "25,00 + 16,67 + 16,66 = 58,33"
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
    assert _cell(roe, "value") == "10%"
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
        "brak oceny Żaden składnik z wagą większą od 0 nie ma użytecznych "
        "danych. To nie jest wynik 0."
    )
    assert _field(section, "coverage") == "0 z 4 składników"
    assert _field(section, "oldest") == "brak danych"
    # No total, so the partial-coverage note does not apply.
    assert "niepełnym pokryciu" not in section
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
    assert _field(section, "sum") == "16,67 + 16,67 + 16,66 = 50,00"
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
    base, quote = SIZE_CURRENCIES
    assert f"1 {base} liczy się jak 1 {quote}" in section
    assert "92 dni" in section
    assert "366 dni" in section
    joined = ", ".join(SIZE_CURRENCIES)
    polish_size = (
        f"Wielkość jest oceniana tylko dla aktywów w {joined}, bez kursu"
    )
    english_size = (
        f"Size is scored only for assets in {joined}, with no exchange"
    )
    assert polish_size in section
    assert "{currencies}" not in section
    english = _section(await _page(client, company_id, _ENGLISH))
    assert english_size in english
    assert f"1 {base} counts as 1 {quote}" in english
    assert "{currencies}" not in english
    assert "{base}" not in english
    assert "{quote}" not in english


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
        "Ta ocena dotyczy typu „akcja”. Każdy typ ma własne składniki "
        "i wagi, więc nie porównuj jej z oceną instrumentu innego typu."
    )
    assert _field(fund, "scope") == (
        "This score is for the type “ETF”. Each type has its own "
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


# How each figure is printed next to its stored value. A fraction such
# as ROE or volatility is a percent (``value * 100``). Debt-to-equity
# is already stored as a percent. AUM has its currency after it. The
# rest are plain numbers.
_FRACTION_INPUTS = frozenset(
    {
        "roe",
        "net_margin",
        "revenue_growth",
        "ter",
        "volatility",
        "max_drawdown",
    }
)
_STORED_PERCENT_INPUTS = frozenset({"debt_to_equity"})


def _shown_value(cell, name):
    """The stored value a figure cell shows, in the API's unit."""
    if name == "aum":
        return _number(cell.rsplit(" ", 1)[0])
    if name in _FRACTION_INPUTS:
        assert cell.endswith("%"), (name, cell)
        return _number(cell) / 100
    if name in _STORED_PERCENT_INPUTS:
        assert cell.endswith("%"), (name, cell)
        return _number(cell)
    assert not cell.endswith("%"), (name, cell)
    return _number(cell)


@pytest.mark.asyncio
async def test_page_numbers_match_the_json_score(client):
    """Same computation as the API: totals, parts, figures, shares.

    The shown value of every figure, read back in the API's unit,
    matches the API value to the four places the page prints. Dropping
    the ``* 100`` of a percent would miss by a factor of 100.
    """
    stock_id = _hand_stock(client, revenue_growth=None)
    full_id = _hand_stock(client, "FULL", roe=0.1834, net_margin=0.1217)
    fund_id = _demo_fund(client, "DEMO_ETF_GPW")
    world_id = _demo_fund(client, "DEMO_ETF_WORLD")

    for company_id in (stock_id, full_id, fund_id, world_id):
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
            for item in part["inputs"]:
                cells = _row(section, "input", item["name"])
                if item["value"] is None:
                    assert _cell(cells, "value") == "brak danych"
                else:
                    shown = _shown_value(_cell(cells, "value"), item["name"])
                    assert abs(shown - Decimal(item["value"])) <= Decimal(
                        "0.000001"
                    ), item["name"]
                if item["normalized"] is not None:
                    assert _number(_cell(cells, "normalized")) == Decimal(
                        item["normalized"]
                    )
            if part["contribution"] is None:
                assert _cell(row, "share") == ""
                continue
            assert _number(_cell(row, "contribution")) == Decimal(
                part["contribution"]
            )
            assert _number(_cell(row, "normalized")) == Decimal(
                part["normalized"]
            )
            assert _number(_cell(row, "share")) / 100 == Decimal(
                part["effective_weight"]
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

    assert score_view.build(None, _Company(), price_metrics=None) is None


@pytest.mark.asyncio
async def test_stock_ratios_are_shown_in_their_stored_units(client):
    """Fractions are percents, debt-to-equity is a stored percent.

    ``docs/scoring.md``: ROE ``0.1`` is 10 percent, debt-to-equity
    ``100`` is 1.0 times equity. P/E, P/B and the current ratio are
    plain numbers.
    """
    company_id = _hand_stock(client)

    section = _section(await _page(client, company_id))
    english = _section(await _page(client, company_id, _ENGLISH))

    expected = {
        "roe": "10%",
        "net_margin": "20%",
        "revenue_growth": "5%",
        "debt_to_equity": "100%",
        "pe_ratio": "20",
        "pb_ratio": "3",
        "current_ratio": "1,25",
    }
    for name, shown in expected.items():
        assert _cell(_row(section, "input", name), "value") == shown, name
    assert _cell(_row(english, "input", "current_ratio"), "value") == "1.25"


def _bar(day, close):
    return PriceBarCreate(
        date=day,
        open=close,
        high=close,
        low=close,
        close=close,
        volume=1000,
        currency="EUR",
        source="fake",
        retrieved_at=datetime(2026, 9, 30, 18, tzinfo=timezone.utc),
    )


def _priced_fund(client, ticker, closes):
    """A manual ETF with no attribute row and these ``(day, close)``."""
    session = _session(client)
    try:
        company = CompanyRepository(session).create(
            CompanyCreate(
                name=ticker,
                ticker=ticker,
                instrument_type="ETF",
                currency="EUR",
            )
        )
        if closes:
            PriceBarRepository(session).upsert_many(
                company.id, [_bar(day, close) for day, close in closes]
            )
        return company.id
    finally:
        session.close()


def _weekly(first, last, close=100.0):
    """Weekly closes from ``first`` to ``last``, gently moving."""
    closes = []
    day = first
    step = 0
    while day <= last:
        closes.append((day, close + step * 0.5 + (step % 3)))
        day += timedelta(days=7)
        step += 1
    return closes


@pytest.mark.asyncio
async def test_price_figure_with_short_history_names_the_reason(client):
    """Three months of closes: no one-year window, so both are missing."""
    short_id = _priced_fund(
        client,
        "SHORT",
        _weekly(ON - timedelta(days=90), ON - timedelta(days=1)),
    )

    section = _section(await _page(client, short_id))
    english = _section(await _page(client, short_id, _ENGLISH))

    for name in ("volatility", "max_drawdown"):
        row = _row(section, "input", name)
        assert _cell(row, "value") == "brak danych"
        assert _cell(row, "normalized") == (
            "brak danych: za krótka historia"
        ), name
        assert _cell(_row(english, "input", name), "normalized") == (
            "no data: history too short"
        )


@pytest.mark.asyncio
async def test_price_figure_without_prices_names_the_reason(client):
    empty_id = _priced_fund(client, "NOPRICE", [])

    section = _section(await _page(client, empty_id))

    for name in ("volatility", "max_drawdown"):
        row = _row(section, "input", name)
        assert _cell(row, "normalized") == "brak danych: brak notowań", name
    english = _section(await _page(client, empty_id, _ENGLISH))
    for name in ("volatility", "max_drawdown"):
        assert _cell(_row(english, "input", name), "normalized") == (
            "no data: no prices"
        ), name


@pytest.mark.asyncio
async def test_gapped_window_shows_its_real_length(client):
    """One old close, a gap, then half a year of weekly closes.

    The one-year anchor is the old close, so the window runs from
    ``ON - 800`` to the last close. The text names that length, not
    "longer than a year", next to the 458-day limit on the same page.
    """
    closes = [(ON - timedelta(days=800), 90.0)]
    closes += _weekly(ON - timedelta(days=185), ON - timedelta(days=3))
    last_day = closes[-1][0]
    window = (last_day - closes[0][0]).days
    gapped_id = _priced_fund(client, "GAPPED", closes)

    section = _section(await _page(client, gapped_id))
    english = _section(await _page(client, gapped_id, _ENGLISH))

    for name in ("volatility", "max_drawdown"):
        row = _row(section, "input", name)
        assert _cell(row, "normalized") == (
            f"brak danych: okno cen ma {window} dni, więcej niż 458"
        ), name
        assert _cell(_row(english, "input", name), "normalized") == (
            f"no data: price window is {window} days, more than 458"
        )
    assert window > 458
    assert "458 dni" in section
    assert "dłuższe niż rok" not in section


@pytest.mark.asyncio
async def test_etf_page_reads_the_price_bars_once(client, monkeypatch):
    """The price block and the score share one read and one computation."""
    company_id = _demo_fund(client, "DEMO_ETF_WORLD")
    reads = []
    original = PriceBarRepository.get_range

    def counting(self, *args, **kwargs):
        reads.append(args)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(PriceBarRepository, "get_range", counting)

    section = _section(await _page(client, company_id))

    assert len(reads) == 1
    assert _field(section, "coverage") == "4 z 4 składników"


@pytest.mark.asyncio
async def test_etc_section_names_its_type_and_price_window(client):
    company_id = _demo_fund(client, "DEMO_ETC_GOLD")

    section = _section(await _page(client, company_id))

    assert _field(section, "scope").startswith("Ta ocena dotyczy typu „ETC”.")
    assert "Okno cen może mieć najwyżej 458 dni." in section
    assert _field(section, "coverage") == "4 z 4 składników"
    assert "dane syntetyczne" in section


def _hand_stock_with_newer_yahoo_roe(client):
    """The hand stock plus a newer Yahoo row that only has ROE."""
    company_id = _hand_stock(client, "MIXED")
    session = _session(client)
    try:
        session.add(
            FinancialMetricsDB(
                company_id=company_id,
                period_end=_midnight(STATEMENT_FRESH + timedelta(days=90)),
                period_type="quarterly",
                source=RECORD_SOURCE_YAHOO,
                roe=0.15,
            )
        )
        session.commit()
    finally:
        session.close()
    return company_id


@pytest.mark.parametrize("profitability_weight", [1, 0])
@pytest.mark.asyncio
async def test_mixed_sources_point_at_the_figure_rows(
    client, profitability_weight
):
    company_id = _hand_stock_with_newer_yahoo_roe(client)
    if profitability_weight != 1:
        saved = await client.put(
            "/api/v1/score-weights/STOCK",
            json={
                "weights": {
                    "profitability": profitability_weight,
                    "valuation": 1,
                    "balance_sheet": 1,
                    "growth": 1,
                }
            },
        )
        assert saved.status_code == 200

    section = _section(await _page(client, company_id))
    english = _section(await _page(client, company_id, _ENGLISH))

    profitability = _row(section, "component", "profitability")
    assert _cell(profitability, "source") == "różne, zobacz miary"
    assert _cell(_row(english, "component", "profitability"), "source") == (
        "mixed, see the measures"
    )
    roe = _row(section, "input", "roe")
    assert _cell(roe, "source") == "yahoo_finance"
    assert _cell(roe, "value") == "15%"
    assert _cell(_row(section, "input", "net_margin"), "source") == (
        "wpis ręczny"
    )
    if profitability_weight == 0:
        assert _cell(profitability, "contribution") == (
            "waga 0, nie wchodzi do wyniku"
        )


@pytest.mark.asyncio
async def test_research_page_shows_the_same_score(client):
    """The research form page renders the detail page without its row."""
    stock_id = _hand_stock(client)
    fund_id = _demo_fund(client, "DEMO_ETF_WORLD")
    client.cookies.delete("ui_lang")

    stock = await client.get(f"/ui/companies/{stock_id}/research")
    fund = await client.get(f"/ui/companies/{fund_id}/research")

    assert stock.status_code == 200
    assert _field(_section(stock.text), "total") == "56,25"
    assert fund.status_code == 200
    detail = _section(await _page(client, fund_id))
    assert _field(_section(fund.text), "total") == _field(detail, "total")


@pytest.mark.asyncio
async def test_a_stock_score_reads_no_price_bars(client, monkeypatch):
    stock_id = _hand_stock(client)
    reads = []
    original = PriceBarRepository.get_range

    def counting(self, *args, **kwargs):
        reads.append(args)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(PriceBarRepository, "get_range", counting)
    session = _session(client)
    try:
        company = CompanyRepository(session).get_by_id(stock_id)
        view = score_view.build(session, company, price_metrics=None)
    finally:
        session.close()

    assert view is not None
    assert reads == []


@pytest.mark.asyncio
async def test_no_score_hint_counts_only_weighted_components(client):
    """Valuation has data but weight 0, so nothing enters the total."""
    company_id = _hand_stock(
        client,
        roe=None,
        net_margin=None,
        debt_to_equity=None,
        current_ratio=None,
        revenue_growth=None,
    )
    saved = await client.put(
        "/api/v1/score-weights/STOCK",
        json={
            "weights": {
                "profitability": 1,
                "valuation": 0,
                "balance_sheet": 1,
                "growth": 1,
            }
        },
    )
    assert saved.status_code == 200

    section = _section(await _page(client, company_id))

    assert _field(section, "total") == (
        "brak oceny Żaden składnik z wagą większą od 0 nie ma użytecznych "
        "danych. To nie jest wynik 0."
    )
    english = _section(await _page(client, company_id, _ENGLISH))
    assert _field(english, "total") == (
        "no score No component with a weight above 0 has usable data. "
        "This is not a score of 0."
    )


@pytest.mark.asyncio
async def test_a_value_the_scale_does_not_score_names_why(client):
    company_id = _hand_stock(client, pe_ratio=-5)

    section = _section(await _page(client, company_id))

    row = _row(section, "input", "pe_ratio")
    assert _cell(row, "value") == "-5"
    assert _cell(row, "normalized") == (
        "brak danych: wartość, której ta skala nie ocenia"
    )
    english = _section(await _page(client, company_id, _ENGLISH))
    assert _cell(_row(english, "input", "pe_ratio"), "normalized") == (
        "no data: a value this scale does not score"
    )


@pytest.mark.asyncio
async def test_plain_research_page_keeps_the_fund_and_price_blocks(client):
    fund_id = _demo_fund(client, "DEMO_ETF_WORLD")
    client.cookies.delete("ui_lang")

    research = await client.get(f"/ui/companies/{fund_id}/research")

    assert research.status_code == 200
    assert 'data-field="fund-ter"' in research.text
    assert 'data-field="price-volatility"' in research.text


@pytest.mark.asyncio
async def test_an_undated_value_is_not_called_unscored(client):
    """An AUM without its date is no data for a different reason."""
    from sqlalchemy import text as sql

    fund_id = _demo_fund(client, "DEMO_ETF_WORLD")
    session = _session(client)
    try:
        session.execute(
            sql(
                "UPDATE fund_attributes SET aum_as_of = NULL "
                "WHERE company_id = :id"
            ),
            {"id": fund_id},
        )
        session.commit()
    finally:
        session.close()

    section = _section(await _page(client, fund_id))

    assert _cell(_row(section, "input", "aum"), "normalized") == "brak danych"


@pytest.mark.asyncio
async def test_plain_research_page_reads_the_price_bars_once(
    client, monkeypatch
):
    fund_id = _demo_fund(client, "DEMO_ETF_WORLD")
    reads = []
    original = PriceBarRepository.get_range

    def counting(self, *args, **kwargs):
        reads.append(args)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(PriceBarRepository, "get_range", counting)

    research = await client.get(f"/ui/companies/{fund_id}/research")

    assert research.status_code == 200
    assert len(reads) == 1


@pytest.mark.asyncio
async def test_plain_research_page_is_404_when_the_company_goes(
    client, monkeypatch
):
    """The row is deleted between the route's check and the page load."""
    from app.ui import research_forms

    stock_id = _hand_stock(client)
    original = research_forms.build_panel

    def delete_first(db, company_id, *args, **kwargs):
        panel = original(db, company_id, *args, **kwargs)
        other = _session(client)
        try:
            CompanyRepository(other).delete(company_id)
        finally:
            other.close()
        return panel

    monkeypatch.setattr(research_forms, "build_panel", delete_first)

    response = await client.get(f"/ui/companies/{stock_id}/research")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_htmx_research_panel_is_404_when_the_company_goes(
    client, monkeypatch
):
    """HTMX gets the instrument 404 when the row is already gone.

    The plain page checks ``get_instrument`` and answers 404. An HTMX
    request used to render the panel with status 200.
    """
    from app.ui import research_forms

    stock_id = _hand_stock(client)
    original = research_forms.build_panel

    def delete_first(db, company_id, *args, **kwargs):
        panel = original(db, company_id, *args, **kwargs)
        other = _session(client)
        try:
            CompanyRepository(other).delete(company_id)
        finally:
            other.close()
        return panel

    monkeypatch.setattr(research_forms, "build_panel", delete_first)

    response = await client.get(
        f"/ui/companies/{stock_id}/research",
        headers={"hx-request": "true"},
    )

    assert response.status_code == 404
    assert "Nie znaleziono instrumentu" in response.text
