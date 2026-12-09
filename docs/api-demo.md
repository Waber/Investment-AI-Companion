# Local API Demo

> Historical runtime: the absolute `$TMPDIR` paths below describe the
> September 26 session and may no longer exist. They are not a current health
> check or a fresh-install procedure. For a new local run, start with the
> [IDE startup guide](ide-startup.md).

This is the existing FastAPI backend, not a frontend. AI analysis and investor
profiles are not implemented. All company names, tickers, and financial values
below are synthetic, not market data or investment advice. Example website URLs
are stored as strings; CRUD requests do not visit them.

Runtime data is under `$TMPDIR` and may disappear after system cleanup or
reboot. Do not store valuable data here. The seeded `DEMO` company and its
metrics are synthetic. Swagger loads UI assets from a CDN; curl does not need
those assets. Commands below disable curl configuration and proxy inheritance.

There is no authentication. Keep HTTP bound to loopback; do not expose this demo
through a public interface or tunnel. Use only the isolated demo database, never
the developer database or repository `.env`.

For a repeatable dataset of six synthetic companies and 20 financial records,
see [Reusable Synthetic Demo Data](demo-data.md). It includes missing-data and
loss-making scenarios and preserves existing records on repeated application.

## Open And Check

After the coordinator confirms the demo is ready:

```bash
export BASE_URL=http://127.0.0.1:8081
export PYTHON=~/IdeaProjects/Investment-AI-Companion/.venv/bin/python
curl -q --noproxy '*' -fsS "$BASE_URL/"
"$PYTHON" $TMPDIR/investment-api-demo/scripts/smoke_demo.py --base-url "$BASE_URL"
```

- [Swagger UI](http://127.0.0.1:8081/docs)
- [ReDoc](http://127.0.0.1:8081/redoc)
- [OpenAPI JSON](http://127.0.0.1:8081/api/v1/openapi.json)

The stdlib smoke script requires an explicit loopback IP/port, disables proxies
and redirects, creates unique records, checks reads/updates/422/404, and attempts
cleanup of only its own returned IDs in `finally`. Failures, including cleanup
failures, exit nonzero. Loopback validation cannot verify which database an API
uses: confirm this demo process first. If a POST commits but its response is lost,
the script cannot recover the unknown ID; inspect the isolated demo manually.

## Example Requests

Run these blocks in order in the same bash/zsh session. Collection POST URLs have
a trailing slash. Successful POST/GET/PUT/DELETE return 201/200/200/204 respectively.
IDs are captured from responses using Python, not hardcoded or parsed with jq.

```bash
TICKER="DEMO$("$PYTHON" -c 'import uuid; print(uuid.uuid4().hex[:16].upper())')"
COMPANY_JSON=$(curl -q --noproxy '*' -fsS -X POST "$BASE_URL/api/v1/companies/" \
  -H 'Content-Type: application/json' \
  -d "{\"name\":\"Synthetic $TICKER\",\"ticker\":\"$TICKER\",\"website\":\"https://example.com/\",\"currency\":\"USD\"}")
COMPANY_ID=$(printf '%s' "$COMPANY_JSON" | "$PYTHON" -c 'import json,sys; print(json.load(sys.stdin)["id"])')
curl -q --noproxy '*' -fsS "$BASE_URL/api/v1/companies/?skip=0&limit=100"
curl -q --noproxy '*' -fsS "$BASE_URL/api/v1/companies/$COMPANY_ID"
curl -q --noproxy '*' -fsS -X PUT "$BASE_URL/api/v1/companies/$COMPANY_ID" \
  -H 'Content-Type: application/json' -d '{"website":"https://example.org/"}'
curl -q --noproxy '*' -fsS -X PUT "$BASE_URL/api/v1/companies/$COMPANY_ID" \
  -H 'Content-Type: application/json' -d '{"website":null}'
```

PUT updates only supplied fields. Omitting `website` preserves it; explicit
`null` clears it. URLs must be valid HTTP(S) URLs and can be normalized on return.
Currency is stored in uppercase (`usd` becomes `USD`). Yahoo's
minor-unit codes `GBp` (pence) and `ZAc` (South African cents) are kept
exactly as sent: rewriting `GBp` to `GBP` would treat the amount as
pounds.

Price fields on a bar (`open`, `high`, `low`, `close`) are decimal
strings such as `10.50000000`, not JSON numbers. Parse them with
`Decimal` or another decimal library. Never use float math: a binary
float cannot hold every 8-place price.

`POST /api/v1/instruments/{id}/prices/refresh` upserts the collector's
bars. It asks for five years of daily bars, so one refresh is enough
for an instrument with at least three years of history; shorter
listings stay `insufficient_history` (#154). Each anchor is the last
close on or before its target date, and a window of exactly three
years starts just after it. With Yahoo a first refresh stores about
1,260 bars per instrument. `bar_count` is the number of stored keys (the session date and
the source), not the number of bars the collector returned. Two bars
in one refresh with the same date and source count once: the later
bar is stored and the response is 200. Prices that differ do not turn
that refresh into 400. A discarded earlier copy is not validated, so
a bad currency on that copy does not reject the batch when the last
copy is valid.

`aum` on a fund-attribute row is a money amount. The JSON value is a
decimal string with 8 digits after the decimal point, the same
contract as a price (`1250000000.00000000`, not a JSON number). A
JSON number or a numeric string is accepted on input and stored at
that scale. `0.1` comes back as `0.10000000`. The largest accepted
amount is `1000000000000000` (`1e15`).

`revenue`, `net_income`, `total_assets`, `total_liabilities`, and
`total_equity` on a financial-metrics row are money amounts too, with
the same JSON contract: `{"revenue": 1100000}` comes back as
`"revenue": "1100000.00000000"`. They may be negative, and an amount
from `-1e18` to `1e18` is accepted. `-0` is stored as `0`. The ratio
fields (`roe`, `pe_ratio`, and the others) are still JSON numbers.

Fund attributes for one instrument are
`/api/v1/instruments/{id}/fund-attributes`, with no trailing slash.
`GET` returns the row, or JSON `null` when the instrument exists and
has no row. `POST` creates it (201). `PUT` edits the fields it sends
and keeps the others, with one exception. `aum`, `aum_currency`, and
`aum_as_of` change together. A new
amount needs the currency and the date in the same request, and
`{"aum": null}` clears all three. A `PUT` that sends `aum_currency`
or `aum_as_of` without `aum`, even as `null`, is 400
`{"detail": "aum currency and aum_as_of require aum"}` and changes
nothing. `as_of` is required on create. A `PUT` cannot clear it:
`{"as_of": null}` is 400 `{"detail": "as_of is required"}` and changes
nothing. `DELETE` removes
that row only and returns 204 with an empty body. The instrument, its
prices, notes, and theses stay. `GET /api/v1/instruments/{id}` then
has `fund_attributes` set to `null`. A second `DELETE`, or a `DELETE`
when there is no row (a stock, or an ETF that never had one), is 404
`{"detail": "Fund attributes not found"}`. An unknown instrument is
404 `{"detail": "Instrument not found"}`. A commit that fails a
constraint check is 400
`{"detail": "Delete failed due to constraint violation"}`. The row
stays. An id of `0`, a negative id,
or an id above 9223372036854775807 (2^63 - 1) is 422, the same body
the other instrument routes return for that id. The `X-IAC-Demo-Seed`
header is honored on creates only. `PUT` and `DELETE` ignore it.

The instrument score is `GET /api/v1/instruments/{id}/score`.
The weight set is `GET` and `PUT /api/v1/score-weights/{instrument_type}`
with `instrument_type` exactly `STOCK`, `ETF`, or `ETC`. The formulas
are in `docs/scoring.md`. The total is a string with two decimal
places, or JSON `null` when the status is `no_score`. A null total
is not the number zero. `is_synthetic` is true when the company or
its fund-attribute row is demo data, and every figure from a demo row
then shows the source `demo`, also after a person edited that row.
Each input carries `currency` (set for AUM) and `start` (the first
close of the price window). An input that is not used says why in
`status`: `no_data`, `stale`, `unsupported_currency`, or
`window_too_long`.
`weight_set_version` is the set that was used. Version 1 is the built-in equal weights and is not a stored
row (`stored` is false). The first PUT stores version 2. Each later
PUT adds 1. PUT returns 200 with the version and the weights that
request wrote. A whole weight is a JSON integer (`1`, not `1.0`).
The OpenAPI document describes the PUT body, with one equal-weight
example per type, so Swagger UI's "Try it out" sends a valid body. It does not read `X-IAC-Demo-Seed` and
it does not check `Origin`. An unknown instrument is 404
`{"detail": "Instrument not found"}`. An id of `0`, a negative id,
or an id above 9223372036854775807 is 422, the same body as the
other instrument routes. Any other type string, including `stock`
and `BOND`, is 422 `{"detail": "Unknown instrument type"}`. On a PUT
the type is checked first, before the body is read, so a wrong type
is that 422 even when the body is empty or too large. A weight
body that is not the object `{"weights": {...}}`, or weights that
are not finite numbers from 0 to 1000000, or a set that is all
zeros, or a set that names the wrong components, is 422 with one
fixed `detail` sentence. The sentence does not repeat the payload.
A stored weight row that is not valid JSON, including one nested
so deeply that parsing it overflows, is 500
`{"detail": "Score weights could not be read"}`. A save that still
hits a constraint after one retry is 400
`{"detail": "Score weights could not be saved"}`. A body larger
than 16 KiB is 413
`{"detail": "Score weights are too large"}`, and so is a
Content-Length that is not ASCII digits or is longer than 19 digits. Invalid text, a
number too big to parse, and a deeply nested value are 422
`{"detail": "Score weights must be an object"}`. None of those
sentences repeats the body.

`instrument_type` is `STOCK`, `ETF`, or `ETC`. Omitting it on create
stores `STOCK`. On update, omit it to keep the stored type. JSON
`null` is 422. A value already stored outside those three is returned
as `null` on read, so one bad row does not fail `GET /companies/`.
`isin` is an uppercase ISO 6166 identifier, or `null`. Sending
`null` on update clears it. A name that is empty after stripping
spaces is 422. Surrounding spaces are removed before the name is
stored.

Company `name` and watchlist `label` share one text checker. A value
that is only too long stays Pydantic `string_too_long`: company
`ctx.max_length` is 255 and the message is `String should have at
most 255 characters`; a watchlist label uses 80 and the same
sentence. The other text failures are `value_error`. `ctx.error` is
`{code, field}` (`code` is `blank`, `control_char`, `bidi`, or
`surrogate`). It used to be `{}`. `type` and `msg` are unchanged in
shape. A blank company name still says `Value error, name must
contain a visible character`. A value made only of combining marks
(`Mn`, `Mc`, `Me`, for example U+0301) is blank. A company name
made only of those marks is 422 with the blank message above. A
marks-only watchlist label becomes JSON `null`, the same as a
blank label. A marks-only note body, thesis title, or thesis body
is now 422 `blank`; those fields used to store the marks.
Thesis-breakers allow a blank, so marks-only breakers become `""`.
A letter keeps its mark.

What differs from the previous write rules:

- A trailing newline on a company name, a watchlist label, or a
  thesis title is 422 `control_char`. It used to be stripped and the
  rest stored (`ETF\n` became `ETF`). NEL (U+0085) is rejected even
  when newlines are allowed. `str.splitlines` treats NEL as a line
  break, so a note that contained one could forge a second log line.
  Master stripped a NEL at the edge as whitespace.
- A company name that is only U+202E was already 422. A bidi or
  hidden-format mark beside a letter is now 422 `bidi`. A surrogate
  beside a letter used to make the error encoder raise
  `UnicodeEncodeError`, so the client saw 500, not 201. It is now
  422 `surrogate`, and `input` shows the ASCII `\u` escape.
- The `/ui` company name calls `clean_text`. `blank` shows
  `error.required`, `too_long` shows `error.too_long`, and
  `control_char`, `bidi`, and `surrogate` show `error.invalid`.
  The HTTP API still reports a too-long name as `string_too_long`.
- Note bodies, thesis bodies, and thesis-breakers now reject bidi
  marks and tag characters. On master only the title did.
- A watchlist label made only of private-use (Co) or unassigned (Cn)
  characters is stored as JSON `null`, the same as a blank label. It
  is not a 422, so it has no `type` or `ctx.error.code`. It used to
  be stored as that text. The same Co/Cn-only value is now blank for
  a note or a thesis (422 on a required field, `""` for
  thesis-breakers).
- The watchlist bidi message is `Value error, label must not contain
  hidden or bidi controls`. It used to say `hidden format controls`.
  A thesis title used to say `bidi controls` and now says
  `hidden or bidi controls`.
- A thesis title keeps a format character at either edge. U+2028 at
  an edge is stripped; one in the middle is kept. A line or paragraph
  separator used to be 422 anywhere in the title.
- Tag characters U+E0000–U+E007F are `bidi`. That range also rejects
  the England, Scotland, and Wales subdivision flags, which are the
  black flag plus those tags.
- `POST /api/v1/data-collection/fetch-company` strips edge whitespace
  from a provider name before validation, including spaces, tabs, CR,
  and LF. A padded name is stored. A provider name that contains LRM
  or another bidi or tag character still fails, and the fetch
  returns 502.
- The 422 handler sets `ctx.error` to `{code, field}` for a text
  error and to `{}` for any other exception. An extra attribute on
  the exception is not copied into the body.

An existing database does not gain these columns by itself. Startup
builds an empty database with `alembic upgrade head`. A versioned
database behind head stops startup; after a backup,
`python setup_database.py` upgrades it. A database with tables and no Alembic version is refused
until `python setup_database.py --adopt-existing` confirms it matches.
Startup still refuses to serve when `companies`
exists without `instrument_type` or `isin` because the version was
stamped without those columns. An Alembic-managed
database runs `alembic upgrade head` (revision `0001` for these
columns, the `ck_companies_instrument_type` CHECK, and the
`uq_companies_isin` unique index, revision `0002` for `price_bars`,
then revision `0003` for the `uq_companies_ticker` unique index,
then the later revisions). `alembic heads` shows the current head,
so this note does not name a revision the next migration would make
stale. `0003` stops when stored tickers collide after trim
and uppercase. The trim removes spaces, tabs, carriage returns, and
line feeds, so `aapl` and `AAPL ` are one collision. It names that
stored text and does not rewrite the rows. On SQLite the index is
created in place, so `price_bars` rows stay. Revision `0007` replaces
that index with a unique index on `upper(ticker)`. It stops when
`upper(ticker)` collides (`aapl` and `AAPL`) and does not rewrite
those rows. It drops `uq_company_name_ticker` when that constraint is
present. On SQLite the drop copies only `companies`, with foreign keys
off for the copy, so child rows stay.
The index expression is `upper(ticker)` with no trim, so raw SQL
can store both `AAPL` and `AAPL ` (a trailing space). The API
strips and uppercases a ticker before it writes, so a request
cannot store that pair. The command's preflight still trims
spaces, tabs, carriage returns, and line feeds, and it will
report `AAPL` and `AAPL ` as one collision. The index does not
use `trim()` because SQLite's one-argument `trim` and
PostgreSQL's `trim` both remove spaces only, while a two-argument
trim is `TRIM` on SQLite and `BTRIM` on PostgreSQL. One index
expression has to mean the same thing on both, so it is
`upper(ticker)` only.
A database that an older
startup `create_all` built without `instrument_type` and `isin` needs
that upgrade. Adding the columns by hand skips the CHECK, the
`uq_companies_isin` unique index, and `alembic stamp head`.
`alembic stamp head` is only for a database the current version
built. `python setup_database.py --adopt-existing` does that stamp
after the schema check. That database already has the columns, so
it is stamped, not upgraded. On a database an older version built,
`alembic stamp head` would skip the revisions added since.

Startup also refuses to serve when `theses` exists without
`closed_at` (revision `0008`). A database that an older startup
`create_all` built after notes and theses arrived is stamped with the
Alembic head of the version that built it, then runs
`alembic upgrade head` in every case. A file from before 2026-10-21
19:35 CEST has no `theses` table, so this check does not apply to it.
A database built after `0008` has `closed_at` and can still lack
later columns, so adoption refuses it; it takes the same steps. For a
file built from `master`, the head depends on when it was created:

- from 2026-10-21 19:35 until 2026-10-22 12:08: `alembic stamp 0005`;
- from 2026-10-22 12:08 until 2026-10-23 13:02: `alembic stamp 0006`;
- from 2026-10-23 13:02 until 2026-11-07 08:30: `alembic stamp 0007`;
- from 2026-11-07 08:30 until 2026-11-10 10:45: `alembic stamp 0008`
  (`theses.closed_at`);
- from 2026-11-10 10:45 until 2026-11-12 16:20: `alembic stamp 0009`
  (`source` and `is_synthetic` on `companies`, `source` on
  `financial_metrics`);
- from 2026-11-12 16:20 until 2026-11-20 14:28: `alembic stamp 0010`
  (the `fund_attributes` table);
- from 2026-11-20 14:28 until 2026-12-08 12:04: `alembic stamp 0011`
  (the `score_weights` table);
- from 2026-12-08 12:04 until PR #177 reached `master`:
  `alembic stamp 0012` (`fund_attributes.aum` as a decimal);
- after PR #177 reached `master`: `alembic stamp 0013` (the
  `financial_metrics` statement amounts as decimals). While `0013` is
  the head, prefer `python setup_database.py --adopt-existing`: it
  checks the schema before that stamp.

Near a boundary, or when the build date is not known, the rule is the
same: stamp the newest revision whose tables and columns the database
already has, then upgrade. Times are Europe/Warsaw (CEST until
2026-10-25, CET after); each time is when that revision reached
`master`.

The same company name may be stored on two tickers, on create and on
update. `BRK.A` and `BRK.B` can both be named Berkshire Hathaway.
A duplicate ticker or ISIN is 400. `detail` stays a plain string.
`code` is an extra field for form mapping (`duplicate_ticker` or
`duplicate_isin`). Create and update use the same sentence. The
repository raises `app.repositories.company_errors.DuplicateTickerError`
or `DuplicateIsinError`. Both subclass `DuplicateCompanyError`, which
subclasses `ValueError`, and each class has a `code` attribute.

```json
{"detail": "A company with this ticker already exists", "code": "duplicate_ticker"}
```

```json
{"detail": "A company with this ISIN already exists", "code": "duplicate_isin"}
```

```bash
METRICS_JSON=$(curl -q --noproxy '*' -fsS -X POST "$BASE_URL/api/v1/financial-metrics/" \
  -H 'Content-Type: application/json' \
  -d "{\"company_id\":$COMPANY_ID,\"period_end\":\"2025-12-31T00:00:00Z\",\"period_type\":\"annual\",\"revenue\":1000000,\"net_income\":100000}")
METRICS_ID=$(printf '%s' "$METRICS_JSON" | "$PYTHON" -c 'import json,sys; print(json.load(sys.stdin)["id"])')
curl -q --noproxy '*' -fsS "$BASE_URL/api/v1/financial-metrics/$METRICS_ID"
curl -q --noproxy '*' -fsS -X PUT "$BASE_URL/api/v1/financial-metrics/$METRICS_ID" \
  -H 'Content-Type: application/json' -d '{"revenue":1100000}'
curl -q --noproxy '*' -fsS "$BASE_URL/api/v1/financial-metrics/company/$COMPANY_ID"
```

Metrics `PUT` accepts `period_end` and stores that instant as UTC.
Omitting `period_end` leaves the stored value unchanged. An explicit
`null` is rejected with 422. Company `website` is different: the
example above sends `{"website": null}` and that clears the website.

Notes and investment theses belong to one company. Their routes are
under `/api/v1/instruments/{instrument_id}`, where the instrument id
is the company id, and they have no trailing slash. One request per
route:

```bash
NOTES_URL="$BASE_URL/api/v1/instruments/$COMPANY_ID/notes"
THESES_URL="$BASE_URL/api/v1/instruments/$COMPANY_ID/theses"
NOTE_JSON=$(curl -q --noproxy '*' -fsS -X POST "$NOTES_URL" \
  -H 'Content-Type: application/json' \
  -d '{"body":"Bought after an analysis.\nCheck the next report."}')
NOTE_ID=$(printf '%s' "$NOTE_JSON" | "$PYTHON" -c 'import json,sys; print(json.load(sys.stdin)["id"])')
curl -q --noproxy '*' -fsS "$NOTES_URL"
curl -q --noproxy '*' -fsS "$NOTES_URL/$NOTE_ID"
curl -q --noproxy '*' -fsS -X PUT "$NOTES_URL/$NOTE_ID" \
  -H 'Content-Type: application/json' -d '{"body":"Report checked."}'
curl -q --noproxy '*' -fsS -i -X DELETE "$NOTES_URL/$NOTE_ID"
THESIS_JSON=$(curl -q --noproxy '*' -fsS -X POST "$THESES_URL" \
  -H 'Content-Type: application/json' \
  -d '{"title":"AI infrastructure","body":"Demand keeps growing.","thesis_breakers":"Sell at +20%, or when demand stalls."}')
THESIS_ID=$(printf '%s' "$THESIS_JSON" | "$PYTHON" -c 'import json,sys; print(json.load(sys.stdin)["id"])')
curl -q --noproxy '*' -fsS "$THESES_URL?status=active"
curl -q --noproxy '*' -fsS "$THESES_URL/$THESIS_ID"
curl -q --noproxy '*' -fsS -X PUT "$THESES_URL/$THESIS_ID" \
  -H 'Content-Type: application/json' -d '{"status":"closed"}'
curl -q --noproxy '*' -fsS -i -X DELETE "$THESES_URL/$THESIS_ID"
```

- A note is `id`, `company_id`, `body`, `created_at`, and
  `updated_at`. A thesis also has `title`, `thesis_breakers` (`""`
  when empty), `status` (`active` or `closed`), and `closed_at`
  (`null` while active). Times are UTC with an offset. The `/ui`
  panel shows them in Polish time.
- A new thesis is `active`, unless the `POST` sends
  `"status":"closed"`, which also sets `closed_at`. `PUT` with
  `{"status":"closed"}` closes it and sets `closed_at`;
  `{"status":"active"}` reopens it and clears `closed_at`.
- `PUT` is a partial update: send only the fields to change. `{}`
  returns the stored item unchanged.
- Lists are newest edit first. `?status=active` or `?status=closed`
  filters theses; any other value is 422.
- The text is plain text. A note body and a thesis body hold up to
  10000 characters, a title up to 200, and thesis-breakers up to
  5000. Line breaks and tabs are kept, except in the title, which is
  one line. A blank body or title, an unknown key, any other control
  character, or a bidi mark is 422.
- An unknown instrument is 404 `Instrument not found`, checked first,
  so its list is that 404 and not `[]`. A note or thesis that is not
  stored, or that belongs to another company, is 404 `Note not found`
  or `Thesis not found`. Every id is an integer from 1 to
  9223372036854775807 (2^63 - 1); anything else is 422.
- A failed write is 500 `Note or thesis could not be stored`, with
  nothing else from the database error.
- Deleting the company deletes its notes and theses: the foreign keys
  are `ON DELETE CASCADE`. There is no origin check, as on the other
  API routes.

Invalid URL: expected 422, without changing the company. Deliberate error examples
omit curl's `-f` so the response body and status remain visible.

```bash
curl -q --noproxy '*' -sS -i -X PUT "$BASE_URL/api/v1/companies/$COMPANY_ID" \
  -H 'Content-Type: application/json' -d '{"website":"not-a-url"}'
```

Clean up only the IDs created above, metrics before company. Do not substitute an
existing record's ID. Stop and inspect any failed creation before continuing.
Company deletion also cascades to its metrics, notes, and theses. After deletion,
PUT to those same IDs must return 404:

```bash
curl -q --noproxy '*' -fsS -i -X DELETE "$BASE_URL/api/v1/financial-metrics/$METRICS_ID"
curl -q --noproxy '*' -fsS -i -X DELETE "$BASE_URL/api/v1/companies/$COMPANY_ID"
curl -q --noproxy '*' -sS -i -X PUT "$BASE_URL/api/v1/companies/$COMPANY_ID" \
  -H 'Content-Type: application/json' -d '{"name":"Still synthetic"}'
curl -q --noproxy '*' -sS -i -X PUT "$BASE_URL/api/v1/financial-metrics/$METRICS_ID" \
  -H 'Content-Type: application/json' -d '{"revenue":1}'
```

Unexpected company/metrics write errors return generic 500 responses. Some
database constraint failures can also surface as 500, not always 400. Inspect
the local API logs rather than assuming a 500 proves nothing was written.

## External Collection Is Not Part Of This Demo

`POST /api/v1/data-collection/fetch-company` with `{"ticker":"AAPL"}` is optional,
uses an external Yahoo Finance network call (with `DATA_COLLECTOR=yahoo`, the
default), and can create or update a company. With `DATA_COLLECTOR=fake` it uses
the offline synthetic collector instead (see [Demo data](demo-data.md)).
It is **UNVERIFIED and was not run** for this demo; do not include it in smoke
tests. It is not covered by the synthetic-record cleanup above.

fetch-company also sets the instrument type and, for a fund, its attributes
(issue #153):

- A new instrument takes the provider's type. Yahoo `quoteType` `EQUITY` is
  `STOCK` and `ETF` is `ETF`. Any other quote type is stored as `STOCK`, as
  before. Yahoo labels an ETC `EQUITY`, so an ETC arrives as `STOCK`; set
  `ETC` on the edit form.
- A refresh never changes the stored type: after create the type is the
  app's, edited on the form. An instrument stored as `STOCK` before this
  change (for example VWCE.DE) is set to `ETF` there once.
- For an `ETF` or `ETC`, the route fetches fund attributes and stores them
  with source `yahoo_finance` (or `fake`, marked synthetic). From Yahoo: TER
  from `netExpenseRatio` (a percent, stored as a fraction) and the issuer
  from `fundFamily`. Yahoo's `totalAssets` has no date, and the score treats
  an undated AUM as no data, so Yahoo gives no AUM; enter it by hand. Yahoo
  has no underlying, domicile, replication, or distribution policy either.
  The row's `as_of` is the retrieval date: it says when the row was checked.
  A refresh rewrites every fact of the collector's row. A `manual`, `demo`,
  or `fixture` row is never overwritten, and the provider is not asked.
- The response adds `instrument_type` and `fund_attributes`: `created`,
  `updated`, `kept` (another source's row stays), `unavailable` (the
  provider has no usable facts), `provider_error` (the provider failed; try
  again later), or null for a stock. The company is saved in every case.
- An ETF or ETC costs two guarded Yahoo calls (company info, then fund
  attributes). Each takes a rate-limit token and has its own
  `COLLECTOR_TOTAL_DEADLINE_SECONDS`, so one request can wait up to twice
  that time.

`POST /api/v1/data-collection/fetch-financial-metrics` takes the same body
(`{"ticker":"AAPL"}`) and stores the latest Yahoo ratios of an existing stock as
one TTM row. It also calls Yahoo (with `DATA_COLLECTOR=yahoo`), so it is
**UNVERIFIED and was not run** for this demo. Neither collection route uses a
trailing slash.

- HTTP 200: the stored row as a financial-metrics object. `period_type` is
  `ttm`, `period_end` is the provider's most recent quarter at 00:00 UTC, and
  `net_margin` holds Yahoo's profit margin. The row is stored with source
  `yahoo_finance` (or `fake`); the response object does not show the source.
  Fetching again in the same quarter replaces that row's values; a new
  quarter adds a second row. P/E, P/B, and EV/EBITDA use Yahoo's price at
  the time the collector retrieved the snapshot. A repeat fetch within the
  key-metrics cache time (`COLLECTOR_CACHE_TTL_KEY_METRICS_SECONDS`,
  default one hour) reuses that snapshot, so the price can be up to that
  long before the row's `updated_at`. The other ratios come from the
  latest reported statements, dated by `period_end`.
- HTTP 404: the company is not in the database ("Fetch the company first."), or
  the provider returned no data, no quarter date, or none of the seven score
  figures. Nothing is stored.
- HTTP 400: the instrument is not a `STOCK` (detail: `Financial metrics are
  collected for stocks only`).
- HTTP 409: a row from another source (for example `manual`) already exists for
  that company, `ttm` and `period_end`. It is left unchanged.
- HTTP 502: `{"detail":"Data provider error"}` for a provider failure or any
  unexpected error. The provider's own text is never returned.

## Stop And Restart The Isolated Runtime

The coordinator provisions PostgreSQL 14.19, role `demo`, database
`investment_demo`. That demo's startup ran `Base.metadata.create_all` and did
not run migrations. These commands reuse the existing cluster only.
Do not run `initdb`, drop databases, or delete the runtime directory.
This block is historical. Substitute your own `$TMPDIR` path; do not reuse
another machine's temporary directory.

```bash
export DEMO_DIR=$TMPDIR/iac-demo.h7TbGw
export PG_BIN=/opt/homebrew/opt/postgresql@14/bin
export REPO=$TMPDIR/investment-api-demo
export PYTHON=~/IdeaProjects/Investment-AI-Companion/.venv/bin/python
# Double quotes so $TMPDIR expands. Single quotes would leave it literal.
export DATABASE_URL="postgresql://demo@/investment_demo?host=$TMPDIR/iac-demo.h7TbGw&port=15432"
```

Stop the foreground API with Ctrl-C. For the coordinator-started API, inspect the
PID from its runfile first; a stale PID may belong to another process. Only send
TERM after confirming it is this demo's Uvicorn process:

```bash
API_PID=$(cat "$DEMO_DIR/api.pid")
ps -p "$API_PID" -o pid=,command=
# After confirming the process identity:
kill -TERM "$API_PID"
"$PG_BIN/pg_ctl" -D "$DEMO_DIR/data" -m fast -w stop
```

Restart PostgreSQL only when stopped (the options keep it socket-only), then
start Uvicorn in the foreground from the runtime directory. It must not contain
a `.env`; the clean environment and different working directory prevent loading
developer configuration. No real API keys are required for CRUD.

```bash
"$PG_BIN/pg_ctl" -D "$DEMO_DIR/data" status
# Only if stopped:
"$PG_BIN/pg_ctl" -D "$DEMO_DIR/data" -l "$DEMO_DIR/postgres.log" \
  -o "-k $DEMO_DIR -p 15432 -h ''" -w start
cd "$DEMO_DIR"
test ! -e .env && /usr/bin/env -i PATH=/usr/bin:/bin \
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$REPO" DATABASE_URL="$DATABASE_URL" \
  DEBUG=False BACKEND_CORS_ORIGINS='[]' OPENAI_API_KEY= \
  SECRET_KEY="$("$PYTHON" -c 'import secrets; print(secrets.token_urlsafe(32))')" \
  "$PYTHON" -m uvicorn main:app --host 127.0.0.1 --port 8081
```

Use Ctrl-C for this foreground restart; the old `api.pid` is not refreshed by
these commands. Check CRUD with the smoke script in a second terminal: the root
response alone is not a database health check because startup logs database
errors without necessarily stopping the API. Stop/start preserves database files.
