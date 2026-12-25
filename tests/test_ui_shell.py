import re

import pytest

from app.models.database_models import CompanyDB
from app.ui.catalog import CATALOGS
from app.ui.templating import active_nav
from tests.ui_html import parse_form

_ORIGIN = "http://127.0.0.1"

_BANNER_PL = "Nie jest poradą inwestycyjną"
_BANNER_EN = "not financial advice"
_NAV_HREFS = {
    "instruments": "/ui",
    "watchlist": "/ui/watchlist",
    "import": "/ui/import",
}


def _assert_shell(html, language, current):
    catalog = CATALOGS[language]
    assert 'href="#main"' in html
    assert 'id="main"' in html
    assert 'class="skip-link"' in html
    assert f'aria-label="{catalog["nav.primary"]}"' in html
    for href in _NAV_HREFS.values():
        assert f'href="{href}"' in html
    current_href = _NAV_HREFS[current]
    current_link = (
        rf'<a href="{re.escape(current_href)}"[^>]*' rf'aria-current="page"'
    )
    assert re.search(current_link, html)
    for key, href in _NAV_HREFS.items():
        if key == current:
            continue
        other = rf'<a href="{re.escape(href)}"[^>]*aria-current="page"'
        assert re.search(other, html) is None
    assert 'class="global-search"' in html
    assert 'method="get"' in html
    assert 'action="/ui"' in html
    assert 'id="global-search"' in html
    assert 'type="search"' in html
    assert 'name="q"' in html
    assert catalog["search.label"] in html
    assert catalog["search.placeholder"] in html
    assert 'action="/ui/language/pl"' in html
    assert 'action="/ui/language/en"' in html
    assert 'id="language-next-pl"' in html
    assert 'id="language-next-en"' in html
    active_code = "pl" if language == "pl" else "en"
    idle_code = "en" if language == "pl" else "pl"
    active_button = (
        rf'id="language-next-{active_code}">\s*'
        rf'<button type="submit" aria-current="true">'
    )
    idle_button = (
        rf'id="language-next-{idle_code}">\s*'
        rf'<button type="submit" aria-current="true">'
    )
    assert re.search(active_button, html)
    assert re.search(idle_button, html) is None
    assert 'class="disclaimer"' not in html
    assert _BANNER_PL not in html
    assert _BANNER_EN not in html.casefold()
    assert "style=" not in html
    assert "degiro" not in html.casefold()


def _global_search_value(html):
    matches = [
        control
        for control in parse_form(html).controls
        if control.get("id") == "global-search"
    ]
    assert len(matches) == 1
    return matches[0].get("value", "")


def test_active_nav_marks_watchlist_and_import():
    assert active_nav("/ui") == "instruments"
    assert active_nav("/ui/") == "instruments"
    assert active_nav("/ui/instruments/3") == "instruments"
    assert active_nav("/ui/companies/new") == "instruments"
    assert active_nav("/ui/watchlist") == "watchlist"
    assert active_nav("/ui/import") == "import"


@pytest.mark.asyncio
async def test_main_pages_render_the_application_shell(client):
    listing = await client.get("/ui")
    assert listing.status_code == 200
    _assert_shell(listing.text, "pl", "instruments")
    policy = listing.headers["content-security-policy"]
    assert "default-src 'self'" in policy
    assert "unsafe-inline" not in policy

    watchlist = await client.get("/ui/watchlist")
    assert watchlist.status_code == 200
    _assert_shell(watchlist.text, "pl", "watchlist")

    imported = await client.get("/ui/import")
    assert imported.status_code == 200
    _assert_shell(imported.text, "pl", "import")

    client.cookies.set("ui_lang", "en")
    english = await client.get("/ui")
    _assert_shell(english.text, "en", "instruments")
    english_watch = await client.get("/ui/watchlist")
    _assert_shell(english_watch.text, "en", "watchlist")
    english_import = await client.get("/ui/import")
    _assert_shell(english_import.text, "en", "import")


@pytest.mark.asyncio
async def test_header_search_filters_the_instrument_list(client):
    session = client.app.state.testing_session_local()
    try:
        session.add(
            CompanyDB(name="Alpha Search Co", ticker="ALPH", currency="USD")
        )
        session.add(
            CompanyDB(name="Beta Other Co", ticker="BETA", currency="USD")
        )
        session.commit()
    finally:
        session.close()

    page = await client.get("/ui", params={"q": "ALPH"})
    assert page.status_code == 200
    assert "ALPH" in page.text
    assert "BETA" not in page.text
    assert _global_search_value(page.text) == "ALPH"

    watchlist = await client.get("/ui/watchlist", params={"q": "ALPH"})
    assert watchlist.status_code == 200
    assert _global_search_value(watchlist.text) == "ALPH"


@pytest.mark.asyncio
async def test_instrument_detail_marks_instruments_nav(client):
    session = client.app.state.testing_session_local()
    try:
        row = CompanyDB(name="Detail Co", ticker="DETL", currency="USD")
        session.add(row)
        session.commit()
        company_id = row.id
    finally:
        session.close()

    page = await client.get(f"/ui/instruments/{company_id}")
    assert page.status_code == 200
    _assert_shell(page.text, "pl", "instruments")
    assert 'href="/ui/import"' in page.text


@pytest.mark.asyncio
async def test_header_search_stays_empty_after_an_import_post(client):
    posted = await client.post(
        "/ui/import?q=foo",
        data={"ticker": ""},
        headers={"origin": _ORIGIN},
    )
    assert posted.status_code == 422
    assert _global_search_value(posted.text) == ""

    loaded = await client.get("/ui/import", params={"q": "foo"})
    assert loaded.status_code == 200
    assert _global_search_value(loaded.text) == "foo"


@pytest.mark.asyncio
async def test_header_search_escapes_markup_and_keeps_polish(client):
    markup = '"><script>alert(1)</script>'
    attacked = await client.get("/ui/watchlist", params={"q": markup})
    assert attacked.status_code == 200
    assert "<script>" not in attacked.text
    assert _global_search_value(attacked.text) == markup

    polish = await client.get("/ui/watchlist", params={"q": "Łódź"})
    assert polish.status_code == 200
    assert _global_search_value(polish.text) == "Łódź"
