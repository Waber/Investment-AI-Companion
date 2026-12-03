"""Import and refresh from the collector, through the /ui pages.

The collector is the offline fake, or a stub that raises. Nothing in
this file opens a socket to Yahoo. Assertions are on the HTML and on
the rows the page stored.
"""

import logging
from datetime import date
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

import pytest

from app.api.data_collection import get_collector
from app.collected_metrics import TTM_PERIOD, ttm_period_end
from app.data_collectors.base import ProviderError, TransientProviderError
from app.data_collectors.fake import FAKE_AS_OF, PERIOD_BARS, FakeCollector
from app.models.company import CompanyCreate, InstrumentType
from app.models.database_models import (
    RECORD_SOURCE_DEMO,
    RECORD_SOURCE_FIXTURE,
    RECORD_SOURCE_MANUAL,
    CompanyDB,
    FinancialMetricsDB,
    FundAttributesDB,
    PriceBarDB,
)
from app.models.financial_metrics import FinancialMetricsCreate
from app.models.fund_attributes import FundAttributesCreate
from app.repositories.company_repository import CompanyRepository
from app.repositories.financial_metrics_repository import (
    FinancialMetricsRepository,
)
from app.repositories.fund_attributes_repository import (
    FundAttributesRepository,
)
from app.repositories.watchlist_repository import WatchlistRepository
from app.ui.catalog import CATALOGS
from app.ui.yahoo_import import _classify_provider_error, notice_context

_ORIGIN = "http://127.0.0.1"
_SECRET = "YF-SECRET-BODY-do-not-show"
_PROVIDER_SENTENCE = "Data provider error"
_RATE_SENTENCE = "Local rate limit reached"
_DEADLINE_SENTENCE = "Collector deadline reached"
_WRAPPER_SENTENCE = "Yahoo Finance company info failed"


def _session(client):
    return client.app.state.testing_session_local()


def _use(client, collector):
    def override():
        return collector

    client.app.dependency_overrides[get_collector] = override


async def _post(client, path, data=None, *, origin=_ORIGIN):
    headers = {}
    if origin is not None:
        headers["origin"] = origin
    return await client.post(path, data=data or {}, headers=headers)


async def _follow(client, response):
    assert response.status_code == 303, response.text
    parts = urlsplit(response.headers["location"])
    target = parts.path
    if parts.query:
        target = f"{target}?{parts.query}"
    page = await client.get(target)
    assert page.status_code == 200, page.text
    return page


def _cell(html, field):
    marker = f'data-field="{field}"'
    start = html.index(marker)
    end = html.index("</dd>", start)
    return html[start:end]


def _company(client, ticker):
    session = _session(client)
    try:
        return (
            session.query(CompanyDB).filter(CompanyDB.ticker == ticker).one()
        )
    finally:
        session.close()


class _Boom:
    """A collector that fails before it returns any number."""

    def __init__(self, exc):
        self.exc = exc

    def fetch_company_info(self, ticker):
        raise self.exc

    def fetch_key_metrics(self, ticker):
        raise self.exc

    def fetch_price_history(self, ticker, period="1y", interval="1d"):
        raise self.exc

    def fetch_fund_attributes(self, ticker):
        raise self.exc


class _NoMetrics(FakeCollector):
    def fetch_key_metrics(self, ticker):
        return None


class _NoPrices(FakeCollector):
    def fetch_price_history(self, ticker, period="1y", interval="1d"):
        return None


class _Recording(FakeCollector):
    def __init__(self):
        super().__init__()
        self.calls = []

    def fetch_company_info(self, ticker):
        self.calls.append("company")
        return super().fetch_company_info(ticker)

    def fetch_key_metrics(self, ticker):
        self.calls.append("metrics")
        return super().fetch_key_metrics(ticker)

    def fetch_fund_attributes(self, ticker):
        self.calls.append("fund")
        return super().fetch_fund_attributes(ticker)

    def fetch_price_history(self, ticker, period="1y", interval="1d"):
        self.calls.append(("prices", period))
        return super().fetch_price_history(
            ticker, period=period, interval=interval
        )


def test_classify_keeps_only_fixed_guard_sentences():
    assert _classify_provider_error(ProviderError(_RATE_SENTENCE)) == (
        "rate_limit"
    )
    assert (
        _classify_provider_error(
            ProviderError("Too many collector calls are in flight")
        )
        == "rate_limit"
    )
    assert (
        _classify_provider_error(
            ProviderError(
                "A collector call for this ticker is already in flight"
            )
        )
        == "rate_limit"
    )
    assert (
        _classify_provider_error(TransientProviderError(_DEADLINE_SENTENCE))
        == "timeout"
    )
    wrapped = ProviderError(_WRAPPER_SENTENCE)
    wrapped.__cause__ = TransientProviderError(_DEADLINE_SENTENCE)
    assert _classify_provider_error(wrapped) == "timeout"
    leaked = ProviderError(f"Yahoo said {_SECRET}")
    assert _classify_provider_error(leaked) == "provider"
    # Equality, not a substring. A longer sentence that merely contains
    # a guard message is still a generic provider failure.
    assert (
        _classify_provider_error(
            ProviderError("see Local rate limit reached ...")
        )
        == "provider"
    )
    assert (
        _classify_provider_error(
            ProviderError("prefix Collector deadline reached suffix")
        )
        == "provider"
    )
    assert _classify_provider_error(ProviderError()) == "provider"
    assert notice_context("no_data") == ("yahoo.no_data", True)
    assert notice_context("imported") == ("yahoo.imported", False)
    assert notice_context("not-a-code") == (None, False)
    assert notice_context("") == (None, False)


def test_yahoo_catalog_strings_are_paired_and_name_personal_use():
    polish = CATALOGS["pl"]
    english = CATALOGS["en"]
    keys = [key for key in polish if key.startswith("yahoo.")]
    assert keys
    for key in keys:
        assert key in english
        for text in (polish[key], english[key]):
            folded = text.casefold()
            assert "kupuj" not in folded
            assert "sprzedaj" not in folded
            for word in ("buy", "sell", "hold"):
                assert word not in folded.split()
    assert "osobistego" in polish["yahoo.terms"]
    assert "personal" in english["yahoo.terms"].casefold()
    assert _SECRET not in polish["yahoo.provider_error"]
    assert _PROVIDER_SENTENCE not in english["yahoo.provider_error"]
    assert _RATE_SENTENCE not in english["yahoo.rate_limit"]
    assert _DEADLINE_SENTENCE not in english["yahoo.timeout"]


@pytest.mark.asyncio
async def test_import_page_is_linked_and_states_the_yahoo_terms(client):
    listing = await client.get("/ui")
    assert listing.status_code == 200
    assert 'href="/ui/import"' in listing.text
    assert CATALOGS["pl"]["yahoo.import_link"] in listing.text

    page = await client.get("/ui/import")
    assert page.status_code == 200
    assert 'id="field-ticker"' in page.text
    assert 'for="field-ticker"' in page.text
    assert 'type="submit"' in page.text
    assert 'id="yahoo-result"' in page.text
    assert 'aria-live="polite"' in page.text
    assert CATALOGS["pl"]["yahoo.terms"] in page.text
    assert CATALOGS["pl"]["yahoo.hint_type"] in page.text
    assert CATALOGS["pl"]["yahoo.hint_aum"] in page.text
    assert "default-src 'self'" in page.headers["content-security-policy"]
    assert "yahoo.com" not in page.headers["content-security-policy"]

    client.cookies.set("ui_lang", "en")
    english = await client.get("/ui/import")
    assert CATALOGS["en"]["yahoo.import_title"] in english.text
    assert CATALOGS["en"]["yahoo.terms"] in english.text
    assert CATALOGS["en"]["yahoo.import_submit"] in english.text
    assert CATALOGS["pl"]["yahoo.import_submit"] not in english.text


@pytest.mark.asyncio
async def test_known_ticker_is_stored_and_shown_on_the_detail_page(client):
    first = await _post(client, "/ui/import", {"ticker": "  demo_pl_tech  "})
    page = await _follow(client, first)
    assert CATALOGS["pl"]["yahoo.imported"] in page.text
    assert "Demo Vistula Software" in page.text
    assert "DEMO_PL_TECH" in page.text
    price = _cell(page.text, "price-return_1y")
    assert "%" in price
    assert "brak notowań" not in price
    assert "24,5" in _cell(page.text, "pe_ratio")

    session = _session(client)
    try:
        company = (
            session.query(CompanyDB)
            .filter(CompanyDB.ticker == "DEMO_PL_TECH")
            .one()
        )
        bars = (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == company.id)
            .all()
        )
        assert len(bars) == PERIOD_BARS["5y"]
        assert {bar.source for bar in bars} == {"fake"}
        assert all(bar.close_price is not None for bar in bars)
        assert all(bar.close_price != 0 for bar in bars)
        metrics = (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company.id)
            .one()
        )
        assert metrics.period_type == TTM_PERIOD
        assert metrics.period_end == ttm_period_end(FAKE_AS_OF)
        assert metrics.pe_ratio == 24.5
        assert metrics.source == "fake"
        assert metrics.roa is None
        company_id = company.id
    finally:
        session.close()

    client.cookies.set("ui_lang", "en")
    english = await client.get(f"/ui/instruments/{company_id}?notice=imported")
    assert CATALOGS["en"]["yahoo.imported"] in english.text
    assert "24.5" in _cell(english.text, "pe_ratio")

    client.cookies.set("ui_lang", "pl")
    again = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    await _follow(client, again)
    session = _session(client)
    try:
        assert session.query(CompanyDB).count() == 1
        assert (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == company_id)
            .count()
            == PERIOD_BARS["5y"]
        )
        assert session.query(FinancialMetricsDB).count() == 1
    finally:
        session.close()


@pytest.mark.asyncio
async def test_an_etf_import_shows_prices_and_leaves_a_missing_ter_empty(
    client,
):
    response = await _post(client, "/ui/import", {"ticker": "DEMO_ETF_GPW"})
    page = await _follow(client, response)
    assert CATALOGS["pl"]["yahoo.imported"] in page.text
    assert "Demo GPW Equity ETF" in page.text
    ter = _cell(page.text, "fund-ter")
    assert "brak danych" in ter
    assert ">0<" not in ter
    assert "0,00" not in ter
    price = _cell(page.text, "price-return_1y")
    assert "%" in price
    session = _session(client)
    try:
        company = (
            session.query(CompanyDB)
            .filter(CompanyDB.ticker == "DEMO_ETF_GPW")
            .one()
        )
        assert company.instrument_type == "ETF"
        fund = (
            session.query(FundAttributesDB)
            .filter(FundAttributesDB.company_id == company.id)
            .one()
        )
        assert fund.ter is None
        assert fund.ter != 0
        assert fund.source == "fake"
        assert (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company.id)
            .count()
            == 0
        )
    finally:
        session.close()


@pytest.mark.asyncio
async def test_missing_metrics_and_missing_prices_are_not_stored_as_zero(
    client,
):
    _use(client, _NoMetrics())
    metrics = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    page = await _follow(client, metrics)
    assert CATALOGS["pl"]["yahoo.no_metrics"] in page.text
    assert "%" in _cell(page.text, "price-return_1y")
    session = _session(client)
    try:
        assert session.query(FinancialMetricsDB).count() == 0
        assert session.query(PriceBarDB).count() == PERIOD_BARS["5y"]
    finally:
        session.close()

    _use(client, _NoPrices())
    prices = await _post(client, "/ui/import", {"ticker": "DEMO_US_GROWTH"})
    page = await _follow(client, prices)
    assert CATALOGS["pl"]["yahoo.no_prices"] in page.text
    pe = _cell(page.text, "pe_ratio")
    assert "brak danych" in pe
    session = _session(client)
    try:
        growth = (
            session.query(CompanyDB)
            .filter(CompanyDB.ticker == "DEMO_US_GROWTH")
            .one()
        )
        assert (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == growth.id)
            .count()
            == 0
        )
        row = (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == growth.id)
            .one()
        )
        assert row.pe_ratio is None
        assert row.pe_ratio != 0
    finally:
        session.close()


@pytest.mark.asyncio
async def test_no_data_renders_the_form_and_stores_nothing(client):
    response = await _post(client, "/ui/import", {"ticker": "ZZZZ"})
    assert response.status_code == 404
    assert CATALOGS["pl"]["yahoo.no_data"] in response.text
    assert 'role="alert"' in response.text
    assert _PROVIDER_SENTENCE not in response.text
    session = _session(client)
    try:
        assert session.query(CompanyDB).count() == 0
        assert session.query(PriceBarDB).count() == 0
        assert session.query(FinancialMetricsDB).count() == 0
    finally:
        session.close()

    client.cookies.set("ui_lang", "en")
    english = await _post(client, "/ui/import", {"ticker": "ZZZZ"})
    assert english.status_code == 404
    assert CATALOGS["en"]["yahoo.no_data"] in english.text
    assert CATALOGS["pl"]["yahoo.no_data"] not in english.text


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("exc", "key", "hidden"),
    [
        (
            ProviderError(f"Yahoo said {_SECRET}"),
            "yahoo.provider_error",
            (_SECRET, _PROVIDER_SENTENCE, "Yahoo said"),
        ),
        (
            ProviderError(_RATE_SENTENCE),
            "yahoo.rate_limit",
            (_RATE_SENTENCE, _SECRET, _PROVIDER_SENTENCE),
        ),
        (
            ProviderError(_WRAPPER_SENTENCE),
            "yahoo.timeout",
            (_WRAPPER_SENTENCE, _DEADLINE_SENTENCE, _SECRET),
        ),
    ],
)
async def test_provider_failures_are_localized_and_store_nothing(
    client, exc, key, hidden
):
    if key == "yahoo.timeout":
        exc = ProviderError(_WRAPPER_SENTENCE)
        exc.__cause__ = TransientProviderError(_DEADLINE_SENTENCE)
    _use(client, _Boom(exc))
    response = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    assert response.status_code == 502
    assert CATALOGS["pl"][key] in response.text
    for sentence in hidden:
        assert sentence not in response.text
    assert 'role="alert"' in response.text
    session = _session(client)
    try:
        assert session.query(CompanyDB).count() == 0
        assert session.query(PriceBarDB).count() == 0
        assert session.query(FinancialMetricsDB).count() == 0
        assert session.query(FundAttributesDB).count() == 0
    finally:
        session.close()

    client.cookies.set("ui_lang", "en")
    english = await _post(client, "/ui/import", {"ticker": "AAPL"})
    assert CATALOGS["en"][key] in english.text
    for sentence in hidden:
        assert sentence not in english.text


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "ticker,key",
    [
        ("", "error.required"),
        ("   ", "error.required"),
        ("bad ticker", "error.ticker"),
        ("..", "error.ticker"),
        ("A" * 21, "error.ticker"),
        ("<script>alert(1)</script>", "error.ticker"),
        ("AAPL\n", "error.control_char"),
        ("\u202eAAPL", "error.bidi"),
    ],
)
async def test_an_invalid_ticker_is_rendered_again(client, ticker, key):
    response = await _post(client, "/ui/import", {"ticker": ticker})
    assert response.status_code == 422
    assert CATALOGS["pl"][key] in response.text
    assert 'aria-invalid="true"' in response.text
    assert 'id="yahoo-result"' in response.text
    assert 'role="alert"' in response.text
    if ticker == "<script>alert(1)</script>":
        assert "<script>" not in response.text
        assert "&lt;script&gt;" in response.text
    assert 'value="/ui/import"' in response.text or (
        'action="/ui/language/pl"' in response.text
    )
    assert "/ui/import" in response.text
    session = _session(client)
    try:
        assert session.query(CompanyDB).count() == 0
    finally:
        session.close()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "source",
    [RECORD_SOURCE_MANUAL, RECORD_SOURCE_DEMO, RECORD_SOURCE_FIXTURE],
)
async def test_a_metrics_row_from_another_source_is_not_overwritten(
    client, source
):
    session = _session(client)
    try:
        company = CompanyRepository(session).create(
            CompanyCreate(name="Kept Name", ticker="DEMO_PL_TECH")
        )
        FinancialMetricsRepository(session).create(
            FinancialMetricsCreate(
                company_id=company.id,
                period_end=ttm_period_end(FAKE_AS_OF),
                period_type=TTM_PERIOD,
                pe_ratio=11.0,
            ),
            record_source=source,
        )
        company_id = company.id
    finally:
        session.close()

    response = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    page = await _follow(client, response)
    assert CATALOGS["pl"]["yahoo.metrics_kept"] in page.text
    assert "11" in _cell(page.text, "pe_ratio")
    session = _session(client)
    try:
        rows = (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company_id)
            .all()
        )
        assert len(rows) == 1
        assert rows[0].pe_ratio == 11.0
        assert rows[0].pe_ratio != 24.5
        assert rows[0].source == source
    finally:
        session.close()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "source",
    [RECORD_SOURCE_MANUAL, RECORD_SOURCE_DEMO, RECORD_SOURCE_FIXTURE],
)
async def test_a_fund_row_from_another_source_is_not_overwritten(
    client, source
):
    session = _session(client)
    try:
        company = CompanyRepository(session).create(
            CompanyCreate(
                name="Kept Fund",
                ticker="DEMO_ETF_WORLD",
                instrument_type=InstrumentType.ETF,
                currency="EUR",
            )
        )
        FundAttributesRepository(session).create(
            company.id,
            FundAttributesCreate(
                issuer="Kept Issuer",
                ter=0.5,
                as_of=date(2020, 1, 1),
            ),
            record_source=source,
        )
        company_id = company.id
    finally:
        session.close()

    response = await _post(client, "/ui/import", {"ticker": "DEMO_ETF_WORLD"})
    page = await _follow(client, response)
    assert CATALOGS["pl"]["yahoo.fund_kept"] in page.text
    session = _session(client)
    try:
        company = session.get(CompanyDB, company_id)
        assert company.instrument_type == "ETF"
        fund = (
            session.query(FundAttributesDB)
            .filter(FundAttributesDB.company_id == company_id)
            .one()
        )
        assert fund.issuer == "Kept Issuer"
        assert fund.ter == 0.5
        assert fund.as_of == date(2020, 1, 1)
        assert fund.source == source
        assert session.query(FundAttributesDB).count() == 1
    finally:
        session.close()


@pytest.mark.asyncio
async def test_detail_refresh_and_watchlist_refresh_prices_only(client):
    recorder = _Recording()
    _use(client, recorder)
    created = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    page = await _follow(client, created)
    assert 'action="/ui/instruments/' in page.text
    assert CATALOGS["pl"]["yahoo.refresh"] in page.text
    assert recorder.calls == [
        "company",
        "metrics",
        ("prices", "5y"),
    ]
    company = _company(client, "DEMO_PL_TECH")
    company_id = company.id

    session = _session(client)
    try:
        row = (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company_id)
            .one()
        )
        row.pe_ratio = 11.0
        row.source = RECORD_SOURCE_MANUAL
        session.query(PriceBarDB).delete()
        WatchlistRepository(session).add(company_id)
        session.commit()
    finally:
        session.close()

    recorder.calls.clear()
    refreshed = await _post(
        client,
        f"/ui/instruments/{company_id}/refresh",
        {"next": f"/ui/instruments/{company_id}"},
    )
    page = await _follow(client, refreshed)
    assert "notice=refreshed" in refreshed.headers["location"] or (
        CATALOGS["pl"]["yahoo.metrics_kept"] in page.text
    )
    assert CATALOGS["pl"]["yahoo.metrics_kept"] in page.text
    assert recorder.calls == [
        "company",
        "metrics",
        ("prices", "5y"),
    ]
    session = _session(client)
    try:
        row = (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company_id)
            .one()
        )
        assert row.pe_ratio == 11.0
        assert row.source == RECORD_SOURCE_MANUAL
        assert (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == company_id)
            .count()
            == PERIOD_BARS["5y"]
        )
    finally:
        session.close()

    session = _session(client)
    try:
        session.query(PriceBarDB).delete()
        session.commit()
    finally:
        session.close()
    recorder.calls.clear()
    listed = await _post(
        client, "/ui/watchlist/refresh", {"next": "/ui/watchlist"}
    )
    page = await _follow(client, listed)
    assert CATALOGS["pl"]["yahoo.prices_refreshed"] in page.text
    assert recorder.calls == [("prices", "5y")]
    session = _session(client)
    try:
        assert (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == company_id)
            .count()
            == PERIOD_BARS["5y"]
        )
        row = (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company_id)
            .one()
        )
        assert row.pe_ratio == 11.0
        assert row.source == RECORD_SOURCE_MANUAL
    finally:
        session.close()


@pytest.mark.asyncio
async def test_refresh_of_an_existing_instrument_does_not_zero_prices(client):
    created = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    await _follow(client, created)
    company_id = _company(client, "DEMO_PL_TECH").id
    _use(client, _Boom(ProviderError(f"later {_SECRET}")))
    response = await _post(
        client,
        f"/ui/instruments/{company_id}/refresh",
        {"next": "https://evil.example/phish"},
    )
    assert response.status_code == 502
    assert CATALOGS["pl"]["yahoo.provider_error"] in response.text
    assert _SECRET not in response.text
    assert "evil.example" not in response.text
    session = _session(client)
    try:
        bars = (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == company_id)
            .all()
        )
        assert len(bars) == PERIOD_BARS["5y"]
        assert all(bar.close_price != 0 for bar in bars)
    finally:
        session.close()

    safe = await _post(
        client,
        f"/ui/instruments/{company_id}/refresh",
        {"next": "https://evil.example/phish"},
    )
    # The stub still fails, so this is not a redirect. A successful
    # refresh with a hostile next is covered below, after the stub
    # is replaced by the fake collector.
    assert safe.status_code == 502
    _use(client, FakeCollector())
    hostile = await _post(
        client,
        f"/ui/instruments/{company_id}/refresh",
        {"next": "https://evil.example/phish"},
    )
    assert hostile.status_code == 303
    assert "evil.example" not in hostile.headers["location"]
    assert hostile.headers["location"].startswith("/ui?")


@pytest.mark.asyncio
async def test_watchlist_refresh_of_an_empty_list_says_so(client):
    response = await _post(client, "/ui/watchlist/refresh")
    page = await _follow(client, response)
    assert CATALOGS["pl"]["yahoo.watchlist_empty"] in page.text
    client.cookies.set("ui_lang", "en")
    english = await client.get("/ui/watchlist?notice=watchlist_empty")
    assert CATALOGS["en"]["yahoo.watchlist_empty"] in english.text
    assert CATALOGS["en"]["yahoo.refresh_prices"] in english.text


@pytest.mark.asyncio
async def test_cross_origin_posts_are_rejected(client):
    evil = "http://evil.example"
    for path, data in (
        ("/ui/import", {"ticker": "DEMO_PL_TECH"}),
        ("/ui/instruments/1/refresh", {"next": "/ui/instruments/1"}),
        ("/ui/watchlist/refresh", {"next": "/ui/watchlist"}),
    ):
        response = await _post(client, path, data, origin=evil)
        assert response.status_code == 403, path
        assert _SECRET not in response.text
    session = _session(client)
    try:
        assert session.query(CompanyDB).count() == 0
        assert session.query(PriceBarDB).count() == 0
    finally:
        session.close()


@pytest.mark.asyncio
async def test_refresh_of_a_ticker_with_no_data_keeps_the_manual_company(
    client,
):
    session = _session(client)
    try:
        company = CompanyRepository(session).create(
            CompanyCreate(name="Still Here", ticker="ZZZZ")
        )
        company_id = company.id
    finally:
        session.close()
    response = await _post(client, f"/ui/instruments/{company_id}/refresh", {})
    assert response.status_code == 404
    assert CATALOGS["pl"]["yahoo.no_data"] in response.text
    assert "Still Here" in response.text
    session = _session(client)
    try:
        company = session.get(CompanyDB, company_id)
        assert company.name == "Still Here"
        assert session.query(PriceBarDB).count() == 0
        assert session.query(FinancialMetricsDB).count() == 0
    finally:
        session.close()


def test_language_switch_on_the_import_post_returns_to_the_get_form():
    from app.ui.templating import language_next_path
    from tests.test_ui_pages import _page_request

    assert (
        language_next_path(_page_request("POST", "/ui/import")) == "/ui/import"
    )
    assert (
        language_next_path(_page_request("POST", "/ui/watchlist/refresh"))
        == "/ui/watchlist"
    )
    assert (
        language_next_path(_page_request("POST", "/ui/instruments/7/refresh"))
        == "/ui/instruments/7"
    )


class _MetricsRateLimit(FakeCollector):
    """Company data works. Metrics hit the local rate limit."""

    def __init__(self):
        super().__init__()
        self.calls = []

    def fetch_company_info(self, ticker):
        self.calls.append("company")
        return super().fetch_company_info(ticker)

    def fetch_key_metrics(self, ticker):
        self.calls.append("metrics")
        raise ProviderError("Local rate limit reached")

    def fetch_price_history(self, ticker, period="1y", interval="1d"):
        self.calls.append("prices")
        return super().fetch_price_history(
            ticker, period=period, interval=interval
        )


class _FirstPriceRateLimit(FakeCollector):
    """The first price call is a rate limit. Later calls would succeed."""

    def __init__(self):
        super().__init__()
        self.tickers = []

    def fetch_price_history(self, ticker, period="1y", interval="1d"):
        self.tickers.append(ticker)
        if len(self.tickers) == 1:
            raise ProviderError("Local rate limit reached")
        return super().fetch_price_history(
            ticker, period=period, interval=interval
        )


class _NoFundFacts(FakeCollector):
    def fetch_fund_attributes(self, ticker):
        return None


class _FundProviderFailure(FakeCollector):
    def fetch_fund_attributes(self, ticker):
        raise ProviderError("fund body SECRET-FUND")


class _MetricsSecret(FakeCollector):
    """Metrics fail with provider text. Prices still succeed."""

    def __init__(self):
        super().__init__()
        self.calls = []

    def fetch_key_metrics(self, ticker):
        self.calls.append("metrics")
        raise ProviderError("<script>alert(1)</script>SECRET")

    def fetch_price_history(self, ticker, period="1y", interval="1d"):
        self.calls.append("prices")
        return super().fetch_price_history(
            ticker, period=period, interval=interval
        )


def _add_watchlist(client, *company_ids):
    session = _session(client)
    try:
        repository = WatchlistRepository(session)
        for company_id in company_ids:
            repository.add(company_id)
    finally:
        session.close()


@pytest.mark.asyncio
async def test_a_metrics_rate_limit_does_not_fetch_prices(client):
    collector = _MetricsRateLimit()
    _use(client, collector)
    response = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    page = await _follow(client, response)
    assert "notice=rate_limit" in response.headers["location"]
    assert CATALOGS["pl"]["yahoo.rate_limit"] in page.text
    assert CATALOGS["pl"]["yahoo.provider_error"] not in page.text
    assert "prices" not in collector.calls
    assert collector.calls == ["company", "metrics"]
    session = _session(client)
    try:
        assert session.query(CompanyDB).count() == 1
        assert session.query(PriceBarDB).count() == 0
    finally:
        session.close()


@pytest.mark.asyncio
async def test_watchlist_refresh_stops_after_the_first_rate_limit(client):
    first = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    await _follow(client, first)
    second = await _post(client, "/ui/import", {"ticker": "DEMO_US_GROWTH"})
    await _follow(client, second)
    tech = _company(client, "DEMO_PL_TECH")
    growth = _company(client, "DEMO_US_GROWTH")
    _add_watchlist(client, tech.id, growth.id)
    collector = _FirstPriceRateLimit()
    _use(client, collector)
    response = await _post(client, "/ui/watchlist/refresh")
    page = await _follow(client, response)
    assert response.status_code == 303
    assert "notice=rate_limit" in response.headers["location"]
    assert CATALOGS["pl"]["yahoo.rate_limit"] in page.text
    assert collector.tickers == ["DEMO_PL_TECH"]


@pytest.mark.asyncio
async def test_fund_unavailable_and_fund_provider_are_shown(client):
    _use(client, _NoFundFacts())
    missing = await _post(client, "/ui/import", {"ticker": "DEMO_ETF_WORLD"})
    page = await _follow(client, missing)
    assert CATALOGS["pl"]["yahoo.fund_unavailable"] in page.text
    session = _session(client)
    try:
        company = (
            session.query(CompanyDB)
            .filter(CompanyDB.ticker == "DEMO_ETF_WORLD")
            .one()
        )
        assert (
            session.query(FundAttributesDB)
            .filter(FundAttributesDB.company_id == company.id)
            .count()
            == 0
        )
    finally:
        session.close()

    _use(client, _FundProviderFailure())
    failed = await _post(client, "/ui/import", {"ticker": "DEMO_ETF_GPW"})
    page = await _follow(client, failed)
    assert CATALOGS["pl"]["yahoo.fund_provider"] in page.text
    assert "SECRET-FUND" not in page.text
    assert "SECRET-FUND" not in failed.headers["location"]
    client.cookies.set("ui_lang", "en")
    english = await client.get(failed.headers["location"])
    assert CATALOGS["en"]["yahoo.fund_unavailable"] not in english.text
    assert CATALOGS["en"]["yahoo.fund_provider"] in english.text


@pytest.mark.asyncio
async def test_a_later_provider_failure_says_the_save_was_partial(
    client, caplog
):
    secret = "<script>alert(1)</script>SECRET"
    collector = _MetricsSecret()
    _use(client, collector)
    caplog.set_level(logging.DEBUG)
    response = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    assert response.status_code == 303
    location = response.headers["location"]
    assert "notice=partial" in location
    assert secret not in location
    assert "<script>" not in location
    page = await _follow(client, response)
    assert CATALOGS["pl"]["yahoo.partial"] in page.text
    assert CATALOGS["pl"]["yahoo.provider_error"] not in page.text
    assert secret not in page.text
    assert "<script>" not in page.text
    assert "prices" in collector.calls
    assert secret not in caplog.text
    assert "<script>" not in caplog.text
    session = _session(client)
    try:
        company = (
            session.query(CompanyDB)
            .filter(CompanyDB.ticker == "DEMO_PL_TECH")
            .one()
        )
        assert (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == company.id)
            .count()
            == PERIOD_BARS["5y"]
        )
        assert (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company.id)
            .count()
            == 0
        )
    finally:
        session.close()
    client.cookies.set("ui_lang", "en")
    english = await client.get(location)
    assert CATALOGS["en"]["yahoo.partial"] in english.text
    assert secret not in english.text


@pytest.mark.asyncio
async def test_an_etc_import_does_not_fetch_stock_metrics(client):
    """A successful ETC import stores the fund and the prices only.

    ``fetch_financial_metrics`` answers 400 for anything that is not a
    stock, and it does that before it calls the collector. Widening
    the page's type check to include ETC would therefore still leave
    ``metrics`` off the call list. The redirect would be
    ``notice=partial`` instead of ``notice=imported``.
    """
    collector = _Recording()
    _use(client, collector)
    response = await _post(client, "/ui/import", {"ticker": "DEMO_ETC_GOLD"})
    assert response.status_code == 303
    assert "notice=imported" in response.headers["location"]
    page = await _follow(client, response)
    assert "Demo Physical Gold ETC" in page.text
    assert CATALOGS["pl"]["yahoo.imported"] in page.text
    assert CATALOGS["pl"]["yahoo.partial"] not in page.text
    assert collector.calls == ["company", "fund", ("prices", "5y")]
    assert "metrics" not in collector.calls
    session = _session(client)
    try:
        company = (
            session.query(CompanyDB)
            .filter(CompanyDB.ticker == "DEMO_ETC_GOLD")
            .one()
        )
        assert company.instrument_type == "ETC"
        assert (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company.id)
            .count()
            == 0
        )
        assert (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == company.id)
            .count()
            == PERIOD_BARS["5y"]
        )
    finally:
        session.close()


class _PricesProviderFailure(FakeCollector):
    """Metrics come from the fake. The price call is a provider failure."""

    def fetch_price_history(self, ticker, period="1y", interval="1d"):
        raise ProviderError("price SECRET-PRICE")


@pytest.mark.asyncio
async def test_a_price_failure_after_metrics_is_a_partial_save(client):
    _use(client, _PricesProviderFailure())
    response = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    assert response.status_code == 303
    location = response.headers["location"]
    assert "notice=partial" in location
    assert "notice=provider" not in location
    assert "SECRET-PRICE" not in location
    page = await _follow(client, response)
    assert CATALOGS["pl"]["yahoo.partial"] in page.text
    assert CATALOGS["pl"]["yahoo.provider_error"] not in page.text
    assert "SECRET-PRICE" not in page.text
    session = _session(client)
    try:
        company = (
            session.query(CompanyDB)
            .filter(CompanyDB.ticker == "DEMO_PL_TECH")
            .one()
        )
        metrics = (
            session.query(FinancialMetricsDB)
            .filter(FinancialMetricsDB.company_id == company.id)
            .one()
        )
        assert metrics.pe_ratio == 24.5
        assert (
            session.query(PriceBarDB)
            .filter(PriceBarDB.instrument_id == company.id)
            .count()
            == 0
        )
    finally:
        session.close()


class _LanguageNext(HTMLParser):
    """The hidden ``next`` values on the PL and EN language switches."""

    def __init__(self):
        super().__init__()
        self.values = {}

    def handle_starttag(self, tag, attrs):
        if tag != "input":
            return
        fields = dict(attrs)
        element_id = fields.get("id")
        if element_id in {"language-next-pl", "language-next-en"}:
            self.values[element_id] = fields.get("value", "")


def _assert_next_drops_the_notice(html):
    """The language-switch targets keep the list filters and drop notice.

    ``request.url.query`` stays percent-encoded. Checking only the
    decoded ``<script>`` text would still pass if the hidden field
    kept ``notice=%3Cscript%3E``.
    """
    parser = _LanguageNext()
    parser.feed(html)
    assert set(parser.values) == {"language-next-pl", "language-next-en"}
    for value in parser.values.values():
        assert "%3Cscript%3E" not in value
        assert "%3cscript%3e" not in value.casefold()
        query = parse_qs(urlsplit(value).query, keep_blank_values=True)
        assert "notice" not in query
        assert query.get("q") == ["Lodz"]
        assert query.get("exchange") == ["DEMO-WSE"]


@pytest.mark.asyncio
async def test_an_unknown_notice_is_not_echoed(client):
    evil = "<script>alert(1)</script>"
    params = {"q": "Lodz", "exchange": "DEMO-WSE", "notice": evil}
    page = await client.get("/ui", params=params)
    assert page.status_code == 200
    assert evil not in page.text
    assert "alert(1)" not in page.text
    assert "%3Cscript%3E" not in page.text
    assert "%3cscript%3e" not in page.text.casefold()
    assert page.text.count('id="yahoo-result"') == 1
    _assert_next_drops_the_notice(page.text)
    fragment = await client.get(
        "/ui",
        headers={"HX-Request": "true"},
        params=params,
    )
    assert fragment.status_code == 200
    assert evil not in fragment.text
    assert "alert(1)" not in fragment.text
    assert "%3Cscript%3E" not in fragment.text
    assert "%3cscript%3e" not in fragment.text.casefold()
    assert 'id="yahoo-result"' in fragment.text
    assert 'role="status"' in fragment.text
    assert CATALOGS["pl"]["yahoo.provider_error"] not in fragment.text
    assert CATALOGS["pl"]["yahoo.partial"] not in fragment.text
    _assert_next_drops_the_notice(fragment.text)


@pytest.mark.asyncio
async def test_an_unexpected_import_error_hides_the_exception_text(
    client, caplog, monkeypatch
):
    secret = "SECRET-EXC-TEXT"

    def boom(*args, **kwargs):
        raise RuntimeError(secret)

    monkeypatch.setattr("app.ui.yahoo_import.fetch_company_data", boom)
    caplog.set_level(logging.DEBUG)
    response = await _post(client, "/ui/import", {"ticker": "DEMO_PL_TECH"})
    assert response.status_code == 502
    assert CATALOGS["pl"]["yahoo.provider_error"] in response.text
    assert secret not in response.text
    assert "RuntimeError" in caplog.text
    assert secret not in caplog.text
    session = _session(client)
    try:
        assert session.query(CompanyDB).count() == 0
    finally:
        session.close()


@pytest.mark.asyncio
async def test_htmx_list_fragment_includes_the_notice(client):
    headers = {"HX-Request": "true"}
    fragment = await client.get(
        "/ui", headers=headers, params={"notice": "provider"}
    )
    assert fragment.status_code == 200
    assert 'id="instrument-results"' in fragment.text
    assert 'id="yahoo-result"' in fragment.text
    assert 'role="alert"' in fragment.text
    assert 'aria-live="assertive"' in fragment.text
    assert CATALOGS["pl"]["yahoo.provider_error"] in fragment.text
    assert "<html" not in fragment.text.casefold()
    page = await client.get("/ui", params={"notice": "provider"})
    assert page.text.count('id="yahoo-result"') == 1
    client.cookies.set("ui_lang", "en")
    english = await client.get(
        "/ui", headers=headers, params={"notice": "partial"}
    )
    assert CATALOGS["en"]["yahoo.partial"] in english.text
    assert 'id="yahoo-result"' in english.text
