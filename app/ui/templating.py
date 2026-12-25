"""Jinja2 environment for /ui.

Autoescape stays on. Starlette enables it for ``.html`` templates.
Pages pass catalog lookups and formatters into the context. They do
not mark data as safe.
"""

import re
from pathlib import Path

from fastapi.templating import Jinja2Templates

from app.ui.catalog import (
    DEFAULT_LANGUAGE,
    LANGUAGE_COOKIE,
    SUPPORTED_LANGUAGES,
    translate,
)
from app.ui.formatting import (
    format_change,
    format_date,
    format_day,
    format_decimal,
    format_local_date,
    format_local_datetime,
    format_number,
    format_price,
    format_ter_percent,
)

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))


class MessageCatalog:
    """``{{ t['missing'] }}`` in a template.

    ``__getitem__`` calls ``translate``, so a missing English key
    falls back to Polish while the page is rendering.
    """

    def __init__(self, language):
        self.language = language

    def __getitem__(self, key):
        return translate(self.language, key)


def resolve_language(request):
    """Read the language cookie. Anything else is Polish."""
    value = request.cookies.get(LANGUAGE_COOKIE, "")
    if value in SUPPORTED_LANGUAGES:
        return value
    return DEFAULT_LANGUAGE


def active_nav(path):
    """Primary nav key for a ``/ui`` path.

    Watchlist and import have their own items; other pages mark
    Instruments.
    """
    if path == "/ui/watchlist" or path.startswith("/ui/watchlist/"):
        return "watchlist"
    if path == "/ui/import" or path.startswith("/ui/import/"):
        return "import"
    return "instruments"


def search_query(request):
    """Header search value from a GET ``q``, otherwise empty."""
    if request.method.upper() != "GET":
        return ""
    return request.query_params.get("q", "")


# POST /ui/companies/{id}/edit and .../delete already have a GET at
# the same path. The create actions do not: the empty forms live at
# /new.
_COMPANY_FORM = re.compile(
    r"^/ui/companies/(?P<company_id>[^/]+)/(?:edit|delete)$"
)
_METRICS_CREATE = re.compile(r"^/ui/companies/(?P<company_id>[^/]+)/metrics$")
_METRICS_FORM = re.compile(
    r"^/ui/companies/(?P<company_id>[^/]+)/metrics/"
    r"(?P<metrics_id>[^/]+)/(?:edit|delete)$"
)
# The "Nowa notatka" field lives in the research panel, so a note add
# returns to the panel. A note's inline edit form and delete question
# have a GET at the same path.
_NOTE_CREATE = re.compile(r"^/ui/companies/(?P<company_id>[^/]+)/notes$")
_NOTE_FORM = re.compile(
    r"^/ui/companies/(?P<company_id>[^/]+)/notes/"
    r"(?P<note_id>[^/]+)/(?:edit|delete)$"
)
# A new thesis has its empty form at .../theses/new. Close and reopen
# are one-click buttons with no form of their own, so they return to
# the panel. A thesis's inline edit form and delete question have a
# GET at the same path.
_THESIS_CREATE = re.compile(r"^/ui/companies/(?P<company_id>[^/]+)/theses$")
_THESIS_STATUS = re.compile(
    r"^/ui/companies/(?P<company_id>[^/]+)/theses/"
    r"(?P<thesis_id>[^/]+)/(?:close|reopen)$"
)
_THESIS_FORM = re.compile(
    r"^/ui/companies/(?P<company_id>[^/]+)/theses/"
    r"(?P<thesis_id>[^/]+)/(?:edit|delete)$"
)
# Create and edit of fund attributes are the same path for GET and
# POST, the same way a company edit is. A 422 must not send the
# language switch to a URL that only accepts POST.
_FUND_FORM = re.compile(
    r"^/ui/companies/(?P<company_id>[^/]+)/fund-attributes/"
    r"(?:new|edit|delete)$"
)
_IMPORT_REFRESH = re.compile(r"^/ui/instruments/(?P<raw_id>[^/]+)/refresh$")


def _path_with_query(path, query):
    """Join a path and a raw query string. The query has no ``?``."""
    if query:
        return f"{path}?{query}"
    return path


def _get_form_for_post(path):
    """Return the GET form for a POST path, or None.

    ``POST /ui/companies`` inserts a company. The blank form is
    ``GET /ui/companies/new``. ``POST /ui/companies/{id}/metrics``
    inserts a period. That form is ``GET .../metrics/new``.
    ``POST /ui/companies/{id}/notes`` adds a note from the research
    panel, ``GET .../research``. ``POST .../theses`` adds a thesis from
    its form, ``GET .../theses/new``. Closing or reopening a thesis
    returns to the panel. Edit and delete are the same path for GET
    and POST.
    """
    if path == "/ui/companies":
        return "/ui/companies/new"
    # The import form is the same path for GET and POST. A failed
    # import must not send the language switch to a URL that only
    # accepts POST. A refresh returns to the page that shows the row.
    if path == "/ui/import":
        return path
    if path == "/ui/watchlist/refresh":
        return "/ui/watchlist"
    refreshed = _IMPORT_REFRESH.match(path)
    if refreshed is not None:
        return f"/ui/instruments/{refreshed.group('raw_id')}"
    created = _METRICS_CREATE.match(path)
    if created is not None:
        company_id = created.group("company_id")
        return f"/ui/companies/{company_id}/metrics/new"
    thesis_added = _THESIS_CREATE.match(path)
    if thesis_added is not None:
        company_id = thesis_added.group("company_id")
        return f"/ui/companies/{company_id}/theses/new"
    for pattern in (_NOTE_CREATE, _THESIS_STATUS):
        panel_action = pattern.match(path)
        if panel_action is not None:
            company_id = panel_action.group("company_id")
            return f"/ui/companies/{company_id}/research"
    if any(
        pattern.match(path)
        for pattern in (
            _COMPANY_FORM,
            _METRICS_FORM,
            _NOTE_FORM,
            _THESIS_FORM,
            _FUND_FORM,
        )
    ):
        return path
    return None


def _drop_unknown_notice(query):
    """Drop a ``notice`` value the page will not render.

    The language switch copies the query into a hidden field. An
    unknown notice is not a catalog key. Leaving it there would echo
    the caller's text, including markup. A known code stays.
    """
    if not query or "notice" not in query:
        return query
    from urllib.parse import parse_qsl, urlencode

    from app.ui.yahoo_import import notice_context

    pairs = parse_qsl(query, keep_blank_values=True)
    kept = []
    changed = False
    for key, value in pairs:
        if key == "notice" and notice_context(value)[0] is None:
            changed = True
            continue
        kept.append((key, value))
    if not changed:
        return query
    return urlencode(kept)


def language_next_path(request):
    """Path the language buttons can open with a GET.

    A page loaded with GET returns to that URL, including the query.
    A page rendered from a POST (a 422 or a 400) was built at the
    form action. Some of those actions do not accept GET, so opening
    them is a 405. The switch names the GET form instead. A POST
    with no form to return to uses ``/ui``. An unknown ``notice``
    is removed so the hidden field does not echo it.
    """
    path = request.url.path
    query = _drop_unknown_notice(request.url.query)
    if request.method.upper() == "GET":
        return _path_with_query(path, query)
    form = _get_form_for_post(path)
    if form is None:
        return "/ui"
    return _path_with_query(form, query)


def render(request, template_name, *, status_code=200, **extra):
    """Render one template with the shared page context."""
    language = resolve_language(request)
    context = {
        "language": language,
        "t": MessageCatalog(language),
        "format_number": format_number,
        "format_ter_percent": format_ter_percent,
        "format_date": format_date,
        "format_day": format_day,
        "format_decimal": format_decimal,
        "format_local_datetime": format_local_datetime,
        "format_local_date": format_local_date,
        "format_price": format_price,
        "format_change": format_change,
        "next_path": language_next_path(request),
        "active_nav": active_nav(request.url.path),
        "search_query": search_query(request),
    }
    context.update(extra)
    return templates.TemplateResponse(
        request,
        template_name,
        context,
        status_code=status_code,
    )
