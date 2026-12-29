# Current Work State

## /ui DEGIRO-style instrument detail layout (Refs #166): 2026-12-29, in review

- Branch `cursor/ui-degiro-detail-166-a12f` from master `8c15e0b`.
  Refs #166. Slice 3 of the `/ui` overhaul. The agent does not merge.
- Completed: broker-style instrument header with name, ticker,
  type pill, exchange, currency, synthetic badge, and existing
  actions; facts, score, metrics, fund attributes, and price
  tiles as cards; metric tables in `.table-scroll`; PL/EN key
  `detail.facts`. `ListFilters.active` is the single catalog
  filter-active check. Slice 2 journal/work-state now records
  CI SQLite green on `2948cee` (run 51949436249) and the
  pre-existing `StarletteDeprecationWarning`. No disclaimer
  banner.
- Layout pass on `65d8f86`: facts in two columns from 900px
  with a full-width description; price tiles stack value,
  range, and source; `Dodaj wskaźniki` is secondary; metric
  row headers are normal case; score measure rows share one
  grey background. Catalog, watchlist, and import pages were
  rechecked and unchanged.
- QA follow-up on `385f5e6`: `Dodaj atrybuty` is secondary
  when an ETF or ETC has no fund-attributes row. Tests pin
  that link, each metrics-card `.table-scroll` wrapper, and
  the notes toggle `hx-target`.
- Not done: watchlist and import/form layouts (later #166
  slices). Models, schema, migrations, collectors, scoring,
  and AI adapters were not touched. PostgreSQL was not run
  locally.
- Tests (2026-12-29, Linux, no `.env`, `demo/` absent, the CI
  SQLite command):
  `python3 -m pytest -q -p no:cacheprovider -W
  error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-report=term-missing --cov-fail-under=80`:
  3348 passed, 287 deselected, coverage 96.77%, 1 warning
  (`StarletteDeprecationWarning`).
  `black --check --line-length 79 app/ui/catalog.py
  app/ui/queries.py tests/test_ui_catalog.py
  tests/test_ui_detail_layout.py tests/test_ui_pages.py`,
  `isort --check-only app/ui/catalog.py app/ui/queries.py
  tests/test_ui_catalog.py tests/test_ui_detail_layout.py
  tests/test_ui_pages.py`, and
  `flake8 app/ui/catalog.py app/ui/queries.py
  tests/test_ui_catalog.py tests/test_ui_detail_layout.py
  tests/test_ui_pages.py` are clean.
  `python3 scripts/check_comment_budget.py`: OK.
- Browser: before/after screenshots in
  `/opt/cursor/artifacts/issue-166-slice3/`. Heart, notes
  panel, keyboard focus, and catalog filters were exercised
  at 1280px and 375px.
- Known follow-up: QA measured a 12px page overflow at 375px
  (`scrollWidth` 372 vs `clientWidth` 360) from the header
  search. The same overflow is on master `8c15e0b`. This
  branch does not fix it.
- Console: QA did not reproduce the earlier HTMX CSP messages
  in 6 runs on `385f5e6` and 3 on master. Only the
  `favicon.ico` 404 appeared. The cause of the earlier report
  is unknown.
- Active agents: none. Blockers: none.
- Next action: GitHub Actions on this head, then review. Do
  not merge. Later slices: watchlist, import/forms.

## /ui DEGIRO-style catalog layout (Refs #166): 2026-12-26, merged

- Merged on master as `8c15e0b` (PR #189). The lines below
  describe the branch before the merge.

- Branch `cursor/ui-degiro-catalog-166-f224` from master `7be6ebf`.
  Refs #166. Slice 2 of the `/ui` overhaul. The agent does not merge.
- Completed: one `#global-search` field on `/ui`, bound to
  `#catalog-filters` so HTMX and a plain GET send `q` with the
  selects; catalog header actions, filter card, result count,
  scrollable instrument table, and empty state; clear-filters
  link when a filter is active; unclipped table focus outlines;
  sticky nav only from 900px with a single-row header. PL/EN
  keys `filter.clear` and `list.results`. PR #188 review Minors
  and Nits are addressed. No disclaimer banner.
- Not done: instrument detail, watchlist, and import/form
  layouts (later #166 slices). Models, schema, migrations,
  collectors, scoring, and AI adapters were not touched.
  PostgreSQL was not run locally.
- Tests (2026-12-26, Linux, no `.env`, the CI SQLite command):
  `python3 -m pytest -q -p no:cacheprovider -W
  error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-report=term-missing --cov-fail-under=80`:
  3321 passed, 287 deselected, coverage 96.77%.
  `black --check --line-length 79 app/ui/router.py
  app/ui/catalog.py tests/test_ui_pages.py tests/test_ui_shell.py`,
  `isort --check-only app/ui/router.py app/ui/catalog.py
  tests/test_ui_pages.py tests/test_ui_shell.py`, and
  `flake8 app/ui/router.py app/ui/catalog.py
  tests/test_ui_pages.py tests/test_ui_shell.py` are clean.
  `python3 scripts/check_comment_budget.py`: OK.
- QA on `fcbf54d`: test-only follow-up pins the header submit
  button `form="catalog-filters"`, clear-filters for each
  non-`q` filter, unfiltered HTMX OOB `#clear-filters`, and
  `/ui/companies/new`. Production code was not changed.
  `tests/test_ui_pages.py` and `tests/test_ui_shell.py`:
  54 passed. The CI SQLite command gave 3324 passed, 1 failed,
  287 deselected, coverage 96.77%. The failure is the timing
  test `test_hung_upstream_does_not_stall_other_routes`, which
  passed in isolation. The same local run printed the
  pre-existing `StarletteDeprecationWarning` (1 warning).
  CI SQLite on `2948cee` was green (Actions run 51949436249).
- Browser: before/after screenshots at 1280x800 in
  `/opt/cursor/artifacts/issue-166-slice2/`. Header search,
  select filters, clear-filters, empty state, and table focus
  were exercised. Console had no CSP or JS errors.
- Active agents: none. Blockers: none.
- Next action at merge: none on Slice 2. Slice 3 is the
  current section above. Later slices: watchlist, import/forms.

## /ui design tokens and DEGIRO-style app shell (Refs #166): 2026-12-25, merged

- Merged on master as `7be6ebf` (PR #188). The lines below
  describe the branch before the merge.

- Branch `cursor/ui-degiro-shell-166-3e5d` from master `d7a2b49`.
  Refs #166. Slice 1 of the `/ui` overhaul. The agent does not merge.
- Completed: design tokens and shared component CSS in
  `static/ui.css`; sticky header with brand, global search, and
  PL/EN switch; left nav on desktop and a horizontal bar below
  900px; `active_nav` and header search query in
  `app/ui/templating.py`; PL/EN catalog keys. Existing page
  markup is unchanged. No disclaimer banner.
- Not done: catalog, instrument detail, watchlist, and
  import/form layouts (later #166 slices). Models, schema,
  migrations, collectors, scoring, and AI adapters were not
  touched. PostgreSQL was not run locally.
- Tests (2026-12-25, Linux, no `.env`, the CI SQLite command):
  `python3 -m pytest -q -p no:cacheprovider -W
  error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-report=term-missing --cov-fail-under=80`:
  3314 passed, 287 deselected, coverage 96.77%.
  `.venv/bin/black --check --line-length 79 app/ui/templating.py
  app/ui/catalog.py tests/test_ui_shell.py tests/test_ui_pages.py
  tests/test_ui_catalog.py`,
  `.venv/bin/isort --check-only app/ui/templating.py
  app/ui/catalog.py tests/test_ui_shell.py tests/test_ui_pages.py
  tests/test_ui_catalog.py`, and
  `.venv/bin/flake8 app/ui/templating.py app/ui/catalog.py
  tests/test_ui_shell.py tests/test_ui_pages.py
  tests/test_ui_catalog.py` are clean.
  `python3 scripts/check_comment_budget.py`: OK.
- QA on `7a17f2f`: Medium gaps for `#global-search` prefill and
  the GET-only guard, plus escaping and lint-command nits, are
  fixed in the next commit.
- Browser: before/after screenshots at 1280x800 in
  `/opt/cursor/artifacts/issue-166-slice1/`. Header search and
  PL/EN were exercised. `favicon.ico` 404 is pre-existing.
- Active agents: none. Blockers: none.
- Next action: GitHub Actions on the QA follow-up head, then
  review. Do not merge. Later slices: catalog, detail, watchlist,
  import/forms.

## Remove the /ui disclaimer banner (Refs #184): 2026-12-24, merged

- Merged on master as `d7a2b49`. The lines below describe the
  branch before the merge.

- Branch `cursor/remove-ui-banner-184-a662` from master `5c04997`.
  Refs #184. The agent does not merge.
- Completed: the yellow disclaimer banner is gone from every `/ui`
  page. Markup in `base.html`, `.disclaimer` CSS, and the
  `disclaimer` catalog key are removed. No footer notice. Yahoo
  import outcome notice and the PL/EN switch stay. Tests assert
  the banner is absent on the main `/ui` pages in PL and EN.
- Not done: models, schema, migrations, collectors, scoring, and
  AI adapters were not touched. PostgreSQL was not run locally.
- Tests (2026-12-24, Linux, no `.env`, the CI SQLite command):
  3308 passed, 287 deselected, coverage 96.77%. black, isort,
  flake8, and the comment budget check are clean on this change.
- Active agents: none. Blockers: none.
- Next action: GitHub Actions on this head, then review. Do not
  merge.

## Ask rules for local settings and worktrees: 2026-12-23, in review

- Branch `chore/ask-rules-local-worktrees` from master `8b3dc00`.
  Przemek asked for ask rules on `.claude/settings.local.json` (Security
  L1 on PR #180) and on worktree copies under `.claude/worktrees/`
  (code review round 4 question on PR #180).
- Six `Edit` ask rules: the hook script, `.claude/settings.json` and
  `.claude/settings.local.json`, at the project root and at
  `/.claude/worktrees/*/`. The worktree rules spell out the dot
  directories because the docs do not say whether `**` enters them.
- Not verified in a running Claude Code: that a root-anchored rule
  matches a file under `.claude/worktrees/`. Check on this branch or
  after the merge: in a session started at the repository root, in
  acceptEdits mode, ask for an Edit of
  `.claude/worktrees/<name>/scripts/check_comment_budget.py`, where
  `<name>` is a worktree of a branch that has the script.
  That path is not a protected path, so a prompt comes only from the
  new rule.
- QA on `a4b788c`: pass; full CI SQLite command 3303 passed, 2 known
  #122 failures, 96.77%. Security: approve, doc notes fixed on top.
  CI on `a4b788c`: comment budget and PostgreSQL pass.
- Code review round 1 on `0307645`: ready with fixes; F1 to F3 fixed
  on top.
- QA on the fix delta: pass. Code review round 2 on `d8ef011`: ready
  with fixes; F4 to F6 fixed on top (docs and PR body only).
- `.gitignore` ignores `.claude/settings.local.json` and
  `.claude/worktrees/` (Przemek's decision). He declined user-level
  absolute rules and authorized the merge after review of this delta.
- QA on `1f91aec`: pass; its notes fixed on top.
- Next action: code review on the `.gitignore` delta, then Rebase and
  merge.

## Comment budget: 2026-12-23, merged

- Merged by Przemek's decision on 2026-12-23 as `8b3dc00` (PR #180,
  Rebase and merge). The check stays optional in branch protection.

## Empty-database migrations (Refs #8, Refs #10): 2026-12-10, merged

- Merged by Przemek on 2026-12-10 as `45fc78b` (PR #177). Follow-ups:
  #179 (0012), and a possible issue for 0007's matching cleanup gap.

- PR #177, branch `cursor/migrations-from-empty-efd9`, on master
  `af300d7`. Code review round 2 reviewed `e223ee5`; its findings F6,
  F8, and F9 are fixed on top. QA rounds 6 and 7 passed and Security
  rounds 6 and 7 approved with nits (`c362056`, then `607fe22` and
  QA's `30c18e2`); the round-7 case and nits are fixed in the commit
  after `30c18e2`. The agent does not merge.
- The PR adds Alembic revision `0013` (head; revises `0012`) and an
  API contract change: `revenue`, `net_income`, `total_assets`,
  `total_liabilities` and `total_equity` are JSON strings with 8
  decimal places. The PR body has to say both before Przemek decides.
- Done earlier: money as `Numeric(28, 8)` through `MoneyAmount`,
  revision `0013`, F2 primary-key adoption check, D1, D2, F4, F5, the
  QA round-2 probes, security round 1 (M1, L1, L2, N1 to N4), QA
  rounds 3 to 5, and N5 (journal, 2026-12-09 entries). `/ui` verified
  in Chrome by the coordinator on 2026-12-09.
- Done in code review round 2 fixes (journal, 2026-12-10): 0013 copies
  `financial_metrics` on SQLite with foreign keys off and keeps a row
  whose company is gone (F6); DATABASE_SETUP.md items 5 to 7 (F8);
  `prepare_database` defaults to `upgrade_versioned=False` (F9).
  Round 6: the copy's cleanup no longer hides the error or leaves
  foreign keys off when SQLite rolled back by itself. Round 7: a
  failed `ROLLBACK` is retried, and a transaction that stays open is
  discarded by closing the connection, so a partial copy is never
  committed.
- Follow-up: issue #179 (0012's orphan and foreign-key problem on
  `fund_attributes`, and its SQLite downgrade casting `'1_000'` to
  1.0). 0012 stays unchanged in this PR. 0007's copy has the same
  cleanup gap as Security round 6's Low and needs a follow-up issue.
- Not done: PostgreSQL not run locally (CI runs it). The README and
  api-demo stamp list says "until/after PR #177 reached `master`";
  put the merge time there when it lands.
- Tests (2026-12-10, macOS, no `.env`, the CI SQLite command):
  3228 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 287 deselected, coverage
  96.70%. black, isort, flake8 clean on the changed Python files.
- Active agents: none on this branch. Blockers: none.
- QA and Security round 8 passed on `7116886`; the round-8 doc nit
  and an unreachable guard were fixed on top.
- Code review round 3 on `61bcb18`: ready with fixes (one Minor, F10,
  fixed on top together with the `LeftoverBatchCopyError` wording).
- Next action: Przemek reviews 0001 and 0013 and decides the merge
  ("Rebase and merge"). Open question: a follow-up issue for 0007's
  matching cleanup gap.

## Seed guard for setup_database.py (Refs #171): 2026-12-04, merged

- Merged to master on 2026-12-08.
- Branch `cursor/block-seed-on-production-db-b891`, rebased onto
  master `38f03d2` (with #176) on 2026-12-08. Pull request #175.
  The Code Reviewer reviewed `fe95ece` (round 1). The round-1 fixes
  are pushed on top of it; QA and Security passed `cadd0c6`, and the
  Code Reviewer round 2 said ready with fixes (F6, docs only, done).
  The rebase conflicted only in the journal and this file. Refs #171.
  Refs #136. No Alembic revision. The agent does not merge.
- Completed: `python setup_database.py --seed` refuses a PostgreSQL
  URL (including `postgres://`, a driver suffix, and the code
  default when `DATABASE_URL` is unset), any other non-SQLite URL,
  an unreadable URL, and a database that already has a company.
  Exit status 1, a message on stderr, no URL in it. The engine is
  imported only after the URL check allows the command. An empty
  SQLite file, including one with empty tables from a tables-only
  run, can still be seeded. `--allow-sample-seed` is the only
  override; prefixes and `=value` forms exit 2. With the flag, the
  seeder still skips a database that already has a company.
- Review fixes: the sample seed is one transaction, so a failure
  leaves no sample rows and the line `No sample rows were written`
  stays true. `CompanySchemaError` and `ThesisSchemaError` are
  printed after the fixed failure line, because their text is fixed
  and names the Alembic command; every other error stays hidden.
  `printable_setup_errors()` is the one list of such types. Tests
  now pin an empty companies table and URL-free refusals for
  unreadable and non-SQLite URLs. `DATABASE_SETUP.md` says what the
  override still changes (missing tables).
- QA round 2 fixes: a failure after the seed commit,
  such as a broken stdout during a success print, now says the sample
  rows are stored instead of "No sample rows were written".
  `seed_sample_data` returns True after its commit and
  `setup_database.py` prints the success line. Same-session tests pin
  the rollback in `seed_sample_data`.
- Code review round 1 fixes: the legacy sample rows
  are stored with `is_synthetic` true and source `demo` (F1). The
  v1.0 path in `DATABASE_SETUP.md` and `README.md` runs
  `alembic stamp head` right after the tables are created (F2).
  `docs/ide-startup.md` no longer runs `setup_database.py` in a
  shell without `DATABASE_URL` (F4). A setup failure that is not a
  schema error prints the exception class name and a pointer to
  Troubleshooting, never `str(exc)`. `--allow-sample-seed` without
  `--seed` exits 2. F5 (PR body) is for the coordinator.
- Tests (2026-12-04, no `.env`, `DATABASE_URL` unset): the CI SQLite
  command gives 2770 passed, 2 failed, 258 deselected, coverage
  96.99%. The 2 failures are the known #122 tests in
  `tests/test_price_bar_migration.py`. black, isort, and flake8 are
  clean on the changed Python files. PostgreSQL was not run locally; it runs in CI after the
  push. `setup_database.py` is outside the CI coverage set, same as
  before. No live market-data calls.
- After the rebase onto `38f03d2` (2026-12-08, macOS, no `.env`,
  the CI SQLite command): 2944 passed, 2 failed, 260 deselected,
  coverage 96.85%. The 2 failures are the known #122 tests in
  `tests/test_price_bar_migration.py`, as on master on this machine.
- Active agents: none on this branch. Blockers: none.
- Next action: both CI jobs on the rebased head, then Przemek's
  merge decision ("Rebase and merge"). Do not merge. PR #167 and
  PR #177 rebase after this one merges.

## Local PostgreSQL backup and restore (Refs #170): 2026-12-04, merged

- Merged to master on 2026-12-08 (head `38f03d2`).
- Branch `cursor/postgres-backup-restore-c3ac`, PR #176 to master,
  based on master `9062f72`. Refs #170. #170 stays open (the #173
  setup note will link the page). No Alembic revision and no stored
  data change. The CI PostgreSQL job installs `postgresql-client-16`.
  The agent does not merge.
- Head: `a3bfd3c` plus the code-review round-1 fixes, pushed by the
  coordinator. CI on `a3bfd3c` was green (run 47292852930: SQLite
  passed, PostgreSQL 260 passed). Check CI again on the new head.
- Completed:
  - `scripts/postgres_backup.py` backs up with `pg_dump -Fc` and
    restores with `pg_restore` into a different empty database.
    The URL is parsed once with `make_url`. The password goes to
    the tool as `PGPASSWORD`, never on the command line, and no
    message shows it.
  - The dump file is created with `O_EXCL` and mode `0600` and
    removed unless the dump succeeds. The default directory is
    outside the repository; a path inside it is refused.
  - Restore refuses the live database, a non-empty target (unless
    `--allow-non-empty`), and URLs it will not use.
  - `PG*` environment variables are ignored everywhere: the client
    gets an allowlisted environment, and the in-process emptiness
    check connects with every `PG*` variable removed and port 5432
    when the URL has none.
  - Exit 2: refused before any tool ran. Exit 1: something failed,
    either the tool, or before it the dump directory or file could
    not be created or the restore target could not be opened.
  - `docs/postgres-backup.md` documents commands, checks, retention,
    and exit codes.
- Not done: off-site copies and encryption (#56), server backups,
  the local v1.0 setup note (#173).
- Tests on the new head: the CI SQLite command gives 2869 passed,
  2 failed (#122, unrelated), 260 deselected, coverage 96.85%.
  PostgreSQL integration is not run on this Mac; CI runs it.
- Active agents: none. Blockers: none.
- Next action: Code Review round 2 on the new head (`/review-pr
  176`), then Przemek's merge decision. Do not merge.

## Yahoo import in /ui (#172): 2026-12-02, in review

- Branch `cursor/yahoo-import-ui-172-eade`, from master `71ec7d5`.
  Refs #172. Refs #54. No Alembic revision. The agent does not merge.
- Completed: `GET`/`POST /ui/import`, a refresh on the instrument
  page, and a prices-only watchlist refresh. They call
  `fetch_company_data`, `fetch_financial_metrics` (stocks), and
  `refresh_prices`. Before anything is stored, an invalid ticker
  is 422, no data is 404, and a provider failure, rate limit, or
  deadline is 502. After the company is stored, a later failure
  is a 303 with `?notice=`. The watchlist refresh is always a
  303. A generic provider failure after the save says the save
  was partial. A rate limit stops later calls. Provider text is
  not shown. Manual, demo, and fixture metrics and fund rows stay.
  PL and EN. Yahoo personal-use terms are on the import form.
  The HTMX list fragment includes the notice. QA gaps from
  `aebaa76` are tests on this branch.
- Not done: no change to models, schema, collectors, collector
  routes, scoring, or AI adapters. The HTTP routes still collapse
  rate limit and deadline into `Data provider error`; the page
  reads the guard's fixed sentences before that. fetch-company
  still stores the company as `manual` and does not set
  `is_synthetic` from the collector. An ETC Yahoo calls `EQUITY`
  is still created as `STOCK`. AUM is still hand-entered when
  Yahoo has no dated value. No scheduled refresh.
- Tests: no `.env`. SQLite 3.45.1, the CI command: 2697 passed,
  258 deselected, coverage 96.98%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2697 deselected. black, isort, and flake8 passed on
  the changed Python files. No live market-data calls.
  `tests/test_ui_yahoo_import.py`: 39 passed. The ETC case requires
  `notice=imported`. A price failure after metrics is
  `notice=partial`. An unknown notice is not echoed.
- Active agents: none on this branch. Blockers: none.
- Next action: GitHub Actions (SQLite and PostgreSQL) on this head,
  then review. Do not merge.

## Fund AUM as Decimal (#142): 2026-12-01, merged

- Merged to master on 2026-12-08. #169 closed without a merge.
- Branch `cursor/fund-aum-decimal-b33b`, from `origin/master`
  `d328773`, rebased onto master `7f4273a` (with #176 and #175) on
  2026-12-08 at Przemek's request. Pull request #167. #169 carries
  the commits from before the 2026-12-04 rebase; close it without a
  merge. Refs #142. One Alembic head: `0012` revises `0011`.
- Done: `fund_attributes.aum` is a decimal end to end. PostgreSQL
  stores `NUMERIC(24, 8)` (sixteen digits before the point, so
  `1e15` fits; `Numeric(20, 8)` stops below one trillion). SQLite
  stores the canonical 8-place string as TEXT, the same pattern as
  a price. The API returns that string (`0.10000000`, not a JSON
  number). Input still accepts a JSON number or a numeric string.
  TER stays a float. The `/ui` form still shows the shortest exact
  text, and the detail page and the score section format the
  `Decimal` without passing it through `float`.
- Migration `0012`: upgrade rewrites each stored float and keeps
  null. The conversion uses the shortest exact text of the float
  (`extra_float_digits = 3` and `aum::text::numeric` on PostgreSQL;
  Python `repr` on SQLite). `9999999999999998` stays that integer.
  `float8::numeric` and SQLite `CAST AS TEXT` turn it into `1e16`.
  A non-finite value, or one that does not fit `Numeric(24, 8)`,
  stops the upgrade before any row changes and leaves the version
  at `0011`. Downgrade returns the column to FLOAT. SQLite uses
  batch mode. The non-negative check is recreated on PostgreSQL so
  it is not left as a float comparison. On SQLite that check
  compares the text with the text `'0'`: a leading `-` is refused,
  other non-numeric text is not. Ordering the text column is
  lexical, and no query orders AUM. The `demo` source label is
  unchanged. NaN and infinity from the repository say `aum must be
  finite`.
- A cell that is not a decimal (for example text `1e+308` planted
  outside the write path) is missing data. The page and the JSON
  read stay 200.
- Tests: SQLite 3.45.1, the CI command, 2662 passed, 262
  deselected, coverage 96.68%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  262 passed, 2662 deselected. No live market data.
- Tests on this head (2026-12-08, macOS, no `.env`, the CI SQLite
  command): 2981 passed, 2 failed, 264 deselected, coverage 96.63%.
  The two failures are the #122 float-boundary tests in
  `tests/test_price_bar_migration.py`, which fail the same way on
  clean master on this machine. `alembic heads`: `0012`. PostgreSQL
  runs in GitHub Actions.
- QA and Security on `174ef70` (CI green there): the edit form
  showed `UnreadableAum()`, a stored tiny exponent was not rounded,
  non-ASCII digits were accepted, and the SQLite check sentence was
  wrong. All fixed with tests that failed first; see the journal.
  After the fixes: 2682 passed, the same 2 #122 failures, coverage
  96.88%.
- Active agents: none. Blockers: none.
- Code review round 1 (`/review-pr 167`, terminal only) on
  `d5aa770`: 1 Critical (stale docstrings on the AUM cap), 3 Minor
  (wrong 422 sentence from `1e20`, an untested boolean check, no undo
  steps in the body). All fixed.
- Code review round 2 (terminal only) on `e800238`: ready with fixes,
  2 Minor. F5: an amount that rounded up to `1e16` got "aum exceeds
  Numeric(24, 8)", and one just above `1e15` rounded down and was
  accepted; both now get the cap sentence, because the write model
  and the repository compare with `AUM_MAX` before rounding. F6: this
  section and the PR body named the pre-rebase base and commits.
  Both fixed.
- Next action: both CI jobs on this head, then Przemek's merge
  decision ("Rebase and merge"). Close #169 without a merge. Open
  for Przemek: close #142 by hand after the merge (the body says
  Refs), and whether `docs/api-demo.md` should say that the score
  API prints AUM with 8 places.

## Score review notes after #165 (Refs #164): 2026-12-01, in review

- Branch `cursor/score-cr-followups-164-48f7`, from master `86b64d4`.
  That tip had not moved. Pull request #165 is merged there. Refs
  #164. #164 stays open until this pull request merges. No Alembic
  revision. The agent does not merge.
- Completed:
  - M1: `score_view.build` requires `price_metrics` as a keyword-only
    argument, so a fund page cannot omit it and lose the price
    reasons or read the bars twice. The JSON route still passes None,
    and `_fund_figures` still reads the bars in that case. The #165
    journal line that said the opposite is corrected.
  - M2: one `utc_today`, inside `compute_score`. `on_date` None means
    that day. The page and the JSON route no longer keep their own
    clocks. Direct tests pass `on_date`. HTTP tests replace the one
    function.
  - M3: the research-panel docstring names `data-plain-fallback` as
    the only HTMX repeat.
  - Nits: the dead stock `price_metrics = None` reset is gone. The
    size sentence's "1 X counts as 1 Y" comes from `SIZE_CURRENCIES`.
    A field-by-field test matches `compute_score` to the JSON score.
- Not done: #142, #152, and #155. Scoring rules and the JSON shape
  are unchanged.
- Tests: no `.env`. SQLite 3.45.1, the CI command: 2658 passed, 258
  deselected, coverage 97.22%. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`,
  DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2658 deselected. black, isort, and flake8 passed on the
  changed Python files. No live market-data calls.
- Active agents: none on this branch. Blockers: none.
- Next action: GitHub Actions (SQLite and PostgreSQL) on this head,
  then review. Do not merge.

## Score UI follow-ups from #163 (Refs #164): 2026-12-01, in review

- Branch `cursor/score-ui-followups-164-48f7`, from master `d328773`.
  That tip had not moved. Refs #164. Refs #163. One pull request to
  master. No Alembic revision. The agent does not merge.
- Completed:
  - M1: removed the dead `price_metrics is None` fallback in
    `app/ui/score_view.py` and the test that called `build` without
    metrics. `detail_page` is the only production caller and always
    passes the page's metrics. A stock still ignores them.
  - M2: `score.size_fx` in both catalogs uses `{currencies}`, filled
    from `SIZE_CURRENCIES` on the page.
  - M3: `compute_score` in `app/instrument_score.py` is the shared
    call for `app/api/scores.py` and `app/ui/score_view.py`. Scoring
    rules and the JSON shape are unchanged. The caller passes the
    score day.
  - QA Low, included: an HTMX research-panel request now returns the
    instrument 404 when the company row is already gone. It returned
    200 before. The new test failed on that 200, then passed.
- Not done: #142, #152, and #155. This branch does not edit models,
  migrations, collectors, or AI adapters. The weights settings page,
  the compare view, and the scale ends on the page stay out.
- Tests: no `.env`. SQLite 3.45.1, the CI command: 2657 passed, 258
  deselected, coverage 97.22%. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`,
  DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2657 deselected. black, isort, and flake8 passed on the
  changed Python files. No live market-data calls.
- Active agents: the backend Developer may still be on #142, #152,
  and #155. This branch did not see their files. Blockers: none.
- Next action: GitHub Actions (SQLite and PostgreSQL) on this head,
  then review. Do not merge.

## Five years of prices for return_3y (#154): 2026-11-30, in review

- Branch `feat/154-three-year-prices`, pull request #162, rebased onto
  `origin/master` `3014e40`. Refs #154, Refs #28. It started from
  `fd67e1b`. Przemek approved the rebase and the force-push on
  2026-12-01 at 09:41.
- Completed: `POST /api/v1/instruments/{id}/prices/refresh` asks the
  collector for `PRICE_HISTORY_PERIOD = "5y"` instead of the default
  `1y`. Each anchor is the last close on or before its target date,
  and a window of exactly one or three years starts just after it, so
  even `return_1y` and the one-year volatility and drawdown were
  missing after one refresh. yfinance has no `3y` period.
- Live check (real Yahoo, temporary database, 2026-11-30): SPY,
  VWCE.DE, AAPL, PKN.WA each stored 1,252 to 1,273 bars, and all four
  price metrics are numbers. VWCE.DE now gets a fund score from
  volatility and drawdown; SPY from cost, volatility, and drawdown.
- Code review round 1 on `ec5060c`: 1 Important (the new fund-score
  test read the real date and would fail from 2027-01-01; the date is
  now frozen), 3 Minor (counts without a commit, the stock/ETF/ETC test
  stored all three as STOCK, a missing status check). All fixed.
- Tests on the head after the round-1 fixes: full suite with
  `-W error::DeprecationWarning` and coverage: 2616 passed, 3 failed (the known local ones: two 0006 float tests,
  #122, and the `run_demo` `.env` test); coverage 97%. The run_demo
  refresh test pinned 252 fake bars and now expects 1,260. A mutant
  back to `1y` fails six tests.
- Parallel: pull request #163 (the score section, #35) is merged on
  master at `3014e40`. It is not part of this branch.
- Review notes on this head: `return_3y` start is exactly
  `2023-09-29`, and `docs/api-demo.md` says five years is enough for
  an instrument with at least three years of history; a shorter
  listing stays `insufficient_history`.
- Tests on this head: SQLite 3.45.1, the CI command, 2655 passed,
  258 deselected, coverage 97.21%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2655 deselected. No live market data. The two #122
  float tests pass on this SQLite (3.45.1).
- Active agents: none. Blockers: none.
- Next action: GitHub Actions (SQLite and PostgreSQL) on this head,
  then Przemek's merge decision.

## Instrument score on /ui (#35, UI part): 2026-11-30, merged

- Pull request #163 was merged by Przemek. Master is `3014e40`.
  The lines below describe the branch before the merge.

- Branch `feat/35-score-ui` from `origin/master` `fd67e1b`. Refs #35.
  No Alembic revision, no model, scoring, or API change.
- Completed: a read-only score section on `/ui/instruments/{id}` for
  STOCK, ETF, and ETC (`app/ui/score_view.py`,
  `app/ui/templates/partials/score_section.html`, catalog keys,
  `format_decimal`, CSS). Same calls as the JSON score route.
- Fix round after QA, Security and the Chrome check (PR #163, from
  head `4547ab3`): ratios in their stored units (fractions as
  percents, debt-to-equity as a stored percent), the price block's
  reason on a missing price figure, the real window length in the
  window text, one read of the price bars per ETF/ETC page
  (`InstrumentPage`, optional `price_metrics` on
  `load_score_inputs`), the QA test gaps, and `build` without the
  unused `today`. No model, schema, scoring, or API change.
- Tests on the head after code review round 3: full suite with
  `-W error::DeprecationWarning` and coverage: 2648 passed, 2 failed
  (the known #122 float tests in `tests/test_price_bar_migration.py`;
  the `run_demo` `.env` test passes in this clean worktree); coverage
  97%. black, isort, flake8 clean on the changed Python files.
- Chrome check of the fix round (main session, demo on a scratch
  database): ratios in percent, "brak danych: za krótka historia" on
  the price figures; totals unchanged (74,31 stock, 65,21 ETF).
- QA and Security on `5280240`: both approve. QA's two test gaps
  (the research page score, the English "no prices" reason) and two
  nits (a dead `item.value is None` check, a stock reads no bars) are
  closed in `10655ac`; each new test fails on its mutant.
- Code review round 1 on `10655ac`: 1 Important (pre-existing: the
  plain research page dropped the fund and price blocks; it now builds
  from `get_instrument`), 3 Minor (the no-score hint ignored zero
  weights; a stored value the scale refuses showed a bare "no data",
  renamed in round 2 to "wartość, której ta skala nie ocenia"; journal times and counts). Also from the
  reviewer's questions: "typu „akcja”" in quotes, and no
  partial-coverage note when there is no total. All fixed in the next
  commit.
- Not done: the weights settings page, the compare view, and the
  scale ends on the page (needs a public accessor from the backend).
- Active agents: none. Blockers: none.
- Code review round 2 on `836a9a3`: 3 Minor, all fixed in the next
  commit: the reason now reads "wartość, której ta skala nie ocenia"
  and needs a dated value (a P/E of -5 is refused, a P/E of 50 scores
  0, so "outside the scale" named the wrong rule); `detail_page` takes
  the whole `InstrumentPage`; the PR body. EN quotes the type too.
- Code review round 3 on `d1d70fa`: 2 Minor, fixed in the next
  commit: the plain research page answers 404 when the company is
  deleted during the request (it raised AttributeError since round
  1), and this file's stale reason text and count.
- Next action: Przemek's merge decision ("Rebase and merge").

## Yahoo instrument type and fund attributes (#153): 2026-11-27, merged

- Pull request #160 was merged by Przemek (head `45b9916`, master
  `fd67e1b`). Owner steps after the merge (VWCE.DE to `ETF`, manual
  TER and AUM) were sent to him on 2026-11-30. The lines below
  describe the branch before the merge.

- Branch `feat/153-yahoo-fund-type`, pull request #160, from
  `origin/master` `51eb7c4`. Refs #153, Refs #54, Refs #28. Design
  `docs/superpowers/specs/2026-11-27-yahoo-fund-type-design.md`. No
  Alembic revision.
- Completed: the company dict has `instrument_type` (Yahoo `EQUITY`
  is `STOCK`, `ETF` is `ETF`; the fake names `STOCK`, `ETF`, `ETC`).
  `fetch-company` creates with that type (None stays `STOCK`); a
  refresh never changes the stored type (Przemek's decision on review
  round 1; the requirements doc, US4.1 and section 7, now says so).
  Yahoo fund attributes: TER (`netExpenseRatio / 100`)
  and issuer (`fundFamily`); no AUM (undated, Przemek's decision on
  review F2). `upsert_collected` never overwrites another source; a
  manual, demo, or fixture row answers `kept` without a provider call,
  and the other collector's row answers `kept` after it. The
  response adds `instrument_type` and `fund_attributes` (`created`,
  `updated`, `kept`, `unavailable`, `provider_error`). The instrument
  page shows `yahoo_finance` as a collector row's source.
- Reviews: QA and Security on `5f54049` (fixed in `676c354`; QA
  re-check approved). Code review round 1 on `676c354`, terminal only:
  2 Critical (the page showed "no data" as the source of a Yahoo row;
  the AUM was dated by the fetch day), 3 Minor (one status for three
  cases, two Yahoo calls per ETF, stale PR body). All fixed in the
  next commit; F2 by Przemek's choice not to store Yahoo AUM.
- Live check after the fixes (real Yahoo, temporary database): SPY
  `ETF`, TER 0.0945%, no AUM, fund score 90.55 from cost alone, page
  source `yahoo_finance`; VWCE.DE `ETF`, issuer only, no score.
- Known gaps: an ETC is set by hand; VWCE.DE, stored as `STOCK`
  before this change, is set to `ETF` once on the form (owner action);
  AUM and, for VWCE.DE, TER need a manual entry (kept on refresh); fund prices for volatility and
  drawdown are #154; the non-atomic source check is #161.
- Code review round 2 on `aacec20`: F6 Critical (a manual save during
  the provider call was overwritten, from the early read) fixed with
  `populate_existing()` and a test; F7 and F8 docs.
- Tests on the head after the round-2 fixes: full suite with
  `-W error::DeprecationWarning` and coverage: 2611 passed, 3 failed (the known local ones: two 0006 float tests,
  #122, and the `run_demo` `.env` test, which passes in a clean
  checkout); coverage 97%. black, isort, flake8 clean.
- Undo: reverting the code leaves the data. Instruments created as
  `ETF` stay `ETF`, and `yahoo_finance` fund rows stay; change the type
  on the edit form and delete the fund row there.
- Active agents: none. Blockers: none.
- Code review round 3 on `ce2a504` (QA approved first): 0 findings,
  verdict ready. Three stale doc sentences it listed are fixed in the
  next commit (docs only, not re-reviewed).
- Next action: Przemek's merge decision ("Rebase and merge"). Then
  #154.

## Team agent subagents (#143): 2026-11-27, merged

- #146 to #150 and #157 were merged by Przemek on 2026-11-27. The
  `researcher` agent is still missing: its Grok prompt is not in the
  repository.

## Fund attribute forms (#28, #34): 2026-11-27, merged

- Pull request #131 was merged by Przemek on 2026-11-27 with
  "Rebase and merge" (`c94c54e` is the master head after it). The
  lines below describe the branch before the merge.

- Branch `cursor/ui-fund-attributes-forms-98e5`, pull request #131.
  Refs #34 and Refs #28; both issues stay open. Written by a Cursor
  agent on 2026-11-12 and 2026-11-18. Rebased by Claude on
  2026-11-27, at Przemek's request, onto `origin/master` `9e114a6`
  (after #141, #144, #145, and #151). Only the journal and this file
  conflicted; both sides were kept. No Alembic revision.
- Completed: `GET` and `POST /ui/companies/{id}/fund-attributes/new`,
  `.../edit`, and `.../delete`. Create and edit validate with
  `FundAttributesCreate` and `FundAttributesUpdate` and write
  through `FundAttributesRepository`; delete calls
  `FundAttributesRepository.delete` and reuses `confirm_delete.html`.
  None of them call the JSON API or read the demo-seed header.
  Create stores `manual` and `is_synthetic` false; update stores
  `manual` and keeps `is_synthetic`. Posted `source` and
  `is_synthetic` are ignored.
- TER is a percent on the form (0 to 100; `0.07` means 0.07%) and a
  fraction in the row, converted with `Decimal`. TER and AUM take
  one decimal comma; two separators are 422. `as_of` is required on
  create and on edit.
- Review round 1 (code-reviewer, terminal only, on `4cabd87`):
  2 Critical, 3 Important, 2 Minor, all fixed:
  - a blank `as_of` on edit was a 400 that blamed uniqueness (the
    repository refuses to clear `as_of` since #139); now 422
    "required";
  - TER `1e1000002` was a 500, `100.00000000000000001` was stored
    as 100%, `0_07` as 7%, `-0` as -0; now 422 or 0;
  - the edit form rounded AUM to 12 significant digits, so any save
    rewrote the amount; now the shortest exact text;
  - this file and the PR body described the branch before the
    rebase; three lines of the #130 journal entry were lost in a
    rebase resolution and are restored;
  - three identical `except` blocks in the delete handler.
- Review round 2 (terminal only, on `0a05c84`): 0 Critical,
  0 Important, 3 Minor, all fixed: AUM refuses `_` and stores `-0`
  as 0; the journal time; an unused argument. AUM also refuses an
  ambiguous comma such as `250,000` (Claude's call on the reviewer's
  question; Przemek can revert it).
- Przemek's answers (2026-11-27): AUM accepts a decimal comma like
  TER (done here); #142 (AUM as `Decimal`) covers the `/ui` form
  path too; the source of a company's price is never `manual`, it is
  always fetched from the network. The fund block on the detail page
  still shows no source for a manual row; not changed here.
- Known gap: the metrics edit form shows numbers with the same
  12-digit rounding the AUM field had (pre-existing, issue #152).
- Leftover: an ETF or ETC changed to STOCK keeps its row; the form
  routes answer 404 then. `GET /new` with a row redirects to edit;
  `POST /new` with a row is 400. Yahoo still does not collect fund
  attributes.
- Tests: the full suite with `-W error::DeprecationWarning` gave
  2531 passed (after round 2) and 3 failed, the known local ones (two 0006 float
  tests, #122, and the `run_demo` `.env` test). black, isort, and
  flake8 pass on the changed Python files. The UI was checked
  through the test client, not in a browser.
## Real stock metrics from Yahoo, TTM snapshot: 2026-11-27, merged

- Pull request #151 was merged by Przemek on 2026-11-27 with
  "Rebase and merge" (`9e114a6` is the master head after it).
- Branch `feat/yahoo-ttm-metrics`, pull request #151, rebased on
  `origin/master` `37675ef` (first cut from `8d8c4ca`).
  Refs #54, Refs #35. Design
  `docs/superpowers/specs/2026-11-27-yahoo-ttm-metrics-design.md`,
  plan `docs/superpowers/plans/2026-11-27-yahoo-ttm-metrics.md`.
  Approach A, chosen by Przemek; built subagent-driven, his choice.
- Done: `POST /api/v1/data-collection/fetch-financial-metrics` is no
  longer a placeholder. It stores Yahoo `info` ratios as one row with
  `period_type="ttm"`, dated by `mostRecentQuarter`, source
  `yahoo_finance` (or `fake`). A refresh in the same quarter replaces
  the values; a row from another source (for example `manual`, any
  case of `ttm`) gives 409 and stays. 404 for an unknown company or
  no data, 400 for a fund, 502 for a provider error.
- Live probe (2026-11-27, needs #144's fix, so run on a temporary
  copy with it): AAPL, PKN.WA, CDR.WA all scored `4 of 4`.
- Tests: the full suite with `-W error::DeprecationWarning` on the
  round-2 fixes gave 2460 passed and 3 failed, the known local ones
  (two 0006 float tests, #122, and the `run_demo` `.env` test, which
  passes in a clean checkout).
- Review round 1 on #151 (code-reviewer, terminal only, on
  `0ef88d7`): 1 Critical (the API guide said P/E and P/B follow
  `updated_at` and left out EV/EBITDA and the cache; "one TTM row per
  company"; base commit and test count), 3 Minor (a huge int failed
  the whole fetch; `.first()` without ORDER BY when two rows match;
  untested error details and `updated_at`). All fixed, with tests
  that fail without the code fixes. Four questions went to Przemek.
- Review round 2 (terminal only, on `f91f263`): 0 Critical,
  0 Important, 2 Minor (journal layout; the 409 detail from an
  unordered query). Both fixed; the lookup orders by id.
- Not done, follow-ups: the `FinancialMetrics` response has no
  `source` field (the score shows each figure's source); a second
  concurrent fetch of a new quarter answers 502; a future
  `mostRecentQuarter` is accepted; history from the statements
  (approach B); ETF typing and fund attributes from Yahoo.
- Active agents: none. Blockers: none (#144 is merged, so real
  fetches work on this branch). This is not approval.
- Next action: ETF typing and fund attributes from Yahoo.

## Real Yahoo calls failed on a positional timeout: 2026-11-26, merged

- Pull requests #144 (this fix) and #145 (the AGENTS.md usage
  threshold for the Grok bot only) were merged by Przemek on
  2026-11-27 with "Rebase and merge" (`37675ef` is the master head
  after both).
- Branch `fix/yahoo-positional-timeout`, from `origin/master`
  `8d8c4ca`. Refs #54. Przemek's goal (2026-11-26): use the app
  himself on real data as soon as possible. UI work waits for a
  dedicated UI agent; backend work goes first.
- Found by a manual probe with `DATA_COLLECTOR=yahoo` against real
  Yahoo (AAPL, PKN.WA, VWCE.DE): every `fetch-company` was 502.
  `_with_capped_timeout` added `timeout=` as a keyword, but yfinance
  1.7 `YfData.cache_get` passes it by position, so `Ticker.info`
  raised `TypeError: got multiple values for argument 'timeout'`.
  The offline tests only called the wrapped methods with a keyword.
- Done: the wrapper binds the call with `inspect.signature` and
  replaces the timeout wherever it was passed. A new test fails on
  master with the same `TypeError`. After the fix the probe stored
  the three instruments and about 250 daily bars each.
- Gaps the probe showed (not fixed here, the next backend work):
  - `POST /data-collection/fetch-financial-metrics` is still a
    placeholder, so a real stock's score is `0 of 4`.
  - A fetched ETF (VWCE.DE) is stored as `STOCK`, and Yahoo fund
    attributes (TER, AUM) are not collected.
  - The price refresh fetches one year, so `return_3y` is always
    `insufficient_history`; AAPL's `return_1y` was too.
- Tests: the CI command gave 2422 passed and 3 failed, coverage
  97.38%. The failures are local only and fail on master too: the
  two 0006 float tests (#122) and
  `test_run_demo::test_child_process_does_not_inherit_dotenv_database`
  (the ignored `demo/` folder in this checkout). Lint passed.
- Pull request #144. Review round 1 (code-reviewer, terminal only):
  0 Critical, 0 Important, 2 Minor, both fixed (a test on the real
  yfinance `cache_get` chain, a docstring line).
- Pull request #145 (separate): the AGENTS.md usage threshold
  applies to the Grok bot only, Przemek's decision of 2026-11-26.
- Active agents: none. Blockers: none. This is not approval.
- Next action: Przemek reviews #144 and #145. Then the real
  financial metrics from Yahoo.

## Fund-attribute AUM trio on PUT (#139): 2026-11-23, merged

- Pull request #141 was merged by Przemek on 2026-11-27 with
  "Rebase and merge" (`e4a06fb` on master). Closes #139.
- Branch `fix/fund-attributes-aum-partial-139`, from `origin/master`
  `8d8c4ca`.
- Done: `FundAttributesRepository._check_aum` decides by the keys a
  PUT sends. `aum_currency` or `aum_as_of` without `aum` is 400,
  also as `null`. `{"aum": null}` clears all three on an update too;
  before, it kept the currency and the date, which #139 did not
  list. `{"as_of": null}` is 400 too, the rule `create` already had
  (found in review round 2). `docs/api-demo.md` and the PUT
  docstrings state both rules.
- Not done: rows already stored with a broken trio are not repaired.
  The score treats them as no data or `unsupported_currency`.
- Tests: the CI command gave 2426 passed and 2 failed (the local-only
  0006 float tests, #122), coverage 97.40%. Lint passed.
- Not run: PostgreSQL locally (GitHub Actions runs it).
- PR #140 was merged by Przemek on 2026-11-23 (`8d8c4ca`, the same
  tree as `c889ebf`), and its branch was deleted at his request.
- Active agents: none. Blockers: none. This is not approval.
- Review round 1 (code-reviewer, terminal only): 1 Critical, the
  PUT docstrings said omitted fields stay as stored. Fixed.
- Review round 2: 0 Critical, 0 Important, 3 Minor, all fixed, plus
  the `as_of` case it asked about.
- Review round 3 (terminal only, on `01c7117`, 2026-11-25):
  0 Critical, 0 Important, 2 Minor (the `as_of` sentence in
  `docs/api-demo.md` read as if a POST gives 400, but it gives 422;
  this file still listed the AUM question as open), plus "two" for
  four changed Python files in the journal. All fixed.
- Decided by Przemek on 2026-11-25: AUM is a money amount, so the
  `Decimal` rule applies. The `Float` column is pre-existing and is
  not changed here; issue #142 tracks it.
- Next: #142 (AUM as `Decimal`).

## Code Reviewer agent draft (#102): 2026-11-19, merged

- Pull request #138 (branch `feat/code-reviewer-agent-102`) was
  merged by Przemek on 2026-11-19 (`ac23710` on master). Refs #102.
  #102 stays open until Przemek accepts the draft.
- Completed: `.claude/agents/code-reviewer.md`, the `/review-pr`
  skill, `.agents/review/instructions.toml`,
  `scripts/review_instructions.py`, `scripts/pending_review.py`,
  their tests, and the AGENTS.md, REVIEW.md, and HANDOFF.md notes.
  Details are in the 2026-11-19 journal entry.
- Checks: the planted-defect acceptance run found all four defects.
  GitHub Actions passed both jobs on `735d04f` (run 44485683800) and
  on `696a83b` (run 44488391248). The CI command locally on the
  round-2 fixes: 2291 passed, coverage 97.20%; the 3 failures are
  local only (two 0006 SQLite 3.54.1 tests and the ignored `demo/`
  folder in this checkout). The two new test files: 62 passed.
- Round 1 on #138 by the code-reviewer agent: 0 Critical,
  4 Important, 3 Minor, all fixed on this branch:
  - the posted review now keeps `other_locations`, a suggestion
    outside the diff, and earlier-finding statuses;
  - the path rules and REVIEW.md come from a freshly fetched base
    branch;
  - the round rules follow `previous-review.md`, so a rebase keeps
    them;
  - this file and the journal;
  - the marker test uses a literal;
  - the drift test checks each filter against `git ls-files`;
  - `COVERAGE_FILE` keeps `.coverage` out of the worktree.
  Changed file names reach the path-rule script through a file,
  never a command line. A PENDING draft no longer blocks a
  terminal-only rerun. The three score filters are added by #135.
- Round 2 on #138 (`696a83b`): all seven round-1 findings fixed;
  2 Important and 3 Minor new ones, fixed on this branch: finding ids
  in every posted label, earlier rounds read from the review body
  too, thread state from GraphQL `reviewThreads`, the matcher copied
  from the base branch and run with `python -I`, multi-paragraph
  bodies kept inside their list item, these numbers, and Comment as
  the only choice on one's own PR. Only a posted review counts as a
  round.
- PR #135 review (instrument score): 3 Critical, 7 Important,
  3 Minor. Posted as PENDING review 5971406643 on head `d041b1c`,
  with 12 inline comments and the summary. This was the first real
  pending-review post. All findings were fixed on the branch, and
  Przemek had the draft deleted on 2026-11-20 without submitting it,
  because its comments were on the pre-fix head.
- Not done: the head marker after a real submit is still unchecked
  (the #135 draft was deleted, not submitted); no GitHub Actions
  trigger; no thread replies; no CODEOWNERS entry for
  `.agents/review/`.
- PR #131 (fund-attribute forms) was rebased on 2026-11-27 and had
  its review round 1 the same day; see its section.
- Active agents: none. Blockers: none. Account usage was not
  available in this session.
- Next action: run `/review-pr <N>` on the next pull request, and
  check once that the head marker survives a real submit. Agents do
  not merge.

## Backend instrument score (PR #135, Refs #35): merged 2026-11-20

- Pull request #135 (branch `cursor/instrument-score-s1-90ae`) was
  merged on 2026-11-20 with "Rebase and merge". The agent ran the
  merge on Przemek's explicit instruction (AGENTS.md allows that),
  pinned to the tested head `3f3a402`. The merge put master at
  `4ea0514`, the same tree. GitHub Actions passed both jobs on that
  head (run 44564202972). Refs #35, Refs #136: both stay open. No `/ui` change
  yet. Alembic head is `0011`.
- What the score does now (details in `docs/scoring.md`):
  - A stock has profitability (ROE, net margin), valuation (P/E,
    P/B), balance sheet (debt-to-equity, current ratio), and growth
    (revenue YoY). An ETF and an ETC share cost (TER), size (AUM),
    volatility, and max drawdown, with a weight row per type.
  - Ratios are fractions. Debt-to-equity is a percent, the Yahoo
    unit (`45` is 0.45 times equity; 0 scores 100, 200 scores 0).
    TER is a fraction. The legacy ROE `15.6` would clamp (Refs #136).
  - Freshness from UTC today: 548 days for a statement, 366 days for
    TER and AUM, 92 days for volatility and drawdown. The exact last
    day counts. AUM is dated by `aum_as_of` only.
  - AUM is scored only in EUR or USD (`unsupported_currency`
    otherwise). A price window longer than 458 days is
    `window_too_long`. `period_type` is case-insensitive.
  - A demo instrument keeps `is_synthetic` and the source `demo` on
    every figure, also after an edit. A synthetic fund row on a real
    company marks the score synthetic too.
  - Totals and contributions use exact fractions. The total rounds
    half up. The cents come from a largest-remainder split, never
    negative, tie to the earlier component.
  - Version 1 is the built-in equal set. The first PUT stores
    version 2, each later PUT adds 1, and the answer is the version
    and weights that request wrote.
- Round 1 (review 5971406643 by the code-reviewer agent on
  `d041b1c`, deleted unsubmitted on 2026-11-20): 3 Critical,
  7 Important, 3 Minor. All fixed on 2026-11-19, the Undo steps
  through the PR body edit, plus two of the three Minor findings
  dropped under the cap (`-0.00`, a Content-Length of thousands of
  digits). The third, `alembic upgrade 0010:0011 --sql`, is not
  fixed: `0010` and earlier revisions fail offline the same way.
- Round 2 (a workflow on `20a55ae`: code-reviewer, 34 mutants, five
  adversarial verifiers): round 1 confirmed fixed. New: 1 Critical
  (a re-sent weight set was not written, so a concurrent PUT's
  weights stayed under the new version), 2 Important, and Minor
  findings. All fixed with tests that fail without them.
- Open questions for Przemek: an FX source or a stated conversion
  for other currencies (size is EUR and USD only for now, an
  agent's call); a formula version and a computed time on the
  response (US6.1); keeping old weight versions so a score can be
  recomputed.
- Follow-up: issue #139. A partial fund-attribute update
  `{"aum_as_of": null}` or `{"aum_currency": null}` keeps the AUM
  amount (`FundAttributesRepository._check_aum`, pre-existing). The
  fix is pull request #141.
- Databases: this machine has no `.env` and no PostgreSQL on
  `localhost:5432`, so only the demo file exists. The old
  `demo/investment_demo.db` (built by `create_all` on 2026-10-28,
  without `fund_attributes` or `score_weights`) was rebuilt with the
  `run_demo` reset and the demo-v2 seed; its one watchlist row
  (`DEMO_PL_TECH`) was put back. A copy of the old file is
  `demo/investment_demo.db.bak-2026-11-20`. Revision `0011` was
  checked on a database built by `ac23710` and stamped `0010`:
  upgrade, downgrade one step, and upgrade again. Any other
  Alembic-managed database needs `alembic upgrade head`.
- Tests: the CI command on SQLite 3.54.1 passes except the known
  local-only failures (two 0006 float tests, the ignored `demo/`
  folder). Counts are in the 2026-11-19 journal entry.
- Account usage: this session cannot read the meter.
- Active agents: none. Blockers: none. This is not approval.
- Next action: Przemek decides the open questions above. The score
  page in `/ui` is the next piece of work (#139 is in pull request
  #141).

## Test debt from the cleanup pull request (#133): 2026-11-18

- Branch `cursor/test-debt-133-8a99`, from `origin/master`
  `1db5931`. One pull request to master. Refs #133. The agent
  does not merge. No Alembic revision. No live market data.
  Production code was not edited.
- Completed: the fund-attribute DELETE `OperationalError`
  response is the plain text `Internal Server Error`. The
  driver text `database is locked` is not in the body. The
  repository test checks that `OperationalError` propagates,
  that it is not `FundAttributesDeleteError`, and that a
  fresh session still has the row. It does not count
  `session.rollback()` calls. The unhandled panel error is
  checked with `HX-Request` and without it, for note add and
  for a thesis status change. Both are the plain 500 and
  have no `HX-Research-Panel` marker.
- Decision: CR: no rollback in delete; get_db close handles
  it. `FundAttributesRepository.delete` still catches only
  `IntegrityError`. Production code was not edited.
- Already on master, checked again, no new test:
  `test_delete_result_ignores_the_demo_seed_header` fails
  when DELETE reads `request.scope["headers"]` and raises
  (`8d0636d`, master `35338dd`, same tree).
  `test_unhandled_research_error_has_no_panel_marker` with
  `thesis-status` fails when `_set_thesis_status` catches
  `Exception` (`d8c3d3e`, master `1db5931`, same tree).
  `_set_thesis_status` still catches only
  `ResearchStorageError`.
- Tests: no `.env`. `DATABASE_URL` was not set. SQLite
  3.45.1, CI command: 2232 passed, 256 deselected, coverage
  97.19%. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2232 deselected. black, isort, and flake8
  passed on the Python files this change touches. No live
  market-data calls. Each new assertion was failed by its
  mutant, then the mutant was reverted. The CR follow-up
  drops the rollback-call assert and re-ran the same
  commands with the same counts.
- Account usage: this session cannot read the meter. No
  percentage is recorded. No reset was redeemed.
- Active agents: none. Blockers: none. This note is not
  approval and not a merge.
- Next action: GitHub Actions on this head, both jobs. Then
  Code Reviewer review, QA check, and CR merges under
  Przemek's standing merge rule (non-critical change). The
  run id is not written here, because this file is part of
  the commit the run tests.

## QA follow-up on the cleanup pull request: 2026-11-18

- Branch `cursor/cleanup-104-130-nits-f107`. Pull request #132.
  New commits on top of `cd513ec`. No rebase, no force-push,
  no pull-request edit. Refs #104. Refs #28. The agent does
  not merge. No live market data.
- QA of `cd513ec` did not approve. Completed: tests pin
  `OperationalError` on fund-attribute delete (repository and
  HTTP 500, row kept). The demo-seed header does not change
  the delete result. The unhandled panel error is parametrized
  over note add and thesis status. `_set_thesis_status`
  already catches only `ResearchStorageError`, so
  `research_forms.py` was not edited. Delete production code
  was not edited.
- Tests: no `.env`. `DATABASE_URL` was not set. SQLite
  3.45.1, CI command: 2230 passed, 256 deselected, coverage
  97.19%. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2230 deselected. black, isort, and flake8
  passed on the Python files this change touches. No live
  market-data calls.
- Account usage: this session cannot read the meter. No
  percentage is recorded. No reset was redeemed.
- Active agents: none. Blockers: none. This note is not
  approval and not a merge.
- Next action: GitHub Actions on this head, both jobs. Then
  Code Reviewer review, QA check, and CR merges under
  Przemek's standing merge rule (non-critical change). The
  run id is not written here, because this file is part of
  the commit the run tests.

## Review nits from #104 and the attribute delete (#28): 2026-11-12

- Branch `cursor/cleanup-104-130-nits-f107`, from `origin/master`
  `883718e` (pull request #130, merged). One pull request to
  master. Refs #104. Refs #28. Does not finish either issue.
  The agent does not merge. No Alembic revision. No live market
  data. The detail template and `app/ui/templating.py` were not
  edited.
- Completed: a failed thesis status change carries
  `HX-Research-Panel: 1`. An unhandled note-add error is the
  plain 500 and has no marker. The helpers in `tests/ui_html.py`
  are public. `docs/api-demo.md` and `README.md` record DELETE
  400 `{"detail": "Delete failed due to constraint violation"}`.
  The HTTP 400 test flushes, raises `IntegrityError`, and checks
  that the same id and issuer remain. The happy path reads
  `ThesisDB`. DELETE does not read `X-IAC-Demo-Seed`.
- `FundAttributesRepository.delete` rolls back `IntegrityError`
  and raises `FundAttributesDeleteError` (`RuntimeError`) after
  the handler. The route returns the fixed sentence and does not
  copy `str(error)`. A different `ValueError` is a plain 500.
  `OperationalError` is not caught, the same as create and
  update. `get_db` closes the session.
- Tests: no `.env`. `DATABASE_URL` was not set. SQLite 3.45.1,
  CI command: 2226 passed, 256 deselected, coverage 97.19%.
  PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2226 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls. Each new guard was failed by its mutant, then the
  mutant was reverted. The journal lists those failures.
- Account usage: this session cannot read the meter. No
  percentage is recorded. No reset was redeemed.
- Active agents: none. Blockers: none. This note is not
  approval and not a merge.
- Next action: GitHub Actions on this head, both jobs. Then
  Przemek reviews. Do not merge. The run id is not written
  here, because this file is part of the commit the run tests.

## Delete fund attributes, QA gaps (#28): 2026-11-12

- Branch `cursor/delete-fund-attributes-ddd6`. Pull request
  #130. Refs #28. Does not close #28. The agent does not
  merge. No amend, no force-push, no rebase. No Alembic
  revision. No live market data.
- `7bf3e3f` had green GitHub Actions run 43249146900 (SQLite
  and PostgreSQL both success). QA did not approve: 4 of 16
  mutants survived. Those four are now killed by tests, and
  each was re-applied and reverted after the matching test
  failed.
- Completed: a keeper and a victim. Delete removes only the
  victim. An ETC happy path is 204, and an ETC with no row
  is 404 `Fund attributes not found`. DELETE does not call
  `request_is_demo_seed`. A failed commit rolls back and
  raises `ValueError`; the route returns 400
  `Delete failed due to constraint violation`. The stock PUT
  detail is the exact ETF/ETC sentence. The HTTP happy path
  keeps the thesis as well as the note and the prices.
- Tests: no `.env`. `DATABASE_URL` was not set. SQLite
  3.45.1, CI command: 2222 passed, 256 deselected, coverage
  97.19%. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2222 deselected. black, isort, and flake8
  passed on the Python files this change touches. No live
  market-data calls.
- Account usage: this session cannot read the meter. No
  percentage is recorded. No reset was redeemed.
- Active agents: none. Blockers: none. This note is not
  approval and not a merge.
- Next action: GitHub Actions on this head, both jobs. Then
  Przemek reviews. Do not merge. The run id is not written
  here, because this file is part of the commit the run tests.

## Delete fund attributes (#28): 2026-11-12

- Branch `cursor/delete-fund-attributes-ddd6`, from `origin/master`
  `1dab8fc` (pull request #128, merged 2026-11-12T15:20:38Z).
  One pull request to master. Refs #28. Does not close #28.
  The agent does not merge. No Alembic revision. Head stays
  `0010`. No live market data. No UI change.
- Completed: `FundAttributesRepository.delete` removes the one
  attribute row. The company, its prices, and its notes stay.
  A missing company raises `CompanyNotFoundError`. No row,
  including a stock, returns False and deletes nothing.
  `DELETE /api/v1/instruments/{instrument_id}/fund-attributes`
  is 204 with an empty body. A missing instrument is 404
  `{"detail": "Instrument not found"}`. No attribute row is
  404 `{"detail": "Fund attributes not found"}`. An id of 0,
  a negative id, or `2**63` is 422, the same body as GET on
  that id. The demo-seed header is not read. A valid token
  still deletes. A 64-character Latin-1 header is 204, not
  500. The header stays honored on creates only.
- Decision: a stock is 404, not 400. POST and PUT reject a
  stock because a stock must not gain a row. DELETE of a
  missing row is the same 404 an ETF with no row already
  gets. The table does not need a new revision: the row is
  removed with the existing foreign key, and that key
  cascades from the company to the attributes, not the
  reverse.
- Tests: no `.env`. `DATABASE_URL` was not set. SQLite 3.45.1,
  CI command: 2216 passed, 256 deselected, coverage 97.19%.
  PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2216 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls.
- Account usage: this session cannot read the meter. No
  percentage is recorded. No reset was redeemed.
- Active agents: none. Blockers: none. This note is not
  approval and not a merge.
- Next action at `7bf3e3f`: GitHub Actions run 43249146900
  succeeded for both jobs. QA then found four surviving
  mutants. That follow-up is the section above. This
  section is the record of the first delete commit.

## ETF and ETC attributes and price metrics (#28): 2026-11-10

- Branch `cursor/etf-etc-attributes-28-0a55`, from `origin/master`
  `b4873c6`. One pull request to master. Refs #28. The agent
  does not merge. `0009` was not edited. No live market data.
- Completed: Alembic `0010` revises `0009` and is the only head.
  `fund_attributes` is one row per company. Fact columns are
  nullable. TER and AUM have no server default and a CHECK that
  rejects a negative number. `is_synthetic` defaults to false.
  `source` defaults to `manual` and has no CHECK. Upgrade does
  not invent values. Downgrade drops the table and keeps
  companies, metrics, and price bars. A second upgrade starts
  empty. A `create_all` database can upgrade without creating
  the table twice.
- Price metrics are computed from the default stored series:
  1-year and 3-year total price return, annualized volatility,
  and maximum drawdown. The formulas are in `app/price_metrics.py`.
  A short series is null with `insufficient_history`. No usable
  close is `no_prices`. Each value carries the series source
  and the as-of date.
- Public JSON cannot set `source` or `is_synthetic`. Creates
  and updates are `manual`. The demo-seed header is the only
  HTTP way to store `demo`, and only on create. An update
  records `manual` and leaves the flag. A stock is rejected.
- The fixture label is `demo`. `DEMO_ETF_GPW` has a null TER.
  Price bars in the fixture still use source `[IAC-DEMO-V2]`.
  The fake collector's provenance source stays `fake`.
- The `/ui` detail page shows the attributes and the four
  metrics. Edit forms are not in this slice. Yahoo still does
  not implement `FundAttributes`.
- GET `/api/v1/instruments/{id}` for a stock is 200.
  `fund_attributes` is null and every price metric is
  `no_prices`. Only POST and PUT of attributes on a stock
  are 400.
- A public update of a demo attribute row records
  `source=manual` and leaves `is_synthetic` true. The
  demo-seed header on that update does the same. The flag
  stays because the row was created as demo data. The header
  is not applied to updates.
- Tests: no `.env`. `DATABASE_URL` was not the personal
  database. SQLite 3.45.1, CI command: 2181 passed, 254
  deselected, coverage 97.16%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  254 passed, 2181 deselected. black, isort, and flake8 passed
  on the Python files this change touches. The detail HTML was
  checked through the test client. A desktop browser was not
  driven.
- Account usage: this session cannot read the meter. No
  percentage is recorded. No reset was redeemed.
- Active agents: none. Blockers: none for the slice. This note
  is not approval and not a merge.
- Security review of `31a7ce5` was approve with nits. The
  fixes are on this branch, each behind a failing test:
  instrument ids use `ItemId` so `2**63` is 422; TER is a
  fraction capped at 1 (the page shows percent) and AUM is
  capped at `1e15`; the five text fields use `clean_text`; a
  blank price source is `no_prices` instead of 500; the seeder
  comment names fund-attribute creates.
- Tests after those fixes: no `.env`. SQLite 3.45.1, CI
  command: 2194 passed, 254 deselected, coverage 97.07%.
  PostgreSQL 16.15, `REQUIRE_POSTGRES=1`: 254 passed, 2194
  deselected. black, isort, and flake8 passed on the Python
  files this change touches. No live market-data calls.
- Tests for the QA gaps: SQLite 3.45.1, CI command: 2206
  passed, 254 deselected, coverage 97.18%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`: 254 passed, 2206 deselected. black,
  isort, and flake8 passed on the Python files this change
  touches. No live market-data calls.
- QA test-gap round: the surviving mutants are locked by
  tests (three-close volatility, TER and AUM caps including
  the repository guard, text `max_length`, and `ter=0` /
  `aum=0` on both databases). The anchor has no maximum gap;
  that behavior is tested and described, not changed.
- Next action at the time of that pin: GitHub Actions, then
  QA, code review, and the security check. Pull request #128
  merged at `1dab8fc`. This section is the record of that
  slice, not the current task. The current task is the fund
  attribute forms section above.

## Provenance slice A (#105): 2026-11-08

- Branch `cursor/provenance-slice-a-105-e700`, from `origin/master`
  `e71c098`. Pull request #127. Refs #105. Does not close #105
  until Przemek says the slice is accepted, and does not close #34.
  #28 and revision `0010` are not in this branch. Price bars were
  not edited. Pull request #126 is merged on master at `ce77aa2`.
  This branch did not edit that pull request. No other #105 branch,
  pull request, or cloud run was open when this work started.
- Completed: Alembic `0009` revises `0008` and is the only head.
  `companies.is_synthetic` is boolean, NOT NULL, server default
  false. `companies.source` and `financial_metrics.source` are
  `String(64)`, NOT NULL, server default `manual`. No CHECK.
  Allowed values `manual`, `demo`, and `fixture` are checked by
  `require_record_source` next to the models (the TTM metrics branch
  added `yahoo_finance` and `fake` on 2026-11-27). Backfill marks a
  description that starts with `[IAC-DEMO-` as synthetic `demo`.
  Other companies stay false and `manual`. A metric is `demo`
  only when its company is synthetic. Upgrade and downgrade were
  run on SQLite 3.45.1 and PostgreSQL 16.15. Downgrade drops the
  columns in place. A batch copy of `companies` was not used,
  because that copy drops the table while other tables point at
  it. Child metric rows stayed.
- Owner decision, 2026-11-08 17:56, not in the GitHub issue body:
  one label `demo` replaces `demo-v1` and `demo-v2`. The runtime
  badge reads `is_synthetic`. It does not parse the description.
  Templates were not edited. A manual company does not show the
  word `manual`.
- UI and API creates store `manual` and `is_synthetic` false,
  even when the description starts with the old prefix or the
  JSON body names `source` or `is_synthetic`. An update stores
  `manual` and does not change the flag. The header is ignored
  on update. Both `seed_demo` modes set true and `demo`.
  `--database-url` passes the repository arguments.
  `--base-url` sends `X-IAC-Demo-Seed`, the HMAC of the shared
  `SECRET_KEY`. The server honors it only when
  `DEMO_SEED_ENABLED` is true and the peer is `127.0.0.1` or
  `::1`. The flag defaults to false. A value that is not 64
  lowercase hex characters stays manual and does not return 500.
  Uvicorn's default proxy headers rewrite `request.client` from
  `X-Forwarded-For` when the TCP peer is `127.0.0.1`. `::1` is
  not in that default allow list. A remote forwarded address
  stays manual. The migration file was not changed for this.
- A `fetch-company` update uses the same repository update, so it
  records `manual` and leaves `is_synthetic` as stored.
- Plan: `docs/superpowers/plans/2026-11-08-provenance-slice-a.md`.
- Tests: no `.env`. `DATABASE_URL` was not the personal
  database. SQLite CI command on 3.45.1 after the QA gaps:
  2141 passed, 253 deselected, coverage 97.00%. PostgreSQL
  16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  253 passed, 2141 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls. The `/ui` pages were not driven in a browser.
  QA of `6052f4c` was not an approval. The added tests kill
  an update that keeps `source=demo`, a fetch-company update
  that clears `is_synthetic`, trust of `X-Forwarded-For` or
  `X-Real-IP` from a remote peer, and dropping `::1`. Each
  mutant was reverted after the matching test failed.
- Account usage: this session cannot read the meter. The
  coordinator reported 68.4% at dispatch, under the 80% stop.
  No reset was redeemed. No full security audit was started.
- Active agents: none on this branch. Blockers: none for the
  slice. Normal QA, security review, and code review are still
  required. This note is not approval and not a merge.
- Rebase: Przemek approved, on 2026-11-09 at 21:02
  Europe/Warsaw, rebasing this branch onto `ce77aa2` and
  `git push --force-with-lease`. No merge. The conflicts were
  `docs/development-journal.md` and `docs/work-state.md`. Both
  top sections stayed. No application, test, or migration file
  conflicted. Revision `0009` was not edited.
- Security review of `0a76960` was approve with nits. Those
  nits are committed. QA of `6052f4c` was not an approval.
  The gap tests are the following commit. The agent does not
  merge.
- Next action: none on this slice. Pull request #127 is merged
  on master at `b4873c6`. GitHub Actions run 42793437467 succeeded
  on that commit (SQLite and PostgreSQL). This section is the
  record. The next implementation is issue #28.

## Current owner name (Przemek): 2026-11-08

- Branch `cursor/current-owner-przemek-a83c`, from `origin/master`
  `e71c098cbc965822db23b50aa565ee095b0bf671`. Documentation only.
  No merge. No open pull request for this rename existed before
  this branch.
- The current owner is Przemek (also called Przemo). Living owner
  lines now say Przemek. Dated journal entries, the 2026-10-08
  requirements quote, and the dated "Raul decided" lines stay as
  written. The journal entry for this date lists them.
- Live GitHub, checked before the edit, after `git fetch origin
  master`. `origin/master` is `e71c098`. Merged pull requests:
  #124 at that SHA (2026-11-08T13:05:32Z; both Actions jobs
  succeeded), #125 at `0ce9703` (2026-11-07T21:02:44Z), #104 at
  `c051ced` (2026-11-07T07:30:50Z), #107 at `25af8c2`
  (2026-11-07T07:16:56Z), #106 at `da6579d` (2026-10-30T14:17:21Z),
  and #108 at `67974c5` (2026-10-30T10:19:46Z). Issue #86 is
  closed since 2026-10-30T14:17:23Z. GitHub's closing reference
  is pull request #106. Issues #33, #95, #102, #28, #34, and
  #105 are open. No open pull requests. The Snyk draft was not
  posted.
- Issue #105 was read. It is not implemented, and this branch
  does not add requirements to it. Accepted scope is the issue
  body: `companies.is_synthetic`, `companies.source`, and
  `financial_metrics.source`; Alembic `0009` revising `0008`;
  the backfill from the `[IAC-DEMO-` description prefix; UI and
  API writes set `source` to `manual` and do not change
  `is_synthetic`; seeders and demo fixtures set the synthetic
  flag and `source` to `demo`. Templates stay unchanged. It does
  not close #34. #28 is not a blocker. The tree has no revision
  `0009` or `0010`. The Alembic head is `0008`.
- Not started: that migration and the repository changes the
  issue describes. The issue says the badge helper stops reading
  the description prefix, and it also says the current badges
  still render the same. It does not say how the `demo-v1` /
  `demo-v2` label is kept. Allowed `source` values in the issue
  are `manual`, `demo`, and `fixture`.
- Tests: documentation only against `e71c098`. Pytest was not
  run. No live market-data calls. The only workflow is pytest on
  SQLite and PostgreSQL. It does not lint docs. QA, code review,
  and the security check of this branch are not done. The agent
  does not merge.
- Active agents: none besides this session. Blockers: none. The
  owner reported account usage at 61.8% before this change. Stop
  threshold 80%. This session did not read the meter.
- Next action: the owner reviews this branch. Do not merge. After
  it is on master, the next implementation step is Alembic `0009`
  with `down_revision = "0008"`, as issue #105 states. Do not
  start that in this branch. This section is the record of the
  rename. The current task is the #105 section above.


## REVIEW.md for pull request reviews (#124): 2026-11-08

- Branch `docs/review-md`, rebased onto `origin/master`
  `0ce9703`. The tip before this rebase was `f010cfb`. Refs #102.
  #102 stays open. No second pull request was opened for that
  rebase. The agent does not merge. Pull request #125 is merged
  at `0ce9703`. Pull request #124 later merged at `e71c098`
  (2026-11-08T13:05:32Z). Both Actions jobs on that commit
  succeeded. This section is the record, not the current task.
- Completed: `REVIEW.md` at the repository root, and one line in
  `AGENTS.md` Quality Gates. The security-audit section from
  #125 stays in `AGENTS.md`. The review fixes stayed. An action
  needs a path that works without JavaScript. A create POST must
  not repeat itself. `data-plain-fallback` posts the form again
  after an HTMX error, so a create must not carry it, and a
  missing one is not this failure. Severity is Critical,
  Important, and Minor. A minor never blocks. Pre-existing is a
  mark, not a fourth label.
- Rebase conflicts were the journal and work-state. Both sides
  stayed. Skill files, `skills-lock.json`, and the symlink were
  not changed. `computedHash` was not recomputed.
- Not in this pull request: the Code Reviewer agent file that
  #102 asks for (`.claude/agents/code-reviewer.md`), and the
  HANDOFF note for when to run it. #102 stays open.
- Tests: docs only against `0ce9703`. Pytest was not run
  locally. No live market-data calls. GitHub Actions runs both
  jobs on this head.
- Active agents: none. Blockers: none. The owner reported
  account usage at 55.1% before this rebase. Stop threshold 80%.
- Next action at the time of that rebase: GitHub Actions on
  that head, then the owner's review. The agent does not merge.
  GitHub now records #124 as merged at `e71c098`. This section
  is the record, not the current task. The current task is the
  #105 section above.

## Security-audit skill (#125): 2026-11-07, rebased

- Branch `chore/security-audit-skill`, rebased onto
  `origin/master` `c051ced1d909278cb2c0aee897e9c72e1e909ef1`.
  The owner approved this history rewrite on 2026-11-07 at
  21:40 Europe/Warsaw, including `git push --force-with-lease`.
  No merge. The published tip before the rebase was
  `46ca45e5e62fbe0027ea12082b42804bbc27a8c8`.
- Conflicts were the journal on the skill commit and the
  work-state on the Snyk-note commit. Both sides stayed. This
  section is the #125 note. The sections below started as the
  `c051ced` text. This branch already recorded #104 and #107 as
  merged, and that record stayed. The branch's older
  `da6579d` snapshot was not copied over them. Skill files,
  `skills-lock.json`, and the symlink were not changed.
  `computedHash` was not recomputed and is not claimed to match
  the tree.
- Code review of `46ca45e` approved that docs delta only. That
  is not integration approval and not merge approval. The Snyk
  draft stays outside the repository, pending the owner's
  decision. It was not posted. #124 was not edited.
- Tests: no `.env`. `DATABASE_URL` and `SECRET_KEY` unset. CI
  pytest command on local SQLite 3.45.1: 2060 passed, 252
  deselected, coverage 97.00%. Personal-path `git grep` exited
  1 with no matches. Validator self-tests: 65 pass, 0 fail.
  No local PostgreSQL, so integration tests were not run here.
  No live market-data calls. Fresh GitHub Actions on the pushed
  head are still the SQLite and PostgreSQL CI record.
- Account usage: the owner reported 45.5% at the start of this
  rebase, gate 80%. This session did not read the meter.
- Active agents: none on #124 in this session. Blocker for the
  rebase: none. Merge is not approved.
- #125 is merged at `0ce9703`. Do not post the Snyk draft.
  #104 and #107 are merged. They are not the next action.
  #124 later merged at `e71c098`. The current task is the #105
  section at the top.

## Notes and theses (#33): 2026-10-30, PR #104 merged

- Branch was `feat/notes-theses-33`, rebased onto `origin/master`
  `25af8c2` (#107 is on master). Pull request #104 merged on
  2026-11-07 at `c051ced`. The rebase conflicts were only in
  `docs/work-state.md` and `docs/development-journal.md`. Both
  sides stayed. Thesis labels and the N1/N2 panel fixes stayed.
  The head before the review fixes below was `43fb9c8`; both
  GitHub Actions jobs (SQLite and PostgreSQL) succeeded on it.
- Design: `docs/superpowers/specs/2026-10-28-notes-theses-design.md`.
  Plan: `docs/superpowers/plans/2026-10-28-notes-theses.md`, 10 tasks,
  run with subagent-driven development. The per-task ledger (rulings,
  deferred review findings, status) is the git-ignored
  `.superpowers/sdd/2026-10-28-notes-theses/progress.md`.
- Completed, each task reviewed: Tasks 1 to 9, and Task 10 in
  `d74ba7f` and `7c5f99b` (the rebase onto `da6579d` rewrote the
  earlier SHAs; `git log` has the current ones):
  - Task 1: `theses.closed_at` (revision `0008`);
  - Task 2: startup refuses a `theses` table without `closed_at` and
    names the Alembic commands;
  - Task 3: a failed note or thesis insert is `ResearchStorageError`;
  - Task 4: the JSON API under `/api/v1/instruments/{id}/notes` and
    `/theses`;
  - Task 5: note and thesis times in Polish time (`Europe/Warsaw`);
  - Task 6: HTMX swaps a 422, marked links fall back to a plain
    request, and a stale `autofocus` is cleared;
  - Task 7: the sticky-note button and the read-only panel on
    `/ui/instruments/{id}`;
  - Task 8: add, edit, and delete notes in the panel;
  - Task 9: add, edit, close, reopen, and delete theses in the panel;
  - Task 10: the company delete warning names notes and theses, two
    persistence tests, the EN "Close thesis" label, the new-thesis
    "Anuluj" link lands on the panel without JavaScript, the docs, and
    the Chrome check on the demo.
- The final whole-branch review (four lenses, 2026-10-30) said "With
  fixes": no Critical or Important finding, and five Minor fixes
  before the pull request. The fix wave made them in five commits
  (SHAs after the rebase onto `da6579d`):
  - F1 `0f332fc`: "Anuluj" for a note or thesis deleted in another
    tab now puts the focus on the panel heading, not on the page;
  - F5 `fb14390`: "Najwyżej 10 000 znaków." keeps a no-break space
    between 10 and 000;
  - F2 `ea850a8`: a test pins that a thesis update with the stored
    texts still moves `updated_at`;
  - F3 `7cf0f4e`: docstrings and `docs/api-demo.md` that contradicted
    the code;
  - F4 `f17bb4b`: this file and the journal.
- Code review on #104, fixed on this branch (frontend only):
  - M1 `0dc4bff`: the note add and the new-thesis post are not
    repeated after a failed HTMX request. A storage 500 swaps into
    `#research` only when it carries `HX-Research-Panel: 1`;
  - L4 `94e6c33`: each text-validation code has its own panel
    message;
  - nits `3e1976a`: `dir="auto"` on user text, the shared UI
    helpers are public, and the HTMX list keeps its catch-all.
- Incomplete: filing FU1 to FU7 (FU5 is done for the panel; the
  company name still uses `error.invalid`). GitHub Actions on
  this review-fix head follows the push.
- Tests: CI command on local SQLite 3.45.1 after the rebase onto
  `25af8c2`: 2060 passed, 252 deselected, coverage 97.00%. This
  SQLite is 3.45.1, so the two `0006` float boundary tests passed
  (they fail on SQLite 3.54). No local `demo/` directory, so the
  `run_demo` dotenv test passed. No local PostgreSQL. No live
  market-data calls. black, isort, and flake8 passed on the Python
  files this branch changes. Master's older API files still fail
  isort and flake8; they were not edited.
- Proposed follow-up issues, not filed yet. Filing publishes outside
  this repository, so it waits for the owner's approval:
  - FU1, required by the Task 8 ruling: stop SQLite from reusing
    deleted row ids, so a stale form cannot edit or delete a newer
    note, thesis or company (`AUTOINCREMENT` plus one migration, or a
    row token on forms that can go stale).
  - FU2, required by the Task 9 ruling: in `ui.js`, focus the clicked
    control before an HTMX request, so the id restore works after a
    mouse click in Safari and Firefox. Until then, after a mouse close
    or reopen in those browsers on macOS, the focus is expected to
    fall to the page (expected from those browsers' click-focus
    behaviour; not driven, only Chrome was).
  - FU3: serve `ui.css` and `ui.js` with `Cache-Control` or versioned
    file names, so a cached copy does not hide an update.
  - FU4: tighten the `alembic stamp` advice for old `create_all`
    databases: the `0002` and `0004` docstrings, the "before
    2026-10-21 19:35" sentence, and a database stamped `0008` without
    `closed_at`.
  - FU5: done for notes and theses (L4 above). The company name
    form still says "Ta wartość jest nieprawidłowa." for a control
    character, a bidi character, or a surrogate.
  - FU6: let Cmd, Ctrl or Shift-click on panel links open a new tab
    instead of swapping in place.
  - FU7: fail the SQLite CI job when node is missing
    (`REQUIRE_NODE=1`), instead of skipping `tests/test_ui_js.py`, and
    say so in the README.
- Stop reason at merge: the #104 review fixes landed with that
  pull request. Filing the follow-ups still waits for the owner.
- Active agents: none. The Developer who was going to update the
  stale docs is paused; those doc fixes are in this section.
  Blockers: none. Account usage was not available in this session.
- Done on master at `c051ced`. This section is the record of that
  work, not the current task. Do not file FU1 to FU7 until the
  owner asks.

## Price-bar repository follow-ups (#95): 2026-10-30

- Branch was `cursor/price-bar-followups-95-ce0a`. Pull request
  #107 merged on 2026-11-07 at `25af8c2`. **Refs #95**. Item 1
  is deferred, so #95 stays open. No Alembic revision; head stays
  `0007`. `app/ui`,
  `templates/`, and `static/` were not edited. PR #104 was not
  touched. #106 and #108 are merged.
- PR #108 is merged on that master. It added
  `PriceBarRepository.recent_closes_for`,
  `WatchlistRepository.list_items(with_company=True)`, and a
  scoped ignore of the `uq_companies_ticker` reflection
  SAWarning (`upgrade_head_over_create_all`). This branch keeps
  those and the price-bar follow-ups. `_pick_default` is the one
  tie rule for `_default_source` and `_default_sources_for`.
  The batch path is locked with a stand-in whose SQL order
  would pick `[IAC-DEMO-V2]`; `recent_closes_for` still
  returns `fake`. Rendered HTML is unchanged.
- Fixed:
  - Item 2. `upsert_many` keeps the last bar when one batch
    repeats `(date, source)`. Equal prices leave one row. Unequal
    prices leave the last bar. The returned list has one row per
    key (refresh `bar_count` counts keys). A later failure rolls
    the whole batch back, so a row that was already stored keeps
    its previous values.
  - Item 3. `_default_source` is one `GROUP BY source` plus
    Python `max` of the names at the newest `retrieved_at`. The
    second query that read every bar at that instant is gone.
    `fake` still beats `[IAC-DEMO-V2]`.
  - Item 4. The per-process skip logs are insertion-ordered dicts
    capped at 1024. The oldest id is dropped and may log once
    more. The repository and `app/api/prices.py` share
    `remember_skip`. The update is under one `threading.Lock`,
    so a full dict cannot make two threads pop the same oldest id.
  - Item 5. The repository rejects a currency that is not exactly
    three letters before flush, on SQLite and PostgreSQL.
    `ValueError`: `currency must be exactly three letters`. No new
    row. `usd` is stored as `USD`. `GBp` stays `GBp`.
- Deferred:
  - Item 1, skipped-bar visibility. GET still returns 200 and the
    shorter list. No count, no header, no response-shape change.
    Server phase #93.
  - #98 review nits, still open. They do not live in
    `app/validation/text.py`, so they stayed out of this pull
    request: (a) `app/core/validation.py` `_truncate_error_input`
    slices dict keys to 100 characters, and two keys that share
    that prefix collapse to one key in the 422 body; (b)
    `_limit_error_context` edits the dicts from `exc.errors()`
    in place instead of copying them; (c) `docs/api-demo.md`
    does not yet say that surrogate characters in dict keys are
    escaped, or that `WatchlistRepository.add` rejects a label
    longer than 80 with `too_long` when the HTTP model is
    bypassed; (d) no test that a valid body plus an extra
    surrogate key returns 201.
- Decisions are in the journal entry for this date. Last-wins is
  checked only on the winning bar: a discarded earlier copy with
  a bad currency is not an error when the last copy is valid.
  QA on `f4bf55b` did not approve the test locks. The behaviour
  stayed. The follow-up commit pins the literal cap 1024, refresh
  `bar_count` against a collector that repeats a day, and a
  Python-max tie that SQL would order the other way. `ZAc` is
  kept next to `GBp`. Currency samples are one pytest case each.
- Tests: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset. This
  machine's SQLite is 3.45.1, not 3.54, so the two known `0006`
  float-boundary failures did not appear. CI command after the
  QA fixes: 1893 passed, 232 deselected, coverage 96.42%. Two
  pre-existing SAWarnings on the autogenerate tests (expression
  index `uq_companies_ticker`). Local PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  integration suite after the rebase and `_pick_default`:
  233 passed, 1899 deselected. SQLite CI command on this head:
  1899 passed, 233 deselected, coverage 96.46%. No live
  market-data calls. black, isort, and flake8 passed on
  the changed Python files. Mutation checks, each reverted:
  cap 1025 fails `assert 1025 == 1024`; cap 1023 fails
  `assert 1023 == 1024`; `bar_count=len(payload)` fails
  `assert 2 == 1`; `_default_source` without Python `max`
  returns `[IAC-DEMO-V2]` instead of `fake`.
- Active agents: none. Blockers: none. Account usage was not
  available in this session.
- Done on master at `25af8c2`. #95 stays open until skipped-bar
  visibility (#93) is done. This section is the record, not the
  current task.

## Company name on `clean_text` (#86 remainder, #106 merged)

- Merged in #106 at `da6579d`. Branch was
  `cursor/ui-company-name-clean-text-86`, rebased onto
  `67974c5`. Refs #86. #86 is closed (completed) since
  2026-10-30. GitHub records #106 as the closing reference.
  The remainder under Open work elsewhere was written while
  the issue was still treated as open.
- Completed: `normalized_company_name` in `app/ui/form_fields.py`
  calls `app.validation.text.clean_text` with `COMPANY_NAME_MAX`
  (255). The form maps `exc.code` to catalog keys that already
  exist in Polish and English: `blank` is `error.required`,
  `too_long` is `error.too_long`, and `control_char`, `bidi`, and
  `surrogate` are `error.invalid`. No template or CSS changes. No
  new catalog key. The HTTP API still reports a too-long company
  name as Pydantic `string_too_long`.
- Decision: a name made only of combining marks (Mn U+0301, Mc
  U+093E, Me U+20DD) is blank. That check is step 3 of `clean_text`,
  after surrogate, bidi, and control, and before the length check.
  The form and the API both reject it. A letter keeps its mark.
  Watchlist labels and note or thesis text share the checker, so a
  marks-only label is stored as null and a marks-only note is blank.
- Not in that slice: `instrument_type_for_payload` still rejects
  ASCII controls (code points below 32, and DEL) on its own.
  Exchange, country, sector, industry, website, and description are
  not on `clean_text`.
- QA on `33a70a5`: behaviour items 1-5 passed. One Medium: the
  length tests multiplied `COMPANY_NAME_MAX`, so a wrong constant
  still passed. Fixed with literal tests: `'a' * 255` is stored
  (form 303, API 201) and `'a' * 256` is form `error.too_long` in
  Polish and English and API 422 `string_too_long` with
  `ctx.max_length == 255`. Review lows, tests only: a stored name
  with U+200F still renders on the detail page and the edit form,
  and the edit POST is 422 `error.invalid`. A 422 whose name is
  `<script>x</script>` plus U+202E escapes the tag.

## Watchlist N+1 and ticker-index SAWarning (#108, merged)

- Merged in #108 at `67974c5`. Branch was
  `cursor/watchlist-nplus1-sawarnings`, from `3c40413`. Refs, no
  closing keyword (there is no issue).
- Completed: `GET /ui/watchlist` no longer runs one price query and
  one company query per row. `list_items(with_company=True)` uses
  `joinedload`. New `PriceBarRepository.recent_closes_for` loads
  default sources, the two newest closes, and the sparkline window
  in at most three queries for the whole list. Rendered HTML is
  unchanged. Templates and static files were not edited.
- Query counts on SQLite, every row with two closes: 1 row was 6
  statements and 10 rows were 51 (`5N+1`). Both are now 4 statements.
- SAWarning: CI on `3c40413` printed
  `Skipped unsupported reflection of expression-based index
  uq_companies_ticker` from
  `test_autogenerate_against_sqlite_notes_is_empty` and
  `test_autogenerate_against_sqlite_watchlist_is_empty`. Cause:
  those tests `create_all` (the expression index already exists),
  then revision 0006 batch-alters `price_bars` and reflects
  `companies` through the foreign key. SQLAlchemy 2.0.23 cannot
  reflect `upper(ticker)`. This is a scoped ignore, not a fix:
  `upgrade_head_over_create_all` ignores that one message and turns
  any other `SAWarning` into an error. `upgrade_head` on a
  `create_all` database still emits it. No Alembic revision.
  `-W error::DeprecationWarning` is unchanged.
- Decisions: batch method is new, not a rewrite of `recent_closes`.
  Company eager-load is opt-in so the watchlist API query stays a
  plain list. Default source is still latest `retrieved_at`, then
  the source name that sorts last in Python (`fake` beats
  `[IAC-DEMO-V2]`).
- QA Lows on #108, tests and docs only. A long series inserted
  out of date order must match `recent_closes`. Empty page is 1
  statement, a barless row is 2, a priced page is 4 on SQLite and
  5 on PostgreSQL (`SET TIME ZONE`). The warning wording is
  scoped ignore.

## Open work elsewhere

- #106 is merged. The `/ui` company name uses `clean_text`.
  #86 is closed (completed) since 2026-10-30T14:17:23Z.
  GitHub's closing reference for #86 is pull request #106.
  The remainder written while the issue was treated as open:
  when the ticker and the ISIN are both duplicates, report both;
  `watchlist_stale_price_days` still has no `ge=1` check.
  Stripping Cf characters at the edges stays undone on purpose:
  a format character beside a letter is kept, including at an
  edge.
- #108 is merged. `recent_closes_for` and
  `list_items(with_company=True)` are on master. The
  `uq_companies_ticker` reflection warning is a scoped ignore,
  not an open fix.
- #107 merged at `25af8c2`. Refs #95. Item 1 stays deferred.
- #33: the notes and theses tables, repositories, API, and `/ui`
  panel are on master. Pull request #104 merged at `c051ced`.
- #32: the watchlist backend, the `/ui` page, and the batch read
  (#108) are on master. #96 merged as PR #101 on 2026-10-28.
  Named lists are #99. The on-demand summary is #100.
- #98 review nits still open (see the section above): truncated
  422 keys in `app/core/validation.py`, copying `exc.errors()`
  before editing, docs for surrogate keys and the watchlist
  `too_long` gate, and a 201 test for an extra surrogate key.
- #102 stays open. `REVIEW.md` is on master (pull request #124
  merged at `e71c098`). The Code Reviewer agent file is still
  not committed.
- #103: comments on buy and sell transactions, deferred until #57
  brings transactions.
- #8 and #10: the instrument Alembic baseline is still open,
  and `init_db` still uses `create_all`.
- #54: the real Yahoo adapter, and the case where a Yahoo HTTP
  failure looks like "no data", stay on #54. Post-demo work
  runs from #54 through #58.
- #26: instrument type and ISIN are on master. Master's
  work-state still records that the shipped `/ui` used
  lowercase `stock` and did not show `isin` before the later
  form work.
- #34: company and financial-metrics forms. ETF/ETC attribute
  forms stay on #28. A `source=manual` column and a synthetic
  marker that survives a description edit are still open there.
- Demo-v1 price profiles: `run_demo` loads demo-v2, and the
  manual `seed_demo` steps stay demo-v1 unless
  `--fixture demo-v2`. The fake collector still serves demo-v1
  price profiles. The `/ui` synthetic badge labels
  `[IAC-DEMO-V1]` as `demo-v1` and `[IAC-DEMO-V2]` as `demo-v2`
  (`demo_source_label` in `app/ui/view_models.py`).
- #99: named watchlists (several lists per company).
- #100: on-demand AI summary of recent moves in a watchlist row.
- #28: this branch adds the attribute table, the price-derived
  metrics, the detail API, and the read-only detail section.
  Edit forms are still later. Yahoo still does not implement
  `FundAttributes`.
- Local SQLite 3.54 casts a float to text with more digits than
  the SQLite in CI. Two `0006` boundary tests fail locally on
  `master` for that reason. Not tracked in an issue yet.
- #57, #58, and #65 are open post-demo issues. #57 is
  portfolio holdings (model, manual or CSV import, privacy).
  #58 is the market scanner and buy, sell, and opportunity
  signals. #65 is the AI Portfolio, after real portfolios and
  signals. None of them is on this branch.
- #27 is still open. PR #83 merged on 2026-10-21 and its body
  says Refs #27. Price-bar storage and the demo-v2 fixture
  landed in that pull request. ETF and ETC attribute columns
  stay on #28, which is still open, so #83 did not close #27.
- #95 stays open. Items 2–5 are on master with #107. Item 1
  (skipped-bar visibility) waits for the server phase (#93).
  The GET body stays a list of bars. #94 merged on 2026-10-22
  (revision `0006`).
- Tooling: `.github/workflows/tests.yml` runs the two pytest
  jobs only. The workflow says neither job lints, so CI does
  not run black, isort, or flake8. `setup_database.py` fails
  flake8: unused `Session` (line 14) and unused `engine`
  (line 19), and E402 on lines 19 and 20 because those
  imports follow the `sys.path` change.
- Dependencies: `google-genai` is not pinned. It waits for
  the Gemini adapter (README and product requirements). PyPI
  `google-genai` 2.32.0, checked 2026-10-22, requires
  `websockets<17.0,>=13.0.0`. `requirements-dev.lock` pins
  `websockets==17.2`, so installing `google-genai` would
  downgrade `websockets`. `jinja2` is already pinned at
  3.1.6.
