"""Import and refresh instruments from the configured collector.

The pages call the same Python functions as the JSON routes:
``fetch_company_data``, ``fetch_financial_metrics``, and
``refresh_prices``. They do not send an HTTP request back to this
application. Those functions already refuse to overwrite a manual,
demo, or fixture row, and they store a missing number as ``None``.

There is no scheduled refresh and no second data provider. The
collector is the one ``DATA_COLLECTOR`` already selects (``fake`` in
tests and the demo, ``yahoo`` when the owner turns it on).

A provider failure arrives at those functions as ``ProviderError`` and
leaves as HTTP 502 with one fixed sentence. That sentence does not say
whether the guard stopped for a rate limit or a deadline. This module
remembers the difference before the function replaces the exception,
and only when the message is one of the guard's own fixed sentences.
Any other text is a generic provider failure and is never shown,
stored, or logged from here.
"""

import logging
from dataclasses import dataclass
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.api.data_collection import (
    FetchCompanyRequest,
    fetch_company_data,
    fetch_financial_metrics,
    get_collector,
)
from app.api.prices import refresh_prices
from app.core.database import get_db
from app.data_collectors.base import ProviderError
from app.models.company import TICKER_MAX_LENGTH, normalize_ticker
from app.repositories.company_repository import CompanyRepository
from app.repositories.watchlist_repository import WatchlistRepository
from app.ui.forms import not_found, see_other
from app.ui.origin import require_same_origin
from app.ui.queries import get_instrument
from app.ui.router import (
    detail_page,
    instrument_id,
    safe_next,
    with_ui_headers,
)
from app.ui.templating import render
from app.validation.text import TextValidationError, clean_text

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/ui",
    tags=["ui"],
    dependencies=[Depends(require_same_origin)],
)

# Whole messages, not substrings. They are the sentences raised in
# app.data_collectors.guard and in
# yahoo_finance._raise_if_deadline_hid_the_result. A provider sentence
# that merely contains these words stays a generic failure.
_RATE_LIMIT_MESSAGES = frozenset(
    {
        "Local rate limit reached",
        "Too many collector calls are in flight",
        "A collector call for this ticker is already in flight",
    }
)
_TIMEOUT_MESSAGE = "Collector deadline reached"

# Shown again, in priority order. The first match is the one the page
# names. A later, milder outcome stays in the database but is not a
# second sentence.
_PRIORITY = (
    "timeout",
    "rate_limit",
    "provider",
    "partial",
    "no_data",
    "no_prices",
    "no_metrics",
    "fund_provider",
    "metrics_kept",
    "fund_kept",
    "fund_unavailable",
    "watchlist_empty",
    "prices_refreshed",
    "refreshed",
    "imported",
    "ticker",
)

# Query codes the GET pages may render. The value in the URL is one of
# these keys, never a sentence and never text from the provider.
_NOTICE_TEXT = {
    "imported": ("yahoo.imported", False),
    "refreshed": ("yahoo.refreshed", False),
    "no_data": ("yahoo.no_data", True),
    "no_prices": ("yahoo.no_prices", True),
    "no_metrics": ("yahoo.no_metrics", True),
    "metrics_kept": ("yahoo.metrics_kept", False),
    "fund_kept": ("yahoo.fund_kept", False),
    "fund_unavailable": ("yahoo.fund_unavailable", False),
    "fund_provider": ("yahoo.fund_provider", True),
    "provider": ("yahoo.provider_error", True),
    "partial": ("yahoo.partial", True),
    "rate_limit": ("yahoo.rate_limit", True),
    "timeout": ("yahoo.timeout", True),
    "prices_refreshed": ("yahoo.prices_refreshed", False),
    "watchlist_empty": ("yahoo.watchlist_empty", False),
    "ticker": ("error.ticker", True),
}

_TEXT_ERRORS = {
    "blank": "error.required",
    "too_long": "error.ticker",
    "control_char": "error.control_char",
    "bidi": "error.bidi",
    "surrogate": "error.surrogate",
}

# A failed post echoes the typed ticker so the person can correct it.
# A huge paste is still rejected, and it is not written back in full.
_DISPLAY_LIMIT = 200

_STEP_NOT_FOUND = {
    "company": "no_data",
    "metrics": "no_metrics",
    "prices": "no_prices",
}


def notice_context(code):
    """Return ``(catalog_key, is_error)`` for a known outcome code.

    An empty or unknown code is ``(None, False)``. The query value is
    never placed on the page as text.
    """
    found = _NOTICE_TEXT.get(code)
    if found is None:
        return None, False
    return found


def _classify_provider_error(exc):
    """``rate_limit``, ``timeout``, or ``provider``.

    The walk follows ``__cause__`` (``raise New from Old``) and compares
    each message to the fixed sentences above. It does not read
    ``__context__``, and it does not return the message.
    """
    kind = "provider"
    seen = set()
    stack = [exc]
    while stack:
        current = stack.pop()
        if current is None or id(current) in seen:
            continue
        seen.add(id(current))
        args = getattr(current, "args", ())
        message = args[0] if args and isinstance(args[0], str) else None
        if message in _RATE_LIMIT_MESSAGES:
            return "rate_limit"
        if message == _TIMEOUT_MESSAGE:
            kind = "timeout"
        cause = getattr(current, "__cause__", None)
        if cause is not None:
            stack.append(cause)
    return kind


def noting_collector(inner):
    """Forward calls and remember the kind of a ``ProviderError``.

    The wrapper only gains the capability methods ``inner`` already
    has, so ``isinstance`` checks in fetch-company still see a fund
    collector only when the real one is a fund collector.
    """

    class _Noting:
        def __init__(self, wrapped):
            self._inner = wrapped
            self.kind = None

        def _forward(self, name, *args, **kwargs):
            try:
                return getattr(self._inner, name)(*args, **kwargs)
            except ProviderError as exc:
                self.kind = _classify_provider_error(exc)
                raise

    names = (
        "fetch_company_info",
        "fetch_price_history",
        "fetch_key_metrics",
        "fetch_fund_attributes",
    )
    namespace = {}
    for name in names:
        if not callable(getattr(inner, name, None)):
            continue

        def _bind(method_name):
            def method(self, *args, **kwargs):
                return self._forward(method_name, *args, **kwargs)

            method.__name__ = method_name
            return method

        namespace[name] = _bind(name)
    cls = type("_BoundCollector", (_Noting,), namespace)
    return cls(inner)


def _worst(codes):
    """The outcome the page should name, or None when ``codes`` is empty."""
    chosen = None
    rank = len(_PRIORITY)
    for code in codes:
        if code not in _PRIORITY:
            continue
        position = _PRIORITY.index(code)
        if position < rank:
            chosen = code
            rank = position
    return chosen


def _log_unexpected(exc):
    """Log the class name only. The text may hold a provider body."""
    logger.error("Unexpected %s during a collector import", type(exc).__name__)


def _failure_code(status, noted, step):
    """Map one HTTP failure onto an outcome code. The detail is ignored."""
    if status == 404:
        return _STEP_NOT_FOUND[step]
    if status == 409 and step == "metrics":
        return "metrics_kept"
    if status == 502:
        return noted.kind or "provider"
    return "provider"


def _status_for(code):
    """HTTP status for an outcome that is rendered in place.

    A saved instrument is a redirect, so this map is only for a failure
    that wrote nothing. ``metrics_kept`` and the other mild outcomes
    are not in it: they ride along on the redirect.
    """
    if code in {"no_data", "no_prices", "no_metrics"}:
        return 404
    if code == "ticker":
        return 422
    return 502


@dataclass(frozen=True)
class _Result:
    """What one import or refresh did.

    ``saved`` is True when a company row was written or a price refresh
    finished. A later mild failure can still have ``saved`` True: the
    browser is then sent to the instrument instead of being left on a
    form that looks like nothing happened. ``notice`` is an outcome
    code, not a sentence.
    """

    company_id: int | None
    notice: str
    status: int
    saved: bool


def _validated_ticker(raw):
    """Return ``(normalized, error_key)``. One of the two is None.

    ``clean_text`` rejects a blank, a control character, a bidi mark,
    and a surrogate before ``strip``. ``normalize_ticker`` then strips,
    uppercases, and checks the length and the allowed characters.
    """
    if not isinstance(raw, str):
        return None, "error.ticker"
    try:
        cleaned = clean_text(
            raw,
            field="ticker",
            max_len=TICKER_MAX_LENGTH,
            allow_newlines=False,
        )
    except TextValidationError as exc:
        return None, _TEXT_ERRORS.get(exc.code, "error.invalid")
    try:
        normalized = normalize_ticker(cleaned)
    except ValueError:
        return None, "error.ticker"
    if not isinstance(normalized, str):
        return None, "error.ticker"
    return normalized, None


def _display_ticker(raw):
    """The typed value to put back in the field, capped for the page."""
    if not isinstance(raw, str):
        return ""
    if len(raw) > _DISPLAY_LIMIT:
        return raw[:_DISPLAY_LIMIT]
    return raw


def _fund_code(status, noted):
    """Outcome for the fund-attribute field of a fetch-company response."""
    if status == "kept":
        return "fund_kept"
    if status == "unavailable":
        return "fund_unavailable"
    if status == "provider_error":
        if noted.kind in {"timeout", "rate_limit"}:
            return noted.kind
        return "fund_provider"
    return None


def _call(db, noted, step, function):
    """Run one route function.

    Returns ``(code, value)``. ``code`` is None on success, and
    ``value`` is None on failure. ``HTTPException.detail`` is not read,
    so a provider body folded into the fixed 502 sentence cannot reach
    the page from here.
    """
    try:
        value = function()
    except ValidationError:
        # A provider payload that failed validation includes the
        # provider's values in its text. The route normally turns that
        # into HTTP 502 before it escapes. If one still reaches here,
        # it is a provider failure and the text is not kept.
        db.rollback()
        return "provider", None
    except HTTPException as exc:
        db.rollback()
        return _failure_code(exc.status_code, noted, step), None
    except Exception as exc:
        db.rollback()
        _log_unexpected(exc)
        return "provider", None
    return None, value


def _stop_early(code):
    """True when another collector call would hit the same wall."""
    return code in {"timeout", "rate_limit"}


def _after_save(code):
    """Rename a generic provider failure once the company row exists.

    The total-failure sentence is for a fetch that stored nothing.
    After the company is saved, the same failure is a partial save.
    A rate limit, a deadline, and a missing-data code keep their own
    sentences.
    """
    if code == "provider":
        return "partial"
    return code


def _collect(db, collector, ticker, *, company_id, prices_only, success):
    """Run the collector steps and return one ``_Result``.

    A full import or refresh asks for the company, then TTM metrics
    when the stored type is ``STOCK``, then prices. A watchlist refresh
    asks for prices only. A rate limit or a deadline stops the later
    steps, because another call would hit the same wall.
    """
    noted = noting_collector(collector)
    if prices_only:
        code, _value = _call(
            db,
            noted,
            "prices",
            lambda: refresh_prices(company_id, db, noted),
        )
        if code is None:
            return _Result(company_id, "prices_refreshed", 200, True)
        return _Result(company_id, code, _status_for(code), False)

    try:
        payload = FetchCompanyRequest(ticker=ticker)
    except ValidationError:
        return _Result(None, "ticker", 422, False)

    code, response = _call(
        db,
        noted,
        "company",
        lambda: fetch_company_data(payload, db, noted),
    )
    if code is not None:
        return _Result(company_id, code, _status_for(code), False)
    if response is None or response.company_id is None:
        return _Result(None, "provider", 502, False)

    company_id = response.company_id
    notices = []
    fund = _fund_code(response.fund_attributes, noted)
    if fund is not None:
        notices.append(fund)
        if _stop_early(fund):
            return _Result(company_id, fund, 200, True)

    if response.instrument_type == "STOCK":
        noted.kind = None
        metrics_code, _metrics = _call(
            db,
            noted,
            "metrics",
            lambda: fetch_financial_metrics(payload, db, noted),
        )
        if metrics_code is not None:
            metrics_code = _after_save(metrics_code)
            notices.append(metrics_code)
            if _stop_early(metrics_code):
                return _Result(
                    company_id, _worst(notices) or metrics_code, 200, True
                )

    noted.kind = None
    prices_code, _prices = _call(
        db,
        noted,
        "prices",
        lambda: refresh_prices(company_id, db, noted),
    )
    if prices_code is not None:
        notices.append(_after_save(prices_code))
    chosen = _worst(item for item in notices if item)
    return _Result(company_id, chosen or success, 200, True)


def _render_form(request, *, ticker, ticker_error, code, status):
    """The import form, with the typed ticker and at most one message."""
    if ticker_error:
        key, is_error = ticker_error, True
    elif code:
        key, is_error = notice_context(code)
    else:
        key, is_error = None, False
    return with_ui_headers(
        render(
            request,
            "yahoo_import.html",
            status_code=status,
            ticker=_display_ticker(ticker),
            ticker_error=ticker_error,
            notice_key=key,
            notice_error=is_error,
        )
    )


def _render_detail(request, db, company_id, code, status):
    """The instrument page with one outcome message."""
    page = get_instrument(db, company_id)
    if page is None:
        return not_found(request)
    key, is_error = notice_context(code)
    return detail_page(
        request,
        db,
        page,
        status_code=status,
        notice_key=key,
        notice_error=is_error,
    )


def _return_path(next_value, fallback):
    """A path under /ui to send the browser to, with no query.

    ``safe_next`` drops another site, a scheme, and the language
    route. The outcome code is added by the caller, so a query on
    ``next`` is not kept.
    """
    if not isinstance(next_value, str) or not next_value.strip():
        return fallback
    return urlsplit(safe_next(next_value)).path


def _redirect(path, code):
    return see_other(f"{path}?notice={code}")


@router.get("/import", include_in_schema=False)
def import_form(request: Request):
    """The ticker form. Nothing is fetched on GET."""
    return _render_form(
        request, ticker="", ticker_error=None, code=None, status=200
    )


@router.post("/import", include_in_schema=False)
def import_instrument(
    request: Request,
    ticker: str = Form(""),
    db: Session = Depends(get_db),
    collector=Depends(get_collector),
):
    """Fetch the company, stock metrics, and prices for one ticker.

    An invalid ticker is 422 and the form is shown again. No data is
    404. A provider failure, rate limit, or deadline before anything
    is stored is 502. The page shows a catalog sentence and never the
    provider's own text. Once the company is stored, a later failure
    is a 303 to the detail page. A generic provider failure then says
    the save was partial. A rate limit or a deadline still uses its
    own sentence and stops the later calls.
    """
    normalized, error = _validated_ticker(ticker)
    if error is not None:
        return _render_form(
            request,
            ticker=ticker,
            ticker_error=error,
            code=None,
            status=422,
        )
    result = _collect(
        db,
        collector,
        normalized,
        company_id=None,
        prices_only=False,
        success="imported",
    )
    if not result.saved or result.company_id is None:
        return _render_form(
            request,
            ticker=ticker,
            ticker_error=None,
            code=result.notice,
            status=result.status,
        )
    return _redirect(f"/ui/instruments/{result.company_id}", result.notice)


@router.post("/instruments/{raw_id}/refresh", include_in_schema=False)
def refresh_instrument(
    request: Request,
    raw_id: str,
    next: str = Form(""),
    db: Session = Depends(get_db),
    collector=Depends(get_collector),
):
    """Refresh one instrument the same way an import does.

    The company must already exist. A failure before anything is
    written renders this page again with the outcome. A saved refresh
    redirects, so a browser reload does not fetch a second time.
    """
    parsed = instrument_id(raw_id)
    if parsed is None:
        return not_found(request)
    company = CompanyRepository(db).get_by_id(parsed)
    if company is None:
        return not_found(request)
    result = _collect(
        db,
        collector,
        company.ticker,
        company_id=company.id,
        prices_only=False,
        success="refreshed",
    )
    if not result.saved:
        return _render_detail(
            request, db, company.id, result.notice, result.status
        )
    target = result.company_id or company.id
    path = _return_path(next, f"/ui/instruments/{target}")
    return _redirect(path, result.notice)


@router.post("/watchlist/refresh", include_in_schema=False)
def refresh_watchlist(
    request: Request,
    next: str = Form(""),
    db: Session = Depends(get_db),
    collector=Depends(get_collector),
):
    """Refresh prices for every watchlist row. Companies and metrics stay.

    One rate limit or deadline stops the rest of the list. The browser
    is always redirected back, including when the list is empty.
    """
    items = WatchlistRepository(db).list_items()
    codes = []
    for item in items:
        result = _collect(
            db,
            collector,
            "",
            company_id=item.company_id,
            prices_only=True,
            success="prices_refreshed",
        )
        codes.append(result.notice)
        if _stop_early(result.notice):
            break
    code = _worst(codes) or "watchlist_empty"
    path = _return_path(next, "/ui/watchlist")
    return _redirect(path, code)
