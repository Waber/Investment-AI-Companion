"""Create synthetic fixtures through an isolated loopback HTTP API,
or into a sqlite file for the local /ui demo.

Dry run is the default. Loopback alone does not prove database isolation.
Existing rows are never updated or deleted. Runs are not atomic: concurrent
runs can conflict, and HTTP failures can leave successful writes behind.
Review the error, then rerun to discover persisted rows and resume; there is
no rollback or cleanup. A timed-out POST may have persisted without a reply.

``--database-url`` writes a sqlite file and does not read or change the
personal ``DATABASE_URL`` default. Any non-sqlite URL is refused, so this
command cannot be pointed at the personal PostgreSQL database.
"""

import argparse
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib import request as http
from urllib.parse import parse_qs, quote, urlsplit

from scripts.smoke_demo import NoRedirect, loopback_base

FIXTURE_PATH = (
    Path(__file__)
    .resolve()
    .parents[1]
    .joinpath(
        "fixtures",
        "demo-v1.json",
    )
)
FIXTURE_V2_PATH = FIXTURE_PATH.with_name("demo-v2.json")
MARKER = "[IAC-DEMO-V1]"
MARKER_V2 = "[IAC-DEMO-V2]"
# The price route is not paged. One GET returns one source. The seeder
# names the fixture marker so a second seed can see its own rows.
PRICES = "/api/v1/instruments/{instrument_id}/prices"
ATTRIBUTES = "/api/v1/instruments/{instrument_id}/fund-attributes"
COMPANIES = "/api/v1/companies/"
METRICS = "/api/v1/financial-metrics/"
COMPANY_FIELDS = {
    "name",
    "ticker",
    "description",
    "website",
    "country",
    "exchange",
    "currency",
    "sector",
    "industry",
}
METRIC_FIELDS = {
    "revenue",
    "net_income",
    "total_assets",
    "total_liabilities",
    "total_equity",
    "roe",
    "roa",
    "gross_margin",
    "net_margin",
    "current_ratio",
    "quick_ratio",
    "debt_to_equity",
    "debt_to_assets",
    "asset_turnover",
    "inventory_turnover",
    "revenue_growth",
    "net_income_growth",
    "pe_ratio",
    "pb_ratio",
    "ev_ebitda",
}
COMPANY_FIELDS_V2 = COMPANY_FIELDS | {"instrument_type"}
PRICE_FIELDS = {
    "date",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "currency",
    "source",
    "retrieved_at",
}
INSTRUMENT_TYPES = {"STOCK", "ETF", "ETC"}
# The file records source demo. The seeder does not POST that key.
# The write model ignores it, and the header or the sqlite client
# sets the stored source.
ATTRIBUTE_FIELDS = {
    "issuer",
    "underlying",
    "ter",
    "domicile",
    "replication_method",
    "distribution_policy",
    "aum",
    "aum_currency",
    "aum_as_of",
    "as_of",
    "source",
}


class SeedError(RuntimeError):
    """Validation, collision or HTTP failure, with any confirmed progress."""

    def __init__(self, message, summary=None):
        super().__init__(message)
        self.summary = summary


OLDER_DEMO_FILE_MESSAGE = (
    "This SQLite file has tables and no alembic_version, so an older "
    "demo built it. Nothing was changed. Delete the file, or run "
    "`python -m scripts.run_demo` without --keep, to build it again."
)

DRY_RUN_OLDER_REVISION_MESSAGE = (
    "This SQLite file is at an older Alembic revision. A dry run does "
    "not upgrade it. Nothing was changed. Run the seed again with "
    "--apply: it upgrades the demo file, then seeds it."
)

REVISION_WITHOUT_TABLES_MESSAGE = (
    "This SQLite file records an Alembic revision and has no tables. "
    "Nothing was changed. Delete the file, or run "
    "`python -m scripts.run_demo` without --keep, to build it again."
)

EMPTY_VERSION_TABLE_MESSAGE = (
    "This SQLite file has current tables and an alembic_version table "
    "with no revision in it. Nothing was changed. Delete the file, or "
    "run `python -m scripts.run_demo` without --keep, to build it again."
)

NEWER_DEMO_FILE_MESSAGE = (
    "This SQLite file records an Alembic revision that this version of "
    "the code does not have, so a newer version of the code built it. "
    "Nothing was changed. Switch to that version of the code, or run "
    "`python -m scripts.run_demo` without --keep to build it again."
)


class HttpClient:
    """Standard-library JSON client with no proxies or redirect following."""

    def __init__(self, base_url):
        self.base_url = loopback_base(base_url)
        self.opener = http.build_opener(http.ProxyHandler({}), NoRedirect())

    def request(self, method, path, payload=None):
        if method not in {"GET", "POST"}:
            raise ValueError("Seeder only supports GET and POST")
        data = (
            None
            if payload is None
            else json.dumps(payload, allow_nan=False).encode("utf-8")
        )
        headers = {"Content-Type": "application/json"}
        # Company, metric, and fund-attribute creates. The header is
        # the HMAC of SECRET_KEY, not a source the caller picks.
        # Price posts do not send it. GET does not send it.
        if method == "POST" and _demo_seed_path(urlsplit(path).path):
            from app.core.config import settings
            from app.demo_seed_auth import DEMO_SEED_HEADER, demo_seed_token

            headers[DEMO_SEED_HEADER] = demo_seed_token(settings.SECRET_KEY)
        request = http.Request(
            self.base_url + path,
            data=data,
            method=method,
            headers=headers,
        )
        with self.opener.open(request, timeout=10) as response:
            expected = 200 if method == "GET" else 201
            if response.status != expected:
                raise RuntimeError(f"{method} {path}: HTTP {response.status}")
            return json.loads(response.read())


def load_fixture():
    """Read the demo-v1 fixture beside the repository's scripts."""
    with FIXTURE_PATH.open(encoding="utf-8") as source:
        return json.load(source)


def load_demo_v2():
    """Read the demo-v2 fixture (instruments, metrics, and prices)."""
    with FIXTURE_V2_PATH.open(encoding="utf-8") as source:
        return json.load(source)


def fixture_by_name(name):
    """Return the fixture dict for ``demo-v1`` or ``demo-v2``."""
    if name == "demo-v1":
        return load_fixture()
    if name == "demo-v2":
        return load_demo_v2()
    raise ValueError("fixture must be demo-v1 or demo-v2")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _period_key(row, *, naive_is_utc=False):
    """Return ``(period_type, utc_isoformat)`` for one metrics row.

    Fixture rows must include an offset. Rows read from the API may be
    naive when SQLite dropped the offset; those callers pass
    ``naive_is_utc=True`` so the naive clock is treated as UTC and a
    second ``--apply`` skips the row instead of inserting a duplicate.
    """
    period_type, period_end = row["period_type"], row["period_end"]
    _require(
        isinstance(period_type, str) and bool(period_type.strip()),
        "period_type must be a nonempty string",
    )
    _require(isinstance(period_end, str), "period_end must be an ISO string")
    instant = datetime.fromisoformat(period_end.replace("Z", "+00:00"))
    if instant.utcoffset() is None:
        _require(naive_is_utc, "period_end must be timezone aware")
        instant = instant.replace(tzinfo=timezone.utc)
    return period_type, instant.astimezone(timezone.utc).isoformat()


def validate_fixture(fixture):
    """Reject invalid manifests before HTTP requests, without model imports."""
    try:
        _require(isinstance(fixture, dict), "fixture must be an object")
        _require(
            set(fixture) == {"version", "marker", "companies"},
            "fixture requires version, marker and companies",
        )
        _require(
            type(fixture["version"]) is int and fixture["version"] == 1,
            "fixture version must be 1",
        )
        _require(fixture["marker"] == MARKER, f"marker must be {MARKER}")
        _require(
            isinstance(fixture["companies"], list),
            "companies must be a list",
        )
        tickers = set()
        for entry in fixture["companies"]:
            entry_fields = {"company", "metrics"}
            _require(
                isinstance(entry, dict) and set(entry) == entry_fields,
                "each entry requires company and metrics",
            )
            company = entry["company"]
            _require(
                isinstance(company, dict) and set(company) == COMPANY_FIELDS,
                "company has missing or unknown fields",
            )
            for field, value in company.items():
                nullable = field not in {"name", "ticker", "description"}
                _require(
                    (nullable and value is None)
                    or (isinstance(value, str) and bool(value.strip())),
                    f"company {field} must be a nonempty string"
                    + (" or null" if nullable else ""),
                )
            ticker = company["ticker"]
            _require(
                re.fullmatch(r"DEMO_[A-Z0-9_]+", ticker) is not None
                and len(ticker) <= 20,
                "ticker must use reserved DEMO_* namespace (max 20 chars)",
            )
            _require(ticker not in tickers, f"duplicate ticker: {ticker}")
            tickers.add(ticker)
            _require(
                company["description"].startswith(MARKER),
                f"{ticker}: description must start with {MARKER}",
            )
            if company["website"] is not None:
                url = urlsplit(company["website"])
                _require(
                    url.scheme in {"http", "https"} and bool(url.hostname),
                    f"{ticker}: website must be an HTTP(S) URL",
                )
                _require(
                    url.port is None or url.port > 0,
                    "invalid website port",
                )
            _require(
                isinstance(entry["metrics"], list),
                "metrics must be a list",
            )
            keys = set()
            for row in entry["metrics"]:
                _require(isinstance(row, dict), "metric must be an object")
                required = {"period_end", "period_type"}
                fields = set(row)
                _require(
                    required <= fields <= METRIC_FIELDS | required,
                    "metric has missing or unknown fields",
                )
                key = _period_key(row)
                _require(key not in keys, f"{ticker}: duplicate period: {key}")
                keys.add(key)
                for field in METRIC_FIELDS & row.keys():
                    value = row[field]
                    if value is None:
                        continue
                    _require(
                        type(value) in {int, float} and math.isfinite(value),
                        f"{ticker}: {field} must be finite numeric or null",
                    )
    except (KeyError, TypeError, ValueError, OverflowError) as error:
        raise SeedError(f"Invalid fixture: {error}") from error


def _pages(client, path):
    skip = 0
    while True:
        rows = client.request("GET", f"{path}?skip={skip}&limit=100")
        _require(isinstance(rows, list), f"{path}: expected a list")
        yield from rows
        if len(rows) < 100:
            return
        skip += 100


def _row_id(row):
    value = row["id"]
    _require(type(value) is int and value > 0, "API returned invalid row ID")
    return value


def _summary(items, apply, kinds=("companies", "metrics")):
    result = {"dry_run": not apply, "items": items}
    for kind in kinds:
        statuses = [item["status"] for item in items if item["kind"] == kind]
        result[kind] = {
            status: statuses.count(status)
            for status in ("created", "skipped", "pending")
        }
    return result


def _iso_date(value):
    """Parse ``YYYY-MM-DD``. A datetime string is not a session date."""
    _require(isinstance(value, str), "date must be an ISO date")
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as error:
        raise ValueError("date must be an ISO date") from error
    return parsed


def _aware_retrieved_at(value):
    _require(isinstance(value, str), "retrieved_at must be an ISO string")
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    _require(
        instant.utcoffset() is not None,
        "retrieved_at must be timezone aware",
    )
    return instant.astimezone(timezone.utc)


def _finite_or_null(value, label):
    if value is None:
        return
    _require(
        type(value) in {int, float}
        and not isinstance(value, bool)
        and math.isfinite(value),
        f"{label} must be finite numeric or null",
    )


def validate_fixture_v2(fixture):
    """Reject an invalid demo-v2 manifest before any write.

    Like ``validate_fixture``, this does not import the application
    models. The scenario rules (stale series, missing series, mixed
    currencies) live in the fixture test. This function checks the
    shape: the marker on every company and every price, and a price
    key that the seeder can skip on a second run.
    """
    try:
        _require(isinstance(fixture, dict), "fixture must be an object")
        _require(
            set(fixture) == {"version", "marker", "as_of", "companies"},
            "fixture requires version, marker, as_of and companies",
        )
        _require(
            type(fixture["version"]) is int and fixture["version"] == 2,
            "fixture version must be 2",
        )
        _require(
            fixture["marker"] == MARKER_V2,
            f"marker must be {MARKER_V2}",
        )
        _iso_date(fixture["as_of"])
        _require(
            isinstance(fixture["companies"], list),
            "companies must be a list",
        )
        tickers = set()
        for entry in fixture["companies"]:
            _require(
                isinstance(entry, dict)
                and set(entry)
                == {"company", "metrics", "prices", "attributes"},
                "each entry requires company, metrics, prices and attributes",
            )
            company = entry["company"]
            _require(
                isinstance(company, dict)
                and set(company) == COMPANY_FIELDS_V2,
                "company has missing or unknown fields",
            )
            for field, value in company.items():
                if field == "instrument_type":
                    _require(
                        value in INSTRUMENT_TYPES,
                        "instrument_type must be STOCK, ETF, or ETC",
                    )
                    continue
                nullable = field not in {"name", "ticker", "description"}
                _require(
                    (nullable and value is None)
                    or (isinstance(value, str) and bool(value.strip())),
                    f"company {field} must be a nonempty string"
                    + (" or null" if nullable else ""),
                )
            ticker = company["ticker"]
            _require(
                re.fullmatch(r"DEMO_[A-Z0-9_]+", ticker) is not None
                and len(ticker) <= 20,
                "ticker must use reserved DEMO_* namespace (max 20 chars)",
            )
            _require(ticker not in tickers, f"duplicate ticker: {ticker}")
            tickers.add(ticker)
            _require(
                company["description"].startswith(MARKER_V2),
                f"{ticker}: description must start with {MARKER_V2}",
            )
            _require(
                len(company["currency"]) == 3
                and company["currency"].isalpha(),
                f"{ticker}: currency must be three letters",
            )
            if company["website"] is not None:
                url = urlsplit(company["website"])
                _require(
                    url.scheme in {"http", "https"} and bool(url.hostname),
                    f"{ticker}: website must be an HTTP(S) URL",
                )
            _validate_attributes(
                ticker, company["instrument_type"], entry["attributes"]
            )
            _require(
                isinstance(entry["metrics"], list),
                "metrics must be a list",
            )
            metric_keys = set()
            for row in entry["metrics"]:
                _require(isinstance(row, dict), "metric must be an object")
                required = {"period_end", "period_type"}
                fields = set(row)
                _require(
                    required <= fields <= METRIC_FIELDS | required,
                    "metric has missing or unknown fields",
                )
                key = _period_key(row)
                _require(
                    key not in metric_keys,
                    f"{ticker}: duplicate period: {key}",
                )
                metric_keys.add(key)
                for field in METRIC_FIELDS & row.keys():
                    _finite_or_null(row[field], f"{ticker}: {field}")
            _require(
                isinstance(entry["prices"], list),
                "prices must be a list",
            )
            price_keys = set()
            for row in entry["prices"]:
                _require(isinstance(row, dict), "price must be an object")
                _require(
                    set(row) == PRICE_FIELDS,
                    "price has missing or unknown fields",
                )
                _iso_date(row["date"])
                _aware_retrieved_at(row["retrieved_at"])
                for field in ("open", "high", "low", "close"):
                    _finite_or_null(row[field], f"{ticker}: {field}")
                volume = row["volume"]
                if volume is not None:
                    _require(
                        type(volume) is int and volume >= 0,
                        f"{ticker}: volume must be a non-negative "
                        "integer or null",
                    )
                _require(
                    row["currency"] == company["currency"],
                    f"{ticker}: price currency must match the instrument",
                )
                _require(
                    row["source"] == MARKER_V2,
                    f"{ticker}: price source must be {MARKER_V2}",
                )
                if row["high"] is not None and row["low"] is not None:
                    _require(
                        row["high"] >= row["low"],
                        f"{ticker}: high must be greater than or equal "
                        "to low",
                    )
                key = (row["date"], row["source"])
                _require(
                    key not in price_keys,
                    f"{ticker}: duplicate price: {key}",
                )
                price_keys.add(key)
    except (KeyError, TypeError, ValueError, OverflowError) as error:
        raise SeedError(f"Invalid fixture: {error}") from error


def _demo_seed_path(path):
    """True when this POST may carry the demo-seed header.

    Company, metric, and fund-attribute creates. Price posts do not.
    GET does not. The header is not a source the body can choose.
    """
    if path in {COMPANIES, METRICS}:
        return True
    prefix = "/api/v1/instruments/"
    suffix = "/fund-attributes"
    if not path.startswith(prefix) or not path.endswith(suffix):
        return False
    middle = path.removeprefix(prefix).removesuffix(suffix)
    return middle.isdigit()


def _validate_attributes(ticker, instrument_type, attributes):
    """A stock has no attributes. An ETF or ETC has one snapshot.

    ``source`` in the file is the word ``demo``. TER may be null.
    A null TER is not written as zero. AUM, when present, has a
    currency and its own as-of date.
    """
    if instrument_type == "STOCK":
        _require(
            attributes is None,
            f"{ticker}: a stock has no fund attributes",
        )
        return
    _require(
        isinstance(attributes, dict) and set(attributes) == ATTRIBUTE_FIELDS,
        f"{ticker}: attributes have missing or unknown fields",
    )
    _require(
        attributes["source"] == "demo",
        f"{ticker}: attribute source must be demo",
    )
    _iso_date(attributes["as_of"])
    if attributes["aum_as_of"] is not None:
        _iso_date(attributes["aum_as_of"])
    _finite_or_null(attributes["ter"], f"{ticker}: ter")
    if attributes["ter"] is not None:
        _require(attributes["ter"] >= 0, f"{ticker}: ter must not be negative")
    _finite_or_null(attributes["aum"], f"{ticker}: aum")
    if attributes["aum"] is None:
        _require(
            attributes["aum_currency"] is None
            and attributes["aum_as_of"] is None,
            f"{ticker}: aum currency and aum_as_of require aum",
        )
    else:
        _require(
            attributes["aum"] >= 0,
            f"{ticker}: aum must not be negative",
        )
        currency = attributes["aum_currency"]
        _require(
            isinstance(currency, str)
            and len(currency) == 3
            and currency.isalpha(),
            f"{ticker}: aum_currency must be three letters",
        )
        _require(
            attributes["aum_as_of"] is not None,
            f"{ticker}: aum requires an as-of date",
        )
    for field in ("issuer", "underlying", "domicile", "replication_method"):
        value = attributes[field]
        _require(
            value is None or (isinstance(value, str) and bool(value.strip())),
            f"{ticker}: {field} must be a nonempty string or null",
        )
    policy = attributes["distribution_policy"]
    _require(
        policy is None or (isinstance(policy, str) and bool(policy.strip())),
        f"{ticker}: distribution_policy must be a nonempty string or null",
    )


def _attributes_path(instrument_id):
    return ATTRIBUTES.format(instrument_id=instrument_id)


def _attribute_payload(attributes):
    """The write body. ``source`` stays in the file and off the POST."""
    return {key: value for key, value in attributes.items() if key != "source"}


def seed_demo_v2(fixture, client, *, apply=False):
    """Seed demo-v2 companies, metrics, and prices. Never overwrite.

    The skip key for a price is the session date plus the source.
    A second run inserts nothing when those rows are already stored.
    Existing rows are not updated, including a bar whose close was
    edited after the first seed.
    """
    validate_fixture_v2(fixture)
    items, plans = [], []
    for entry in fixture["companies"]:
        ticker = entry["company"]["ticker"]
        company_item = {
            "kind": "companies",
            "ticker": ticker,
            "status": "pending",
            "id": None,
        }
        items.append(company_item)
        metric_items = []
        for row in entry["metrics"]:
            period_type, period_end = _period_key(row)
            item = {
                "kind": "metrics",
                "ticker": ticker,
                "status": "pending",
                "id": None,
                "company_id": None,
                "period_type": period_type,
                "period_end": period_end,
            }
            items.append(item)
            metric_items.append(item)
        price_items = []
        for row in entry["prices"]:
            item = {
                "kind": "prices",
                "ticker": ticker,
                "status": "pending",
                "id": None,
                "company_id": None,
                "date": row["date"],
                "source": row["source"],
            }
            items.append(item)
            price_items.append(item)
        attribute_item = None
        if entry["attributes"] is not None:
            attribute_item = {
                "kind": "attributes",
                "ticker": ticker,
                "status": "pending",
                "id": None,
                "company_id": None,
            }
            items.append(attribute_item)
        plans.append(
            (entry, company_item, metric_items, price_items, attribute_item)
        )

    kinds = ("companies", "metrics", "prices", "attributes")
    try:
        wanted = {entry["company"]["ticker"] for entry in fixture["companies"]}
        existing = {}
        for row in _pages(client, COMPANIES):
            ticker = row["ticker"]
            if ticker not in wanted:
                continue
            _require(
                ticker not in existing,
                f"Conflict: ambiguous ticker {ticker}",
            )
            _require(
                isinstance(row.get("description"), str)
                and row["description"].startswith(fixture["marker"]),
                f"Conflict: {ticker} lacks demo marker; no overwrite allowed",
            )
            existing[ticker] = row

        for (
            entry,
            company_item,
            metric_items,
            price_items,
            attribute_item,
        ) in plans:
            company = existing.get(company_item["ticker"])
            if company is None:
                continue
            company_id = _row_id(company)
            company_item.update(status="skipped", id=company_id)
            existing_metrics = {}
            path = f"{METRICS}company/{company_id}"
            for row in _pages(client, path):
                _require(
                    row["company_id"] == company_id,
                    "Metrics company mismatch",
                )
                key = _period_key(row, naive_is_utc=True)
                _require(
                    key not in existing_metrics,
                    f"Conflict: ambiguous metric for "
                    f"{company_item['ticker']}: {key}",
                )
                existing_metrics[key] = _row_id(row)
            for item in metric_items:
                item["company_id"] = company_id
                key = item["period_type"], item["period_end"]
                if key in existing_metrics:
                    item.update(status="skipped", id=existing_metrics[key])
            existing_prices = {}
            # The list defaults to one source. Ask for the fixture
            # marker so a newer refresh does not hide these rows.
            price_path = _prices_path(company_id, MARKER_V2)
            price_rows = client.request("GET", price_path)
            _require(isinstance(price_rows, list), "prices: expected a list")
            for row in price_rows:
                _require(
                    row["instrument_id"] == company_id,
                    "Price instrument mismatch",
                )
                key = (row["date"], row["source"])
                _require(
                    key not in existing_prices,
                    f"Conflict: ambiguous price for "
                    f"{company_item['ticker']}: {key}",
                )
                existing_prices[key] = _row_id(row)
            for item in price_items:
                item["company_id"] = company_id
                key = (item["date"], item["source"])
                if key in existing_prices:
                    item.update(status="skipped", id=existing_prices[key])
            if attribute_item is not None:
                attribute_item["company_id"] = company_id
                current = client.request("GET", _attributes_path(company_id))
                if current is not None:
                    _require(
                        isinstance(current, dict),
                        "attributes: expected an object or null",
                    )
                    attribute_item.update(
                        status="skipped", id=_row_id(current)
                    )

        if apply:
            for (
                entry,
                company_item,
                metric_items,
                price_items,
                attribute_item,
            ) in plans:
                if company_item["status"] == "pending":
                    row = client.request("POST", COMPANIES, entry["company"])
                    company_item.update(status="created", id=_row_id(row))
                company_id = company_item["id"]
                for item in metric_items:
                    item["company_id"] = company_id
                for payload, item in zip(entry["metrics"], metric_items):
                    if item["status"] != "pending":
                        continue
                    row = client.request(
                        "POST", METRICS, dict(payload, company_id=company_id)
                    )
                    item.update(status="created", id=_row_id(row))
                for item in price_items:
                    item["company_id"] = company_id
                price_path = PRICES.format(instrument_id=company_id)
                for payload, item in zip(entry["prices"], price_items):
                    if item["status"] != "pending":
                        continue
                    row = client.request("POST", price_path, payload)
                    item.update(status="created", id=_row_id(row))
                if (
                    attribute_item is not None
                    and attribute_item["status"] == "pending"
                ):
                    attribute_item["company_id"] = company_id
                    row = client.request(
                        "POST",
                        _attributes_path(company_id),
                        _attribute_payload(entry["attributes"]),
                    )
                    attribute_item.update(status="created", id=_row_id(row))
    except Exception as error:
        raise SeedError(
            f"Seeding stopped: {error}. No rollback or overwrite; "
            "review and rerun to resume. Concurrent runs are not atomic.",
            _summary(items, apply, kinds),
        ) from error
    return _summary(items, apply, kinds)


def seed_demo(fixture, client, *, apply=False):
    """Dispatch on the fixture version, then seed without overwriting."""
    if isinstance(fixture, dict) and fixture.get("version") == 2:
        return seed_demo_v2(fixture, client, apply=apply)
    return _seed_demo_v1(fixture, client, apply=apply)


def _seed_demo_v1(fixture, client, *, apply=False):
    """Preflight, then optionally create missing rows in fixture order.

    ``client.request(method, path, payload=None)`` returns JSON or raises.
    The returned JSON-ready summary contains companies/metrics counts and items
    with kind, ticker, status and id; metrics also contain company_id and their
    normalized period key. Pending new rows have no ID. ``SeedError.summary``
    holds this structure on preflight/write failure (None for bad fixtures).
    Counts describe confirmed responses, not unacknowledged server commits.
    """
    validate_fixture(fixture)
    items, plans = [], []
    for entry in fixture["companies"]:
        ticker = entry["company"]["ticker"]
        company_item = {
            "kind": "companies",
            "ticker": ticker,
            "status": "pending",
            "id": None,
        }
        items.append(company_item)
        metric_items = []
        for row in entry["metrics"]:
            period_type, period_end = _period_key(row)
            item = {
                "kind": "metrics",
                "ticker": ticker,
                "status": "pending",
                "id": None,
                "company_id": None,
                "period_type": period_type,
                "period_end": period_end,
            }
            items.append(item)
            metric_items.append(item)
        plans.append((entry, company_item, metric_items))

    try:
        wanted = {entry["company"]["ticker"] for entry in fixture["companies"]}
        existing = {}
        for row in _pages(client, COMPANIES):
            ticker = row["ticker"]
            if ticker not in wanted:
                continue
            _require(
                ticker not in existing,
                f"Conflict: ambiguous ticker {ticker}",
            )
            _require(
                isinstance(row.get("description"), str)
                and row["description"].startswith(fixture["marker"]),
                f"Conflict: {ticker} lacks demo marker; no overwrite allowed",
            )
            existing[ticker] = row

        # Finish every read before the first POST, including later companies.
        for entry, company_item, metric_items in plans:
            company = existing.get(company_item["ticker"])
            if company is None:
                continue
            company_id = _row_id(company)
            company_item.update(status="skipped", id=company_id)
            existing_metrics = {}
            path = f"{METRICS}company/{company_id}"
            for row in _pages(client, path):
                _require(
                    row["company_id"] == company_id,
                    "Metrics company mismatch",
                )
                key = _period_key(row, naive_is_utc=True)
                _require(
                    key not in existing_metrics,
                    f"Conflict: ambiguous metric for "
                    f"{company_item['ticker']}: {key}",
                )
                existing_metrics[key] = _row_id(row)
            for item in metric_items:
                item["company_id"] = company_id
                key = item["period_type"], item["period_end"]
                if key in existing_metrics:
                    item.update(status="skipped", id=existing_metrics[key])

        if apply:
            for entry, company_item, metric_items in plans:
                if company_item["status"] == "pending":
                    row = client.request("POST", COMPANIES, entry["company"])
                    company_item.update(status="created", id=_row_id(row))
                company_id = company_item["id"]
                for item in metric_items:
                    item["company_id"] = company_id
                for payload, item in zip(entry["metrics"], metric_items):
                    if item["status"] != "pending":
                        continue
                    row = client.request(
                        "POST", METRICS, dict(payload, company_id=company_id)
                    )
                    item.update(status="created", id=_row_id(row))
    except Exception as error:
        raise SeedError(
            f"Seeding stopped: {error}. No rollback or overwrite; "
            "review and rerun to resume. Concurrent runs are not atomic.",
            _summary(items, apply),
        ) from error
    return _summary(items, apply)


class SqliteSeedClient:
    """Answer ``seed_demo`` HTTP paths with the company repositories.

    The seeder was written for an HTTP API. The /ui demo needs those
    same rows in a sqlite file before uvicorn starts. This client keeps
    the create/skip rules in ``seed_demo`` and only changes the transport.
    The session is one the caller opened on the sqlite URL. This class
    does not read ``settings.DATABASE_URL``.
    """

    def __init__(self, session):
        from app.repositories.company_repository import CompanyRepository
        from app.repositories.financial_metrics_repository import (
            FinancialMetricsRepository,
        )
        from app.repositories.fund_attributes_repository import (
            FundAttributesRepository,
        )
        from app.repositories.price_bar_repository import PriceBarRepository

        self.companies = CompanyRepository(session)
        self.metrics = FinancialMetricsRepository(session)
        self.prices = PriceBarRepository(session)
        self.attributes = FundAttributesRepository(session)

    def request(self, method, path, payload=None):
        from app.core.utc_datetime import as_utc
        from app.models.company import CompanyCreate
        from app.models.database_models import RECORD_SOURCE_DEMO
        from app.models.financial_metrics import FinancialMetricsCreate

        parsed = urlsplit(path)
        query = parse_qs(parsed.query)
        skip = int(query.get("skip", ["0"])[0])
        limit = int(query.get("limit", ["100"])[0])
        if method == "GET" and parsed.path == COMPANIES:
            rows = self.companies.get_all(skip=skip, limit=limit)
            return [self._company_json(row) for row in rows]
        company_prefix = f"{METRICS}company/"
        if method == "GET" and parsed.path.startswith(company_prefix):
            company_id = int(parsed.path.removeprefix(company_prefix))
            rows = self.metrics.get_by_company(
                company_id, skip=skip, limit=limit
            )
            return [self._metric_json(row, as_utc) for row in rows]
        if method == "POST" and parsed.path == COMPANIES:
            # In-process seed. This is the same result main() gets from
            # --base-url when the server has DEMO_SEED_ENABLED and the
            # HMAC matches: the company is synthetic and source is demo.
            # The public JSON body still cannot set those fields.
            created = self.companies.create(
                CompanyCreate(**payload),
                record_source=RECORD_SOURCE_DEMO,
                is_synthetic=True,
            )
            return self._company_json(created)
        if method == "POST" and parsed.path == METRICS:
            created = self.metrics.create(
                FinancialMetricsCreate(**payload),
                record_source=RECORD_SOURCE_DEMO,
            )
            return self._metric_json(created, as_utc)
        attribute_id = _attribute_instrument_id(parsed.path)
        if attribute_id is not None and method == "GET":
            row = self.attributes.get_by_company(attribute_id)
            if row is None:
                return None
            return self._attribute_json(row)
        if attribute_id is not None and method == "POST":
            from app.models.fund_attributes import FundAttributesCreate

            created = self.attributes.create(
                attribute_id,
                FundAttributesCreate(**payload),
                record_source=RECORD_SOURCE_DEMO,
                is_synthetic=True,
            )
            return self._attribute_json(created)
        instrument_id = _price_instrument_id(parsed.path)
        if instrument_id is not None and method == "GET":
            start, end = _price_query_range(query)
            source = _price_query_source(query)
            rows = self.prices.get_range(instrument_id, start, end, source)
            return [self._price_json(row) for row in rows]
        if instrument_id is not None and method == "POST":
            from app.models.price_bar import PriceBarCreate

            created = self.prices.create(
                instrument_id, PriceBarCreate(**payload)
            )
            return self._price_json(created)
        raise ValueError(f"Unsupported seed request: {method} {path}")

    @staticmethod
    def _company_json(row):
        return {
            "id": row.id,
            "ticker": row.ticker,
            "description": row.description,
        }

    @staticmethod
    def _metric_json(row, as_utc):
        return {
            "id": row.id,
            "company_id": row.company_id,
            "period_type": row.period_type,
            "period_end": as_utc(row.period_end).isoformat(),
        }

    @staticmethod
    def _attribute_json(row):
        return {
            "id": row.id,
            "company_id": row.company_id,
            "issuer": row.issuer,
            "ter": row.ter,
            "as_of": None if row.as_of is None else row.as_of.isoformat(),
            "source": row.source,
            "is_synthetic": row.is_synthetic,
        }

    @staticmethod
    def _price_json(row):
        retrieved = row.retrieved_at
        if retrieved.tzinfo is None or retrieved.utcoffset() is None:
            retrieved = retrieved.replace(tzinfo=timezone.utc)
        else:
            retrieved = retrieved.astimezone(timezone.utc)
        return {
            "id": row.id,
            "instrument_id": row.instrument_id,
            "date": row.bar_date.isoformat(),
            "open": _json_price(row.open_price),
            "high": _json_price(row.high_price),
            "low": _json_price(row.low_price),
            "close": _json_price(row.close_price),
            "volume": row.volume,
            "currency": row.currency,
            "source": row.source,
            "retrieved_at": retrieved.isoformat().replace("+00:00", "Z"),
        }


def _json_price(value):
    """The same fixed-point string the HTTP price API returns.

    A float from an older row and a Decimal from the price column both
    become 8 digits after the decimal point. Null stays null.
    """
    from decimal import Decimal

    from app.models.price_bar import price_to_json

    if value is None:
        return None
    if isinstance(value, Decimal):
        return price_to_json(value)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return value
    return price_to_json(Decimal(str(value)))


def _sqlite_file_url(database_url):
    """Return a sqlite URL, or raise without echoing the URL.

    A mistake here must not open the personal PostgreSQL database, and
    the error text must not repeat a password that was pasted into the
    command.
    """
    from sqlalchemy.engine.url import make_url
    from sqlalchemy.exc import ArgumentError

    try:
        parsed = make_url(database_url)
    except ArgumentError as error:
        raise ValueError("Invalid database URL.") from error
    if parsed.get_backend_name() != "sqlite":
        raise ValueError(
            "The demo seed only accepts a sqlite URL. "
            "It does not use or change the personal DATABASE_URL."
        )
    if not parsed.database:
        raise ValueError("The sqlite URL is missing a file path.")
    if parsed.database != ":memory:":
        parent = Path(parsed.database).parent
        if str(parent) not in {"", "."}:
            parent.mkdir(parents=True, exist_ok=True)
    return database_url


def _attribute_instrument_id(path):
    """Return the id when ``path`` is the attribute row, else None."""
    prefix = "/api/v1/instruments/"
    suffix = "/fund-attributes"
    if not path.startswith(prefix) or not path.endswith(suffix):
        return None
    middle = path.removeprefix(prefix).removesuffix(suffix)
    if not middle.isdigit():
        return None
    return int(middle)


def _price_instrument_id(path):
    """Return the id when ``path`` is the price collection, else None."""
    prefix = "/api/v1/instruments/"
    suffix = "/prices"
    if not path.startswith(prefix) or not path.endswith(suffix):
        return None
    middle = path.removeprefix(prefix).removesuffix(suffix)
    if not middle.isdigit():
        return None
    return int(middle)


def _prices_path(instrument_id, source):
    """Price list URL that asks for one source.

    The API default is a single chosen source. The seeder must name
    the fixture marker, or a later refresh would hide the rows it
    needs to skip.
    """
    return (
        PRICES.format(instrument_id=instrument_id)
        + "?source="
        + quote(source, safe="")
    )


def _price_query_range(query):
    """Read optional ``from`` and ``to`` query dates. Absent means open."""

    def one(name):
        if name not in query:
            return None
        return datetime.strptime(query[name][0], "%Y-%m-%d").date()

    return one("from"), one("to")


def _price_query_source(query):
    """The ``source`` query value, or None when the caller omitted it."""
    values = query.get("source")
    if not values:
        return None
    return values[0]


def seed_sqlite_database(database_url, *, apply, fixture=None):
    """Build the schema on a sqlite URL and seed a demo fixture.

    The default fixture is demo-v1. Pass the demo-v2 dict to seed
    prices as well. The one-command demo does that.

    The engine is built from ``database_url`` alone. Importing the
    application also builds the process-wide engine from settings, but
    this function never connects with that engine and never assigns
    ``settings.DATABASE_URL``.

    The schema comes from ``prepare_database``, the same Alembic path a
    real database uses. ``create_all`` would leave the file without
    ``alembic_version``, and application startup refuses such a file.
    A file an older demo built that way is refused here as well.

    ``apply`` upgrades a demo file at an older revision: the file holds
    disposable demo data, unlike a real database, whose upgrade is a
    separate step after a backup. A dry run leaves that file as it is
    and stops. A file from newer code is refused either way.
    """
    from sqlalchemy.orm import sessionmaker

    from app.core.database import Base, create_db_engine
    from app.core.migrations import (
        DatabaseAheadOfCodeError,
        DatabaseNotAtHeadError,
        EmptyVersionTableError,
        UnversionedDatabaseError,
        VersionWithoutTablesError,
        prepare_database,
    )
    from app.models.database_models import (
        CompanyDB,
        FinancialMetricsDB,
        PriceBarDB,
    )

    database_url = _sqlite_file_url(database_url)
    mapped = {
        CompanyDB.__tablename__,
        FinancialMetricsDB.__tablename__,
        PriceBarDB.__tablename__,
    }
    engine = create_db_engine(database_url)
    try:
        missing = mapped - set(Base.metadata.tables)
        if missing:
            raise RuntimeError(f"Demo seed is missing tables: {missing}")
        try:
            prepare_database(engine, upgrade_versioned=apply)
        except UnversionedDatabaseError as error:
            raise SeedError(OLDER_DEMO_FILE_MESSAGE) from error
        except DatabaseNotAtHeadError as error:
            raise SeedError(DRY_RUN_OLDER_REVISION_MESSAGE) from error
        except DatabaseAheadOfCodeError as error:
            raise SeedError(NEWER_DEMO_FILE_MESSAGE) from error
        except VersionWithoutTablesError as error:
            raise SeedError(REVISION_WITHOUT_TABLES_MESSAGE) from error
        except EmptyVersionTableError as error:
            raise SeedError(EMPTY_VERSION_TABLE_MESSAGE) from error
        session = sessionmaker(
            autocommit=False, autoflush=False, bind=engine
        )()
        try:
            return seed_demo(
                load_fixture() if fixture is None else fixture,
                SqliteSeedClient(session),
                apply=apply,
            )
        finally:
            session.close()
    finally:
        engine.dispose()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--base-url", type=loopback_base)
    target.add_argument(
        "--database-url",
        help=(
            "Seed this sqlite file directly. "
            "Does not read or change the personal DATABASE_URL."
        ),
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Explicitly enable writes; default is a dry run",
    )
    parser.add_argument(
        "--fixture",
        choices=("demo-v1", "demo-v2"),
        default="demo-v1",
        help=(
            "Which synthetic fixture to seed. "
            "demo-v2 adds ETFs, ETCs, and price bars. "
            "The one-command demo uses demo-v2."
        ),
    )
    args = parser.parse_args(argv)
    try:
        fixture = fixture_by_name(args.fixture)
        if args.database_url is not None:
            result = seed_sqlite_database(
                args.database_url, apply=args.apply, fixture=fixture
            )
        else:
            # --base-url sends the seeder HMAC on company, metric,
            # and fund-attribute creates. The server marks those
            # rows demo. The JSON body still has no source field.
            result = seed_demo(
                fixture,
                HttpClient(args.base_url),
                apply=args.apply,
            )
    except (SeedError, OSError, ValueError) as error:
        if isinstance(error, SeedError) and error.summary is not None:
            print(json.dumps(error.summary, indent=2))
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
