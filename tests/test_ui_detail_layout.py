import re
from datetime import date, datetime, timezone

import pytest

from app.models.database_models import CompanyDB, FinancialMetricsDB
from app.models.fund_attributes import FundAttributesCreate
from app.models.price_bar import PriceBarCreate
from app.repositories.fund_attributes_repository import (
    FundAttributesRepository,
)
from app.repositories.price_bar_repository import PriceBarRepository
from app.ui.queries import ListFilters

_ORIGIN = "http://127.0.0.1"
_HTMX = {"hx-request": "true"}
_BANNER_PL = "Nie jest poradą inwestycyjną"
_BANNER_EN = "not financial advice"


def _session(client):
    return client.app.state.testing_session_local()


def _add_company(client, **fields):
    session = _session(client)
    try:
        row = CompanyDB(**fields)
        session.add(row)
        session.commit()
        return row.id
    finally:
        session.close()


def _hero(html):
    match = re.search(
        r'<header class="instrument-hero">.*?</header>',
        html,
        flags=re.DOTALL,
    )
    assert match is not None
    return match.group(0)


def _section_by_heading(html, heading_id):
    match = re.search(
        rf'<section class="detail-section"[^>]*aria-labelledby="{heading_id}"'
        rf".*?</section>",
        html,
        flags=re.DOTALL,
    )
    assert match is not None, heading_id
    return match.group(0)


def _assert_metrics_table_scroll(html, heading_id, period_type):
    section = _section_by_heading(html, heading_id)
    wrapped = re.search(
        r'<div class="table-scroll">\s*'
        rf'<table class="metric-table" data-period-type="{period_type}">'
        r".*?</table>\s*</div>",
        section,
        flags=re.DOTALL,
    )
    assert wrapped is not None, period_type


def _field(html, code):
    match = re.search(
        rf'data-field="{re.escape(code)}">(.*?)</dd>',
        html,
        flags=re.DOTALL,
    )
    assert match is not None, code
    return match.group(1)


def _assert_no_banner(html):
    assert 'class="disclaimer"' not in html
    assert _BANNER_PL not in html
    assert _BANNER_EN not in html.casefold()
    assert "DEGIRO" not in html
    assert "degiro" not in html.casefold()


def _stock_with_all_period_tables(client):
    company_id = _stock_full(client)
    session = _session(client)
    try:
        session.add(
            FinancialMetricsDB(
                company_id=company_id,
                period_end=datetime(2026, 3, 31, tzinfo=timezone.utc),
                period_type="quarterly",
                revenue=400,
            )
        )
        session.add(
            FinancialMetricsDB(
                company_id=company_id,
                period_end=datetime(2024, 6, 30, tzinfo=timezone.utc),
                period_type="monthly",
                revenue=12,
            )
        )
        session.commit()
    finally:
        session.close()
    return company_id


def _stock_full(client):
    company_id = _add_company(
        client,
        name="Full Stock",
        ticker="FULLST",
        instrument_type="STOCK",
        exchange="XNAS",
        currency="USD",
        country="United States",
        sector="Technology",
        industry="Software",
        website="https://full.example.com/",
        description="Complete stock row",
        is_synthetic=True,
        source="demo",
    )
    session = _session(client)
    try:
        session.add(
            FinancialMetricsDB(
                company_id=company_id,
                period_end=datetime(2025, 12, 31, tzinfo=timezone.utc),
                period_type="annual",
                revenue=1000,
            )
        )
        session.commit()
    finally:
        session.close()
    return company_id


def _stock_missing(client):
    return _add_company(
        client,
        name="Missing Stock",
        ticker="MISSST",
        instrument_type="STOCK",
        exchange=None,
        currency=None,
        country=None,
        sector=None,
        industry=None,
        website=None,
        description=None,
        is_synthetic=False,
        source="manual",
    )


def _fund(client, instrument_type, ticker, *, ter):
    company_id = _add_company(
        client,
        name=f"{instrument_type} Fund",
        ticker=ticker,
        instrument_type=instrument_type,
        exchange="XETRA",
        currency="EUR",
        country="Ireland",
        is_synthetic=True,
        source="demo",
    )
    session = _session(client)
    try:
        FundAttributesRepository(session).create(
            company_id,
            FundAttributesCreate(
                issuer="Demo Issuer",
                underlying="Synthetic Index",
                ter=ter,
                domicile="Ireland",
                replication_method="physical",
                distribution_policy="accumulating",
                as_of="2026-09-30",
            ),
        )
        prices = PriceBarRepository(session)
        for day, close in (
            (date(2023, 1, 2), "50"),
            (date(2025, 1, 2), "100"),
            (date(2026, 1, 2), "110"),
        ):
            prices.create(
                company_id,
                PriceBarCreate(
                    date=day,
                    open=close,
                    high=close,
                    low=close,
                    close=close,
                    currency="EUR",
                    source="demo",
                    retrieved_at=datetime(2026, 1, 2, tzinfo=timezone.utc),
                ),
            )
    finally:
        session.close()
    return company_id


def test_list_filters_active_follows_each_field():
    empty = ListFilters("", "", "", "")
    assert empty.active is False
    assert ListFilters("q", "", "", "").active is True
    assert ListFilters("", "stock", "", "").active is True
    assert ListFilters("", "", "XNAS", "").active is True
    assert ListFilters("", "", "", "USD").active is True


@pytest.mark.asyncio
async def test_stock_full_detail_header_and_facts_in_polish(client):
    company_id = _stock_full(client)
    page = await client.get(f"/ui/instruments/{company_id}")
    assert page.status_code == 200
    html = page.text
    _assert_no_banner(html)
    hero = _hero(html)
    assert '<p class="page-kicker">Szczegóły instrumentu</p>' in hero
    assert '<h1 class="instrument-title">' in hero
    assert "Full Stock" in hero
    assert '<span class="badge">dane syntetyczne</span>' in hero
    assert '<span class="badge-type">akcja</span>' in hero
    assert "FULLST" in hero
    assert "XNAS" in hero
    assert "USD" in hero
    assert f'href="/ui/companies/{company_id}/edit"' in hero
    assert f'href="/ui/companies/{company_id}/delete"' in hero
    add_metrics = re.search(
        rf'<a\b[^>]*href="/ui/companies/{company_id}/metrics/new"[^>]*>',
        hero,
    )
    assert add_metrics is not None
    assert 'class="btn-secondary"' in add_metrics.group(0)
    assert 'class="btn-primary"' not in hero
    refresh = re.search(
        r'<form\b[^>]*action="/ui/instruments/'
        rf'{company_id}/refresh"[^>]*>.*?</form>',
        hero,
        flags=re.DOTALL,
    )
    assert refresh is not None
    assert "Odśwież dane z Yahoo" in refresh.group(0)
    assert '<button type="submit">' in refresh.group(0)
    assert 'id="watchlist-heart-button"' in hero
    toggle = re.search(
        r'<form\b[^>]*\bid="research-toggle"[^>]*>',
        html,
        flags=re.DOTALL,
    )
    assert toggle is not None
    assert 'hx-target="#research"' in toggle.group(0)
    assert 'id="research-toggle-button"' in hero
    facts = _section_by_heading(html, "facts-title")
    assert '<h2 id="facts-title">Dane instrumentu</h2>' in facts
    assert '<dl class="facts-list instrument-facts">' in facts
    assert facts.count('<div class="fact">') == 11
    wide = re.search(
        r'<div class="fact fact-wide">.*?</div>',
        facts,
        flags=re.DOTALL,
    )
    assert wide is not None
    assert 'data-field="description"' in wide.group(0)
    assert "FULLST" in _field(facts, "ticker")
    assert "Technology" in _field(facts, "sector")
    annual = re.search(
        r'<table class="metric-table" data-period-type="annual">.*?</table>',
        html,
        flags=re.DOTALL,
    )
    assert annual is not None
    assert '<th scope="row">' in annual.group(0)
    assert 'data-period-type="annual"' in html
    _assert_metrics_table_scroll(html, "metrics-annual-title", "annual")
    assert 'id="score"' in html
    assert 'id="research"' in html
    assert "Atrybuty funduszu" not in html


@pytest.mark.asyncio
async def test_stock_full_detail_header_and_facts_in_english(client):
    company_id = _stock_full(client)
    client.cookies.set("ui_lang", "en")
    page = await client.get(f"/ui/instruments/{company_id}")
    html = page.text
    hero = _hero(html)
    assert '<p class="page-kicker">Instrument details</p>' in hero
    assert '<span class="badge">synthetic data</span>' in hero
    assert '<span class="badge-type">stock</span>' in hero
    assert "Refresh data from Yahoo" in hero
    facts = _section_by_heading(html, "facts-title")
    assert '<h2 id="facts-title">Instrument facts</h2>' in facts
    assert "Dane instrumentu" not in html
    assert "Szczegóły instrumentu" not in html


@pytest.mark.asyncio
async def test_stock_missing_detail_marks_empty_fields(client):
    company_id = _stock_missing(client)
    page = await client.get(f"/ui/instruments/{company_id}")
    html = page.text
    hero = _hero(html)
    assert '<span class="badge-type">akcja</span>' in hero
    meta = re.search(
        r'<p class="instrument-meta">.*?</p>',
        hero,
        flags=re.DOTALL,
    )
    assert meta is not None
    assert '<span class="missing">brak danych</span>' in meta.group(0)
    assert "USD" in meta.group(0)
    facts = _section_by_heading(html, "facts-title")
    for code in (
        "isin",
        "exchange",
        "country",
        "sector",
        "industry",
        "website",
        "description",
        "as_of",
    ):
        assert '<span class="missing">brak danych</span>' in _field(
            facts, code
        ), code
    assert "USD" in _field(facts, "currency")
    assert "Brak raportów" in html
    assert 'data-period-type="annual"' not in html
    price = _section_by_heading(html, "price-title")
    one_year = _field(price, "price-return_1y")
    assert '<span class="missing">brak danych</span>' in one_year
    assert 'class="metric-reason"' in one_year
    assert '<span class="badge">dane syntetyczne</span>' not in hero

    client.cookies.set("ui_lang", "en")
    english = await client.get(f"/ui/instruments/{company_id}")
    english_facts = _section_by_heading(english.text, "facts-title")
    assert '<span class="missing">no data</span>' in _field(
        english_facts, "sector"
    )
    assert "No reports" in english.text
    assert "brak danych" not in english.text


@pytest.mark.asyncio
async def test_etf_detail_shows_fund_card_and_price_tiles(client):
    company_id = _fund(client, "ETF", "ETFFUL", ter=0.0022)
    page = await client.get(f"/ui/instruments/{company_id}")
    html = page.text
    hero = _hero(html)
    assert '<span class="badge-type">ETF</span>' in hero
    fund = _section_by_heading(html, "fund-title")
    assert '<h2 id="fund-title">Atrybuty funduszu</h2>' in fund
    assert "Demo Issuer" in _field(fund, "fund-issuer")
    assert "0,22%" in _field(fund, "fund-ter")
    assert f'href="/ui/companies/{company_id}/fund-attributes/edit"' in fund
    price = _section_by_heading(html, "price-title")
    assert '<h2 id="price-title">Miary z cen</h2>' in price
    assert 'class="metric-tile"' in price
    assert 'data-field="price-return_1y"' in price
    one_year = _field(price, "price-return_1y")
    assert 'class="metric-value"' in one_year
    assert "10%" in one_year
    assert 'class="metric-range"' in one_year
    assert one_year.index('class="metric-value"') < one_year.index(
        'class="metric-range"'
    )
    assert 'data-field="price-drawdown"' in price

    client.cookies.set("ui_lang", "en")
    english = await client.get(f"/ui/instruments/{company_id}")
    english_hero = _hero(english.text)
    assert '<span class="badge-type">ETF</span>' in english_hero
    english_fund = _section_by_heading(english.text, "fund-title")
    assert '<h2 id="fund-title">Fund attributes</h2>' in english_fund
    english_price = _section_by_heading(english.text, "price-title")
    assert '<h2 id="price-title">Price-derived metrics</h2>' in english_price


@pytest.mark.asyncio
async def test_etf_missing_ter_stays_no_data_in_the_fund_card(client):
    company_id = _fund(client, "ETF", "ETFNOTER", ter=None)
    page = await client.get(f"/ui/instruments/{company_id}")
    fund = _section_by_heading(page.text, "fund-title")
    ter = _field(fund, "fund-ter")
    assert '<span class="missing">brak danych</span>' in ter
    assert "0%" not in ter


@pytest.mark.parametrize(
    ("instrument_type", "ticker"),
    (("ETF", "ETFNONE"), ("ETC", "ETCNONE")),
)
@pytest.mark.asyncio
async def test_fund_without_attributes_uses_secondary_add_link(
    client, instrument_type, ticker
):
    company_id = _add_company(
        client,
        name=f"{instrument_type} Bare",
        ticker=ticker,
        instrument_type=instrument_type,
        exchange="XETRA",
        currency="EUR",
    )
    page = await client.get(f"/ui/instruments/{company_id}")
    assert page.status_code == 200
    fund = _section_by_heading(page.text, "fund-title")
    add_fund = re.search(
        rf'<a\b[^>]*href="/ui/companies/{company_id}'
        rf'/fund-attributes/new"[^>]*>',
        fund,
    )
    assert add_fund is not None
    assert (
        f'href="/ui/companies/{company_id}/fund-attributes/new"'
        in add_fund.group(0)
    )
    assert 'class="btn-secondary"' in add_fund.group(0)
    assert 'class="btn-primary"' not in add_fund.group(0)
    assert 'class="btn-primary"' not in fund


@pytest.mark.asyncio
async def test_each_metrics_card_wraps_its_table_in_table_scroll(client):
    company_id = _stock_with_all_period_tables(client)
    page = await client.get(f"/ui/instruments/{company_id}")
    assert page.status_code == 200
    html = page.text
    _assert_metrics_table_scroll(html, "metrics-annual-title", "annual")
    _assert_metrics_table_scroll(html, "metrics-quarterly-title", "quarterly")
    _assert_metrics_table_scroll(html, "metrics-other-title", "other")


@pytest.mark.asyncio
async def test_etc_detail_shows_type_pill_and_fund_card(client):
    company_id = _fund(client, "ETC", "ETCGOLD", ter=0.0015)
    page = await client.get(f"/ui/instruments/{company_id}")
    html = page.text
    hero = _hero(html)
    assert '<span class="badge-type">ETC</span>' in hero
    fund = _section_by_heading(html, "fund-title")
    assert "Demo Issuer" in _field(fund, "fund-issuer")
    assert 'data-field="fund-ter"' in fund
    price = _section_by_heading(html, "price-title")
    assert 'class="price-metrics"' in price

    client.cookies.set("ui_lang", "en")
    english = await client.get(f"/ui/instruments/{company_id}")
    assert '<span class="badge-type">ETC</span>' in _hero(english.text)
    english_fund = _section_by_heading(english.text, "fund-title")
    assert '<h2 id="fund-title">Fund attributes</h2>' in english_fund


@pytest.mark.asyncio
async def test_plain_research_query_keeps_the_detail_layout(client):
    company_id = _stock_full(client)
    page = await client.get(
        f"/ui/instruments/{company_id}", params={"research": "open"}
    )
    html = page.text
    assert '<header class="instrument-hero">' in html
    panel = re.search(
        r'<section id="research" class="research-panel".*?</section>',
        html,
        flags=re.DOTALL,
    )
    assert panel is not None
    assert '<h2 id="research-title"' in panel.group(0)
    assert 'id="note-new-body"' in panel.group(0)
    assert 'hx-target="#research"' in html


@pytest.mark.asyncio
async def test_htmx_research_panel_keeps_card_markup(client):
    company_id = _stock_full(client)
    opened = await client.get(
        f"/ui/companies/{company_id}/research", headers=_HTMX
    )
    assert opened.status_code == 200
    html = opened.text
    assert "<html" not in html.casefold()
    panel = re.search(
        r'<section id="research" class="research-panel".*?</section>',
        html,
        flags=re.DOTALL,
    )
    assert panel is not None
    assert 'class="research-panel"' in panel.group(0)
    toggle = re.search(
        r'<form\b[^>]*\bid="research-toggle"[^>]*>',
        html,
        flags=re.DOTALL,
    )
    assert toggle is not None
    assert 'class="research-toggle"' in toggle.group(0)
    assert 'hx-target="#research"' in toggle.group(0)
    assert 'hx-swap-oob="true"' in toggle.group(0)


@pytest.mark.asyncio
async def test_htmx_heart_swap_keeps_the_heart_form(client):
    company_id = _stock_full(client)
    added = await client.post(
        f"/ui/watchlist/{company_id}",
        data={"from": "detail"},
        headers={"origin": _ORIGIN, "hx-request": "true"},
    )
    assert added.status_code == 200
    html = added.text
    assert "<html" not in html.casefold()
    form = re.search(
        r'<form\b[^>]*class="watchlist-heart"[^>]*>.*?</form>',
        html,
        flags=re.DOTALL,
    )
    assert form is not None
    assert 'id="watchlist-heart-button"' in form.group(0)
    assert 'aria-pressed="true"' in form.group(0)
    assert f'hx-post="/ui/watchlist/{company_id}/remove"' in form.group(0)

    removed = await client.post(
        f"/ui/watchlist/{company_id}/remove",
        data={"from": "detail"},
        headers={"origin": _ORIGIN, "hx-request": "true"},
    )
    assert removed.status_code == 200
    heart = re.search(
        r'<form\b[^>]*class="watchlist-heart"[^>]*>.*?</form>',
        removed.text,
        flags=re.DOTALL,
    )
    assert heart is not None
    assert 'aria-pressed="false"' in heart.group(0)


@pytest.mark.asyncio
async def test_detail_css_keeps_focus_visible_and_self_hosted_assets(client):
    style = await client.get("/static/ui.css")
    assert style.status_code == 200
    assert ":focus-visible" in style.text
    assert ".instrument-hero" in style.text
    assert ".detail-section" in style.text
    assert ".metric-tile" in style.text
    row_header = re.search(
        r"\.metric-table th\[scope=\"row\"\] \{.*?\}",
        style.text,
        flags=re.DOTALL,
    )
    assert row_header is not None
    assert "text-transform: none" in row_header.group(0)
    score_row = re.search(
        r"\.score-input th,\n\.score-input td \{.*?\}",
        style.text,
        flags=re.DOTALL,
    )
    assert score_row is not None
    assert "background: var(--canvas)" in score_row.group(0)
    facts_desktop = re.search(
        r"@media \(min-width: 900px\) \{\n"
        r"  dl.instrument-facts \{\n"
        r"    grid-template-columns: 1fr 1fr;",
        style.text,
    )
    assert facts_desktop is not None
    assert "cdn." not in style.text
    page = await client.get(f"/ui/instruments/{_stock_full(client)}")
    assert 'href="/static/ui.css"' in page.text
    assert 'src="/static/vendor/htmx-2.0.10.min.js"' in page.text
    assert ' style="' not in page.text
    policy = page.headers["content-security-policy"]
    assert policy.startswith("default-src 'self'")
