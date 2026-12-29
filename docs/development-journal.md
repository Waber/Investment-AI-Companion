# Development Journal

## 2026-12-29 - /ui DEGIRO-style instrument detail layout (Refs #166)

- Slice 3 of issue #166: restyle `/ui/instruments/{id}` only.
  Watchlist and import/form layouts stay for later pull requests.
  Refs #166.
- The detail page has a header card with the instrument name as
  `h1`, ticker, type pill, exchange, currency, synthetic badge,
  watchlist heart, notes toggle, and the existing edit, delete,
  add-metrics, and Yahoo refresh actions. Facts, score, metric
  tables, fund attributes, and price metrics sit in cards that
  reuse the Slice 1 tokens. Metric tables scroll inside
  `.table-scroll`. Price figures are compact tiles. Missing
  values stay muted `brak danych` / `no data`. Score breakdown
  text is unchanged. HTMX heart, research panel, and OOB swaps
  keep their ids and targets.
- Catalog keys added in both PL and EN: `detail.facts`.
- PR #189 review notes: `ListFilters.active` is the one
  "any filter" check for the full catalog page and the HTMX
  partial. Slice 2 docs now record CI SQLite green on
  `2948cee` (Actions run 51949436249) and the pre-existing
  `StarletteDeprecationWarning`.
- No DEGIRO logo, name, or assets. CSP stays `default-src 'self'`.
  No new JS/CSS libraries. No `|safe` / `Markup`. No model,
  schema, migration, collector, scoring, or AI adapter change.
- Verification (Linux, Python 3.12.3, SQLite 3.45.1, no `.env`):
  `python3 -m pytest -q -p no:cacheprovider -W
  error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-report=term-missing --cov-fail-under=80`:
  3345 passed, 287 deselected, coverage 96.77%, 1 warning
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
  `python3 scripts/check_comment_budget.py`: OK. PostgreSQL runs
  in CI. No live market-data calls.
- Browser check (`python3 -m scripts.run_demo`, Polish):
  before screenshots on master `8c15e0b` and after screenshots
  on this branch at 1280x800 for `/ui/instruments/1`,
  `/ui/instruments/6`, and `/ui/instruments/7`, plus full-page
  versions and one 375px shot. Heart, notes panel, note add and
  delete, PL/EN, keyboard focus, and catalog filters were
  exercised. Independent console checks saw only the
  pre-existing `favicon.ico` 404. A separate browser pass
  reported HTMX CSP messages; those did not reproduce on the
  follow-up console capture.
- AI model: Grok 4.7. Time: 10:34 to 11:10 UTC. This session
  cannot read the usage meter.
- Layout pass on `65d8f86`, requested before QA: facts use two
  columns from 900px, with the description on its own full-width
  row; price tiles put the value, the range, and the source on
  separate lines; `Dodaj wskaźniki` is secondary and Yahoo
  refresh stays the one solid button; metric-table row headers
  are normal case; score measure rows use one grey background
  across the row. Catalog, watchlist, and import pages keep
  their previous layout.
- Layout-pass verification (Linux, Python 3.12.3, SQLite 3.45.1,
  no `.env`, `demo/` absent):
  `python3 -m pytest -q -p no:cacheprovider -W
  error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-report=term-missing --cov-fail-under=80`:
  3345 passed, 287 deselected, coverage 96.77%, 1 warning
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
- Browser recheck at 1280px and 375px: two-column facts, score
  visible on the first screen, one primary header button,
  normal-case metric row labels, full-row score measure
  background, stacked price-tile lines, HTMX heart and notes,
  unclipped focus rings. Catalog, watchlist, and import pages
  were unchanged. Follow-up console capture saw only the
  pre-existing `favicon.ico` 404. A separate browser pass again
  reported HTMX CSP messages; those did not reproduce on the
  follow-up capture. After screenshots in
  `/opt/cursor/artifacts/issue-166-slice3/` were retaken.
  Time: 11:09 to 11:25 UTC.
- QA follow-up on `385f5e6`: `Dodaj atrybuty` is
  `btn-secondary` on an ETF or ETC with no fund-attributes row,
  so Yahoo refresh stays the only solid header action. Tests
  pin that link for both types. Each metrics card asserts its
  own `.table-scroll` wrapper around the annual, quarterly, or
  other table; removing the wrapper fails those tests. The
  notes toggle form is pinned to `hx-target="#research"`.
- QA follow-up verification (Linux, Python 3.12.3, SQLite
  3.45.1, no `.env`, `demo/` absent):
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
- Known follow-up, not fixed here: QA measured a 12px page
  overflow at 375px (`scrollWidth` 372 vs `clientWidth` 360)
  from the header search. The same overflow is on master
  `8c15e0b`.
- QA console on `385f5e6`: 6 runs, and 3 runs on master, did
  not reproduce the earlier HTMX CSP messages. Only the
  `favicon.ico` 404 appeared. The cause of the earlier report
  is unknown. Time: 11:36 to 11:45 UTC.

## 2026-12-26 - /ui DEGIRO-style catalog layout (Refs #166)

- Slice 2 of issue #166: catalog (`/ui`) layout, plus the two
  Minor and two Nit findings from the PR #188 review. Instrument
  detail, watchlist, and import/form layouts stay for later
  pull requests. Refs #166.
- `/ui` now has one search field: `#global-search` in the sticky
  header. The duplicate `input[name=q]` is gone from the catalog
  filter bar. On the catalog page the header input and its submit
  button use `form="catalog-filters"`, so a plain GET still sends
  `q`, `type`, `exchange`, and `currency` together. HTMX live
  search uses `delay:300ms` and `hx-push-url="true"` and includes
  the active selects. Watchlist, import, and instrument pages keep
  the header's own `GET /ui` form. The OOB `language-next-pl` /
  `language-next-en` inputs still update after every filter swap.
- The catalog page has a header bar with primary `Dodaj instrument`
  and secondary `Pobierz z Yahoo` actions, a filter card, a result
  count, a broker-style table in `.table-scroll`, and an empty
  state. `Wyczyść filtry` / `Clear filters` appears when any of
  `q`, `type`, `exchange`, or `currency` is active. An HTMX swap
  also replaces `#clear-filters` out of band.
- `table { overflow: hidden }` is gone. Corner cells are rounded
  with `border-collapse: separate`, so a 3px `:focus-visible`
  outline is not clipped. Sticky nav `top: var(--header-height)`
  stays inside `@media (min-width: 900px)`, and the header does
  not wrap at that width.
- Catalog keys added in both PL and EN: `filter.clear`,
  `list.results`.
- No DEGIRO logo, name, or assets. CSP stays `default-src 'self'`.
  No new JS/CSS libraries. No `|safe` / `Markup`. No model,
  schema, migration, collector, scoring, or AI adapter change.
- Verification (Linux, Python 3.12.3, SQLite 3.45.1, no `.env`):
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
  `python3 scripts/check_comment_budget.py`: OK. PostgreSQL runs
  in CI. No live market-data calls.
- Browser check (`python3 -m scripts.run_demo`, 1280x800, Polish):
  before screenshots on master `7be6ebf` and after screenshots on
  this branch for `/ui`, `/ui?type=STOCK&q=DEMO_PL`, and
  `/ui?q=NONEXISTENT`. The stored type filter id is `stock`, so
  `type=STOCK` matches no rows; `/ui?type=stock&q=DEMO_PL` shows
  the two matching instruments. Typing in `#global-search` swapped
  `#instrument-results` and kept a single search field. Changing
  Typ kept `q`. The ticker focus ring was fully visible. Console:
  no CSP errors and no JS errors.
- AI model: Grok 4.7. Time: 10:13 to 11:40 UTC. This session
  cannot read the usage meter.
- QA on `fcbf54d` asked for test-only gaps: the header submit
  button `form="catalog-filters"` on `/ui` and its absence on
  other pages, `Wyczyść filtry` for each non-`q` filter alone,
  an unfiltered HTMX `GET /ui` that clears OOB `#clear-filters`,
  and `/ui/companies/new` in the non-catalog header-search loop.
  Production code was not changed. The seeded exchange in these
  tests is `DEMO-WSE`.
- QA follow-up verification (Linux, Python 3.12.3, SQLite, no
  `.env`): `tests/test_ui_pages.py` and `tests/test_ui_shell.py`:
  54 passed. black, isort, and flake8 clean on those two files.
  `python3 scripts/check_comment_budget.py`: OK. The CI SQLite
  command gave 3324 passed, 1 failed, 287 deselected, coverage
  96.77%. The failure is
  `test_hung_upstream_does_not_stall_other_routes`, a timing
  check outside this change; it passed in isolation. The same
  run also printed the pre-existing
  `StarletteDeprecationWarning` (1 warning). CI SQLite on
  `2948cee` was green (Actions run 51949436249). PostgreSQL
  runs in CI. Time: 11:49 to 12:45 UTC.

## 2026-12-25 - /ui design tokens and DEGIRO-style app shell (Refs #166)

- Slice 1 of issue #166: shared `/ui` shell and design system only.
  Catalog, instrument detail, watchlist, and import/form page
  layouts stay for later pull requests. Refs #166.
- `static/ui.css` now uses the broker palette as custom properties:
  canvas `#f4f5f7`, white surfaces, slate text, accent `#0062b8`,
  gain/loss/warning colours, 6px cards, 4px controls, pill badges,
  system sans-serif, and tabular numbers. Shared tables, buttons,
  inputs, definition lists, notices, warnings, and error summaries
  pick up that look without changing page markup.
- `base.html` keeps the skip link and the POST language switch
  (`/ui/language/pl` and `/ui/language/en`, hidden `next` fields).
  The sticky header adds a GET search form to `/ui` with `name="q"`.
  Primary nav links to Instruments, Watchlist, and Yahoo Import,
  with original inline SVG icons. `active_nav` in
  `app/ui/templating.py` sets `aria-current="page"`. No disclaimer
  banner. CSP stays `default-src 'self'`. No new JS/CSS libraries.
- Catalog keys added in both PL and EN: `nav.import`, `nav.primary`,
  `search.label`, `search.placeholder`.
- Tests: `tests/test_ui_shell.py` covers nav links, `aria-current`,
  header search, language switch, CSP, and no disclaimer. Existing
  language-switch HTML and catalog key checks were updated.
- QA on `7a17f2f` asked for a pin on `#global-search` itself, a
  POST guard for the GET-only prefill, escaping and Polish
  characters in that field, and the exact lint commands. Those
  tests are on this branch.
- Verification (Linux, Python 3.12.3, SQLite 3.45.1, no `.env`):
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
  `python3 scripts/check_comment_budget.py`: OK. PostgreSQL runs
  in CI. No live market-data calls.
- Browser check (`python3 -m scripts.run_demo`, 1280x800, Polish):
  before screenshots on master `d7a2b49` and after screenshots on
  this branch for `/ui`, `/ui/instruments/3`, `/ui/watchlist`, and
  `/ui/import`. Header search for `DEMO_PL_TECH` filtered the list.
  PL/EN kept the query. Console: `favicon.ico` 404, pre-existing.
  No CSP errors and no JS errors.
- No model, schema, migration, collector, scoring, or AI adapter
  change.
- AI model: Grok 4.7. Time: 22:20 to 22:50 UTC, QA follow-up
  23:12 to 23:25 UTC. This session cannot read the usage meter.

## 2026-12-24 - Remove the /ui disclaimer banner (Refs #184)

- Owner decision of 2026-12-11 on issue #184: remove the yellow
  banner and the not-financial-advice notice completely. No footer
  replacement. This matches the 2026-10-10 decision in AGENTS.md
  and requirements section 12.
- Removed `<p class="disclaimer" role="note">` from
  `app/ui/templates/base.html`, the `.disclaimer` rules in
  `static/ui.css`, and the `disclaimer` key from both catalogs.
  The PL/EN switch, Yahoo import notice, and other notices stay.
- Tests that asserted the banner text now assert it is absent.
  `test_main_pages_have_no_disclaimer_banner` covers `/ui`, an
  instrument detail, the watchlist, and `/ui/import` in PL and EN.
- Living docs that still said the shipped `/ui` showed the banner
  were updated: AGENTS.md, product requirements, RUN_DEMO.md,
  demo-data.md, HANDOFF.md, and the frontend-developer agent note.
- No model, schema, migration, collector, scoring, or AI adapter
  change. Jinja2 autoescape, CSP, and `|safe` are unchanged.
- Verification (Linux, Python 3.12.3, SQLite 3.45.1, no `.env`):
  `python3 -m pytest -q -p no:cacheprovider -W
  error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-report=term-missing --cov-fail-under=80`:
  3308 passed, 287 deselected, coverage 96.77%. black, isort, and
  flake8 clean on the changed Python files.
  `python3 scripts/check_comment_budget.py`: OK. PostgreSQL runs
  in CI. No live market-data calls.
- Browser check on the demo (`python3 -m scripts.run_demo`):
  before screenshots on master `5c04997` showed the yellow banner
  on `/ui`, instrument detail, watchlist, and `/ui/import` in
  Polish. After this branch the banner is gone on those pages.
  Console: `favicon.ico` 404, pre-existing. No CSP errors.
- AI model: Grok 4.7. Time: 08:13 to 08:30 UTC.

## 2026-12-23 - Ask rules for local settings and worktree copies

- Przemek asked for both open points from PR #180: an ask rule for
  `.claude/settings.local.json`, which can add hooks too, and rules
  for worktree copies under `.claude/worktrees/`.
- `.claude/settings.json` now has six ask rules: the three files at
  the project root and at `/.claude/worktrees/*/`. The permission docs
  say Edit rules use gitignore syntax, but not whether `**` enters dot
  directories, so the worktree paths are spelled out.
- Worktrees outside the project directory are not covered. An edit
  outside the working directories prompts in default and acceptEdits
  mode; in auto mode the classifier decides, and a worktree added as a
  working directory gets no prompt.
- The rules anchor at the session's primary working directory. After
  `EnterWorktree` or `/cd` into a worktree they point inside it, and
  the main checkout's script (which the hook still runs) matches no
  rule. A branch cut before PR #180 has no ask rules.
- Also not covered: hooks declared in subagent or skill frontmatter
  (`.claude/agents/`, `.claude/skills/`, `.agents/skills/`).
- The test compares the six rules as a set and checks that the two
  tracked targets exist; it fails with master's two rules. AGENTS.md
  names the new files.
- Verification: `pytest -q -p no:cacheprovider -W
  error::DeprecationWarning tests/test_check_comment_budget.py`: 75
  passed. black, isort, flake8 and the checker: clean.
- QA on `a4b788c`: pass. 27 of 31 mutants killed. Survivors
  (order or duplicates, an extra `allow`, a typo in the untracked
  `settings.local.json` path, and `defaultMode: bypassPermissions`).
  The test now also fails on a `defaultMode` key. Full CI
  SQLite command: 3303 passed, 2 known #122 failures, 287 deselected,
  96.77%.
- Security on `a4b788c`: approve with nits. L1 (the outside-working-
  directory sentence), L2 (rules follow the primary working directory)
  and N1 (how to check the worktree rule) are fixed in the docs.
- AI model: Claude Opus 5.5 (main session). Time: 15:15 to 15:19 CET,
  notes 15:20 to 15:25 CET.
- Code review round 1 on `0307645`: ready with fixes, 3 Minor. F1:
  AGENTS.md now states the working-directory condition once for all
  files. F2: the survivor list above, and the `defaultMode` assert.
  F3: the PR body's undo reverts every commit. Its question on
  frontmatter hooks is answered in the "not covered" list. 75 passed;
  the `defaultMode` mutant now fails the test. Time: 15:30 to 15:31 CET.
- QA on the fix delta: pass, one wording nit fixed. Code review
  round 2 on `d8ef011`: ready with fixes, 3 Minor (F4 work-state check
  timing, F5 minimal undo in the PR body, F6 this entry's F3 line),
  fixed. Time: 15:33 to 15:36 CET.
- Przemek's decisions: merge this PR, add the `.gitignore` entries
  here, no user-level absolute rules. `.gitignore` now ignores
  `.claude/settings.local.json` and `.claude/worktrees/`; before, only
  a global git rule kept the local file out. Time: 16:03 CET.
- QA on `1f91aec`: pass; no tracked file becomes ignored, full CI
  SQLite command 3303 passed, 2 known #122 failures, 96.77%. Fixed on
  top: a test that git ignores both paths without the global rule
  (deleting either line fails it), the trailing space on the touched
  `.gitignore` line, and the 15:45 start time above. 77 passed.
  Time: 16:10 to 16:11 CET.

## 2026-12-23 - Code review round 4 and merge of the comment budget (PR #180)

- Code review round 4 on `67d86a7`: ready with fixes, one Minor (F8:
  stale PR body), fixed in the PR body. It asked whether the ask rules
  should cover worktree copies under `.claude/worktrees/`.
- CI green on all three jobs. Przemek authorized the merge; merged
  with Rebase and merge as `8b3dc00` at 12:20 CET.

## 2026-12-23 - Ask rules for the hook script and settings (PR #180)

- Przemek's decisions after code review round 3: the "About me"
  wording and the review list stay; the comment budget check stays
  optional in branch protection; add `ask` rules.
- `.claude/settings.json` now has `permissions.ask` for
  `Edit(/scripts/check_comment_budget.py)` and
  `Edit(/.claude/settings.json)`. Per the Claude Code permissions docs,
  `/path` anchors at the project root, `Edit` rules cover Write and
  MultiEdit, and ask rules are never auto-approved, bypassPermissions
  included; where no prompt can be shown (dontAsk, `-p`) the edit is
  refused. They do not cover shell edits such as `sed -i`; AGENTS.md
  says so.
- New test pins both rules and checks that each names a file that
  exists; it fails without them.
- QA on `765216a`: pass. 13 of 14 changed settings files fail the new
  test (the 14th only adds the same paths to `allow`, which ask
  overrides). Full CI SQLite command: 3303 passed, 2 known #122
  failures, 287 deselected, 96.77%.
- Security on `765216a`: approve with nits. N1 (the "every mode"
  wording) and QA's F1, F3 and F4 are fixed on top. L1 (no ask rule
  for `.claude/settings.local.json`, which can also add hooks) is left
  to Przemek.
- AI model: Claude Opus 5.5 (main session). Time: 11:55 to 12:02 CET,
  fixes 12:05 to 12:12 CET.

## 2026-12-11 - Code review round 2 fixes on the comment budget (PR #180)

- Code review round 2 on `a254634`: not ready, 0 Critical, 1
  Important, 2 Minor. F1 to F4 from round 1 are fixed.
- F5 (Important): no test covered `--ignore-submodules=all` on the
  `--name-only` call; a run without paths would have run a submodule's
  clean filter. The submodule test now also runs the check without
  paths; dropping the flag fails it.
- F6 (Minor): four entries of this PR ended after their own commit.
  Their end times now match the commit times.
- F7 (Minor): the verification below.
- Verification: `pytest -q -p no:cacheprovider -W
  error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-fail-under=80` (no `.env`, `DATABASE_URL`
  unset): 3302 passed, 2 failed (known #122), 287 deselected, coverage
  96.77%. black, isort, flake8 and the checker itself: clean.
- AI model: Claude Opus 5.5 (main session). Time: 13:15 to 13:23 CET.

## 2026-12-11 - Security delta check and code review round 1 on the comment budget (PR #180)

- Security on `be80c32`: approve with three notes. A tracked submodule
  could run its own clean filter, a worktree whose `.git` file points
  at another repository was accepted, and an unset
  `CLAUDE_PROJECT_DIR` made the hook look for `/scripts/...`.
- Code review round 1 on `be80c32`: not ready, 0 Critical, 1
  Important, 3 Minor. F1: no test pinned `--no-color`,
  `--no-ext-diff` or `--no-textconv`; dropping either of the first two
  made the checker pass everything under `color.diff=always` or
  `diff.external`. F2: AGENTS.md said "not in the code" next to the
  two-line rule. F3: developer.md said "CI does not lint". F4: the PR
  body's count for PR #177 (65; 75 with the current checker) and its
  claim that no local git config can run a command (a clean filter can).
- Fixes: `--ignore-submodules=all`; the chosen worktree must share the
  project's git common directory; the hook command exits 0 without
  `CLAUDE_PROJECT_DIR`; a `+++ ` line is a header only between
  `diff --git` and the first hunk. Tests for `color.diff=always`,
  `diff.external` and a repository textconv (each of the three flag
  mutants now fails one test), a submodule and a redirected `.git`
  file. AGENTS.md and developer.md keep the two-line reason in code;
  AGENTS.md says moved code counts as added. REVIEW.md lists
  `.claude/settings.json` and the checker as always needing Przemek.
- Verification: `tests/test_check_comment_budget.py`, 74 tests.
- AI model: Claude Opus 5.5 (main session). Time: 12:50 to 13:06 CET.

## 2026-12-11 - Security round 2 and QA round 2 notes on the comment budget (PR #180)

- Security round 2 on `5718097`: approve with one note (a foreign
  repository nested in the project could still run `textconv` or a
  clean filter). QA round 2: pass, plus notes N1 to N5.
- Fixes: the hook asks `git worktree list` in the project and runs git
  only in one of those worktrees, so a nested foreign repository is
  never used and worktrees outside the project (the scratchpad) are
  checked too (N1, N2). `--no-textconv` on the diff. A `+++ ` line
  counts as a file header only after a `--- ` line. The hook command
  exits 0 when the checkout has no script (N3). A path outside the
  repository prints one line (N4). The nested-repository test now
  plants `textconv`, a clean filter and `fsmonitor` in a real nested
  repository (N5).
- Verification: `tests/test_check_comment_budget.py`, 68 tests, 99%
  of the checker; six new or changed tests fail on `7447e54`.
- Local CI SQLite command: 3296 passed, 2 known macOS failures
  (#122), coverage 96.76%.
- AI model: Claude Opus 5.5 (main session). Time: 12:30 to 12:45 CET.

## 2026-12-11 - QA round 2 on the comment budget (PR #180)

- Scope: QA of head `5718097` (delta `393e8c1..5718097`). CI on that
  head: comment budget passed on merge commit `118ba1d`, whose first
  parent is the base `45fc78b`, so `--base HEAD^1` is right. A planted
  violation on a local merge commit fails with `HEAD^1` and passes
  with `HEAD^2`, so the parent order matters. SQLite 3290 passed at
  96.76%, PostgreSQL 287 passed.
- Mutation: 12 mutants on the new lines, 5 killed and 7 survived on
  `5718097`. Tests added for the 7: an untouched test-module docstring
  passes, a long one is reported once, a form feed keeps YAML and
  indented Python comment lines, the last line of a new file without a
  newline counts, and the repository's `core.fsmonitor` does not run.
  The outside-the-project hook test passed on its mutant because
  `pytest.fail` with a list raised `TypeError`, which the hook swallows,
  so it now records the `_git` calls. All 12 mutants are killed.
- Worktrees: with the hook script from the main checkout, a file in
  `.claude/worktrees/<name>` is checked against that worktree's own
  diff. A Claude Code session started in a worktree checks that
  worktree. A file in a worktree outside the project, like the
  scratchpad worktrees, is not checked when the script comes from the
  main checkout. A repository nested inside the project still runs its
  own `filter.*.clean` and `diff.*.textconv` commands. Both are notes
  for the author and Security.
- Verification: the CI SQLite command, 3294 passed, 2 failed (the known
  macOS cases of #122), coverage 96.76%, the checker at 99%. black,
  isort, flake8 and `python3 scripts/check_comment_budget.py` pass.
  PostgreSQL ran only in CI.
- AI model: Claude Opus 5.5 (QA subagent). Time: 12:24 to 12:39 CET.

## 2026-12-11 - Security round 1 and QA B1 fixes on the comment budget (PR #180)

- Security round 1 on `47b0208` (Claude Opus 5.5 subagent): approve
  with nits. Low: the hook ran git in whatever repository held the
  edited file, so a crafted `.git/config` (`core.fsmonitor`) could run
  code without a prompt. Nit: paths were git pathspecs, so a file named
  `*.py` matched every file. Note: the hook runs a repository script
  after every edit, so a change to that script changes what runs.
  Przemek decides whether to add `ask` permission rules for it.
- Fixes: the hook checks only files inside this project (the
  script's own checkout) and repositories inside it; git runs with
  `--literal-pathspecs` and `core.fsmonitor=false`. QA B1: a module
  docstring in `tests/` is a violation, as AGENTS.md says. From the
  QA notes: the command works from a subdirectory, a git failure
  prints one line, a byte order mark and form feeds keep line numbers,
  and CI uses `--base HEAD^1` instead of `pull_request.base.sha`.
  AGENTS.md says that touching an old block makes it count.
- Verification: `tests/test_check_comment_budget.py`, 60 tests, the
  checker at 99% branch coverage; the new tests fail on `393e8c1`.
- AI model: Claude Opus 5.5 (main session). Time: 12:05 to 12:24 CET.

## 2026-12-11 - QA round 1 on the comment budget (PR #180)

- Scope: QA of head `47b0208`. CI on that head: comment budget passed
  (`Comment budget: OK` on the detached merge commit), SQLite 3260
  passed at 96.74%, PostgreSQL 287 passed. The one warning
  (`StarletteDeprecationWarning` from `fastapi.testclient`) is on master
  too.
- Fixed in `scripts/check_comment_budget.py`, each with a test that
  fails on `47b0208`: a non-UTF-8 byte anywhere in the diff crashed the
  run (`UnicodeDecodeError`); a committed path with a space or a
  non-ASCII character was skipped; `diff.noprefix` or
  `diff.mnemonicPrefix` skipped every committed file;
  `diff.interHunkContext` counted unchanged lines as added; the hook and
  a path argument counted every line of a renamed file (the pathspec hid
  the rename source), so the hook flagged old comments CI passes;
  `# pragmatic` and `# nosecurity` counted as directives.
- Tests added for surviving mutants: async functions, a nested `tests/`
  directory, an untouched module docstring, the merge base (not the base
  tip), indented YAML comments, ignored files, a changed symlink to a
  directory, a symlinked project path in the hook, and the `.yaml`,
  `.cfg`, `.ini`, `.gitignore` and `Dockerfile` kinds. Mutation: 20
  mutants on `47b0208`, 9 killed and 11 survived; all 11 and 5 mutants
  of the fix are killed now.
- Open for the author: test-module docstrings pass although AGENTS.md
  says nothing in `tests/` has a docstring (134 of 152 test modules have
  one), so either the rule or the checker changes.
- Verification: the CI SQLite command, 3280 passed, 2 failed
  (`tests/test_price_bar_migration.py`, the known macOS float cases of
  #122), coverage 96.76%, the checker at 99%. black, isort, flake8 and
  `python3 scripts/check_comment_budget.py` pass. The hook was run end
  to end with a PostToolUse payload from `/` (exit 2, stderr only).
  PostgreSQL ran only in CI.
- AI model: Claude Opus 5.5 (QA subagent). Time: 11:56 to 12:12 CET.

## 2026-12-11 - Comment budget: CI check, Claude Code hook, and agent rules

- Scope: too many comments and long docstrings were added to code (PR
  #177 alone would have broken the new limits in 65 places).
  Przemek asked on 2026-12-10 for a guardrail in a separate PR.
- `scripts/check_comment_budget.py` (standard library only) checks the
  lines a change adds since the merge base with `origin/master`,
  including uncommitted and untracked files. Limits: a `#` comment
  block of at most 2 lines (Python, YAML, TOML, INI, shell); no
  docstring on a private function or anywhere in `tests/`; at most 3
  lines on a public function or class and 5 on a module (Alembic header
  lines excluded). Directives (`# noqa`, `# type:`, shebang) and inline
  comments do not count. Lock files, `static/vendor/` and
  `.agents/skills/` are skipped. Old comments are checked only when a
  change touches them.
- CI: `.github/workflows/comment-budget.yml` runs it on every pull
  request against `HEAD^1`, the base side of GitHub's merge commit.
- Claude Code: `.claude/settings.json` adds a `PostToolUse` hook on
  Edit, MultiEdit and Write. It runs the checker for the edited file
  and returns exit code 2 with the violations, so the agent sees them
  right after the edit. Any error inside the hook exits 0, so the hook
  never blocks work by itself.
- AGENTS.md: "About me" asks for explanations in the chat or the PR,
  not in code; a new "Comments" section holds the limits.
  REVIEW.md: a comment that restates the code is a Minor finding even
  within the budget. The developer and frontend-developer agents run
  the checker before they push.
- Verification: `tests/test_check_comment_budget.py`, 30 tests, the
  checker at 98% branch coverage. The CI SQLite command and black,
  isort and flake8 results are in the PR body. Run against PR #177
  (`--base af300d7`): 65 violations.
- AI model: Claude Opus 5.5 (main session). Time: 11:35 to 11:55 CET.

## 2026-12-10 - Code review round 2 fixes on the empty-database migrations (Refs #8, Refs #10)

- Scope: the three findings of code review round 2 on PR #177 head
  `e223ee5`. Revisions 0002 to 0012 are frozen and unchanged.
- F6 (Important): on a connection with SQLite foreign keys on (the
  application engine, so `python setup_database.py`), a
  `financial_metrics` row whose company is gone stopped 0013's batch
  copy with `IntegrityError` and left `_alembic_tmp_financial_metrics`
  behind. Decision (Przemek): keep such a row, as 0007 does. 0013 now
  runs the copy the way 0007 copies `companies`: `autocommit_block`,
  `PRAGMA foreign_keys=OFF` (checked), its own `BEGIN`/`COMMIT`,
  `ROLLBACK` on any failure, the previous pragma restored, and
  `PRAGMA foreign_key_check` before and after so the copy cannot add a
  violation. The helpers are copied, not imported, so 0013 stays
  self-contained. Every refusal (leftover copy, oversized amount) runs
  before the block, so it still changes nothing. The downgrade's NULL
  clearing moved inside the copy transaction, so a failed downgrade
  does not keep the cleared cells. A caller with an open transaction
  is refused first, as in 0007, because the block would commit it.
  Three tests had to roll back a read transaction before migrating.
- F8 (Minor): DATABASE_SETUP.md items 5 and 6 said "Nothing was
  changed". They now say that revision changed nothing, and that on
  SQLite earlier revisions of the same run may already be stored.
  Item 7 says where a leftover copy can still come from and that
  0013 keeps an orphan row.
- F9 (Minor): `prepare_database` defaults to
  `upgrade_versioned=False`, like `init_db` and the module docstring.
  Every production caller already passes it; a new test pins the
  default.
- Follow-up: issue #179 tracks the same orphan and foreign-key problem
  in 0012 (`fund_attributes`), and 0012's SQLite downgrade casting
  `'1_000'` to 1.0. 0012 is on master and is not changed here.
- Red then green: the five new 0013 tests failed on `e223ee5` (three
  with `FOREIGN KEY constraint failed`, one did not raise, one with no
  `_with_foreign_keys_off`) and pass now. The default test failed
  before F9.
- Verification: the CI SQLite command (no `.env`, `DATABASE_URL`
  unset): 3211 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 287 deselected, coverage
  96.70%. `python setup_database.py` on a scratch 0012 SQLite file
  with an orphan row reached 0013 and kept the row. black, isort,
  flake8 clean on the changed Python files. PostgreSQL not run
  locally (CI).
- AI model: Claude Opus 5.5 (Developer subagent). Time: 08:42 to
  08:58 CET.
- QA round 6 (Claude Opus 5.5 subagent), 08:55 to about 09:30 CET:
  pass. 20+1 mutants, 14 killed by the existing tests. The real gaps
  M3 (restore always ON), M6 (clear-cells outside the copy
  transaction) and M21 (the before-set limited to financial_metrics)
  are killed by the tests QA added in `c362056`. M11, M14 and M15 are
  equivalent or defensive. The edge cases are fine. CI on `c362056`:
  SQLite 3219 passed, PostgreSQL 287 passed. Nits: DATABASE_SETUP.md
  item 7, and a relative revision path in one test.
- Security round 6 (Claude Opus 5.5 subagent): approve with nits. One
  Low: when SQLite rolled the copy back by itself (interrupt, full
  disk, I/O error, busy, out of memory), the explicit `ROLLBACK`
  raised "cannot rollback - no transaction is active", the pragma
  restore was skipped, the pooled connection kept foreign keys off,
  and the real error was hidden. One informational note: the copy
  commits before Alembic writes the version row.
- Round 6 fixes: 0013 now runs `ROLLBACK` only while
  `raw.in_transaction` is true, ignores a cleanup error so the error
  that stopped the copy propagates, and always restores the pragma.
  When the restore itself fails, the connection is soft-invalidated:
  the migration finishes on it and the pool discards it at the next
  checkout. The module docstring says what a crash between the copy
  commit and the version row leaves. DATABASE_SETUP.md item 7 names
  `IntegrityError` for 0012. The test loads 0013 by a path relative to
  the test file. 0007 has the same cleanup gap and is frozen; it needs
  a follow-up issue.
- Round 6 red then green: on `c362056`,
  `test_0013_restores_foreign_keys_after_sqlite_rolls_back_itself`
  (a one-shot progress handler interrupts the canonical `UPDATE`
  during `prepare_database`) failed with "cannot rollback - no
  transaction is active", and both cases of
  `test_0013_discards_a_connection_it_cannot_restore` failed. All pass
  now; with the soft invalidation removed, the restore cases fail.
- Round 6 verification: the CI SQLite command (no `.env`,
  `DATABASE_URL` unset): 3220 passed, 2 failed (the known #122 tests),
  287 deselected, coverage 96.70%. black, isort, flake8 clean on the
  changed Python files. PostgreSQL not run locally (CI).
- AI model: Claude Opus 5.5 (Developer subagent). Time: 09:18 to 09:26
  CET.
- QA round 7 (Claude Opus 5.5 subagent), 09:25 to 09:51 CET: pass. 17
  mutants on the cleanup, 10 killed by the existing tests. Four
  survivors are killed by the tests QA added in `30c18e2`: cleanup
  errors not swallowed, the nested `finally` removed, `BaseException`
  narrowed, and `COMMIT` moved out of the `try`. Two were equivalent.
  CI green on `607fe22` (run 48504321034) and on `30c18e2` (run
  48507329364); the suite on `30c18e2` had 3223 passed plus the two
  known #122 failures, at 96.70%.
- Security round 7 (Claude Opus 5.5 subagent): the round-6 Low is
  fixed; approve with one nit, the same case QA found.
- The case (QA and Security): a `ROLLBACK` that fails while the
  transaction stays open (an interrupt or out of memory on the
  `ROLLBACK`, or a second Ctrl-C). The cleanup went on, `PRAGMA
  foreign_keys=ON` did nothing inside the transaction, and Alembic's
  `autocommit_block` then committed the partial copy and returned the
  connection to the pool with foreign keys off.
- Round 7 fixes: the cleanup tries `ROLLBACK` a second time. If the
  transaction is still open, it hard-invalidates the connection, which
  closes the DB-API connection, so SQLite discards the partial copy
  and the pool never sees that connection again. In that case
  Alembic's own commit of its placeholder transaction raises
  `PendingRollbackError`, with the copy error as its `__context__`.
  The original error cannot stay on top there, because Alembic raises
  from its own `finally`; data safety comes first. The restore now
  reads `PRAGMA foreign_keys` back and soft-invalidates on a mismatch.
  When SQLAlchemy has already invalidated the connection (Ctrl-C
  inside an execute), the cleanup does nothing more, so a closed
  connection's `ProgrammingError` no longer joins the chain. The docstring
  says "rerunning the migration is safe". DATABASE_SETUP.md item 7
  says setup prints only `Error type: IntegrityError` for 0012 and
  that each failed run leaves `_alembic_tmp_fund_attributes` again.
- Round 7 red then green: on `30c18e2`, 5 failed:
  `test_0013_never_commits_a_copy_whose_rollback_is_interrupted[once]`
  (QA's repro; a fresh sqlite3 connection saw row 5 committed),
  `[always]`, `test_0013_keeps_ctrl_c_when_sqlalchemy_closes_the_connection`,
  and the two `ignored` cases of
  `test_0013_discards_a_connection_it_cannot_restore`. All 46 tests in
  the file pass now.
- Round 7 verification: the CI SQLite command (no `.env`,
  `DATABASE_URL` unset): 3228 passed, 2 failed (the known #122 tests),
  287 deselected, coverage 96.70%. black, isort, flake8 clean on the
  changed Python files. PostgreSQL not run locally (CI).
- AI model: Claude Opus 5.5 (Developer subagent). Time: 09:51 to 09:59
  CET.
- QA round 8 on `7116886` (Claude Opus 5.5 subagent, 09:59 to 10:04
  CET): pass, nothing blocking. Local CI SQLite command 3228 passed,
  2 failed (known #122), coverage 96.70%. CI run 48509754778 green on
  both jobs. 12 mutants on `_abandon_copy` and `_restore_foreign_keys`:
  10 killed, 2 equivalent (the `break` when no transaction is open, and
  an unreachable `bind.invalidated` guard in the restore). Item 7 was
  checked end to end with `setup_database.py`.
- Security round 8 on `7116886` (Claude Opus 5.5 subagent): approve.
  The round-7 case is closed; hard invalidation cannot commit or hand
  back a connection with foreign keys off. One doc nit: no
  Troubleshooting entry for `PendingRollbackError`.
- Round 8 fixes (Claude Opus 5.5, main session, 10:04 to 10:10 CET):
  DATABASE_SETUP.md item 8 covers `PendingRollbackError`; the
  unreachable guard in `_restore_foreign_keys` is removed.
  Verification on `61bcb18`: the CI SQLite command (no `.env`,
  `DATABASE_URL` unset) 3228 passed, 2 failed (known #122), 287
  deselected, coverage 96.70%; CI run 48511277766 green on both jobs.
- Code review round 3 on `61bcb18`: ready with fixes, 0 Critical, 0
  Important, 1 Minor (F10: no recorded result for the head). F1 to F9
  all fixed. Fixed on top: this verification line, a PR body section
  for rounds 6 to 8, and the `LeftoverBatchCopyError` text now says
  "This migration changed nothing" (0012 may already be committed in
  the same run).

## 2026-12-09 - QA and Security round 5 on the empty-database migrations (Refs #8, Refs #10)

- Scope: QA and Security on PR #177 head `b3e7599`, and the one QA gap
  that round found. One test change and docs; no production code.
- Security round 5: approve, no findings. N5 is closed.
- QA round 5: pass. Both CI jobs are green on `b3e7599` (run
  48331229973; PostgreSQL 287 passed, SQLite 3205 passed). 37 mutants,
  32 killed; the round-4 gaps M1c, N1h, L1h and L1i are killed. The one
  real survivor, R5d (0013's plain-text rule checking only leading
  whitespace), is now killed by the `trail` and `trail_space` cases of
  `test_0013_downgrade_clears_a_cell_that_is_not_plain`. The mutant
  was applied by hand and both new cases failed.
- Follow-up, not in this PR: 0012's SQLite downgrade casts a stored
  AUM text cell `'1_000'` to 1.0, the same problem N5 fixed in 0013.
  0012 is on master and stays unchanged here.
- Verification: `pytest tests/test_financial_amount_migration.py -k
  not_plain` 6 passed; black and flake8 clean.
- AI model: Claude Opus 5.5 (coordinator). Time: 16:05 to 16:15 CET.

## 2026-12-09 - QA round 4 fixes on the empty-database migrations (Refs #8, Refs #10)

- Scope: QA round 4 on PR #177 head `b704167` and the red PostgreSQL
  CI job. Przemek approved fixing all findings in this PR. Local
  commits on `cursor/migrations-from-empty-efd9` on top of pushed
  head `b51a824`, not pushed: the coordinator pushes. `0013` changed
  (the leftover check); `0002` to `0012` are unchanged.
- QA round 4 result, recorded here: 64 mutants, 42 killed, every
  round-3 real-gap survivor killed. The PostgreSQL job was red (runs
  48325773798 and 48329131706): one failure,
  `test_0013_converts_float_amounts_on_postgresql` got
  `1.00000003` for the `1.000000025` tie row and expected
  `1.00000002`; 286 passed.
- Cause: `b220fc6` added the tie row to the shared `EXACT` table,
  which the PostgreSQL test imports. PostgreSQL `ROUND` on `numeric`
  rounds a tie away from zero, as the 0013 docstring says; SQLite and
  the application round half-even. Fix: `SHARED_EXACT` holds the rows
  both databases agree on, and each test adds the tie row with its
  own expectation (`TIE_HALF_EVEN`, `TIE_AWAY_FROM_ZERO`). The
  PostgreSQL test pins `1.00000003` as the documented difference.
  The other PostgreSQL tests that import shared tables
  (`LEGACY_*`, the fund AUM `_EXACT` and `_SHORT_REPR`, and others)
  passed in that run, so none holds a SQLite-only expectation.
- L1h and L1i: the downgrade test has an `sNaN` cell
  (`float(Decimal("sNaN"))` raises `ValueError`) and a second row of
  bad cells, so the test fails if the clearing loop stops after the
  first row. A missed cell in row 2 would be cast to 0.0, not NULL.
- N1h: at 0012, `financial_metrics` renamed to
  `_alembic_tmp_financial_metrics` makes the upgrade raise
  `LeftoverBatchCopyError` with the version, tables and rows
  unchanged.
- M1c: `"1000000000000000000.0000000001"` (29 significant digits) is
  422 on create and on update. Rounding it to 8 places first would
  give exactly 1e18, which the cap allows, so the test pins that the
  cap compares the unrounded value.
- Leftover name case: SQLite table names are case-insensitive, so an
  uppercase `_ALEMBIC_TMP_FINANCIAL_METRICS` still blocked the batch
  copy and surfaced as a raw `OperationalError`. The `sqlite_master`
  query compares `lower(name)`, and the message names the table as
  stored. `lower()` folds ASCII only, which is all the fixed name
  needs.
- Verification (macOS, no `.env`, `DATABASE_URL` unset, no `demo/`
  in the worktree, the CI SQLite command): 3203 passed, 2 failed (the
  known #122 tests in `tests/test_price_bar_migration.py`), 287
  deselected, coverage 96.70%. black, isort, and flake8 clean on the
  5 changed Python files.
  `pytest -m integration --collect-only -q tests/integration`
  collects 287 tests. PostgreSQL was not run (no server on this Mac);
  CI runs it.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 15:56 to 16:01 CET on 2026-12-09.

## 2026-12-09 - Security round 1 and QA round 3 fixes on the empty-database migrations (Refs #8, Refs #10)

- Scope: the security review (M1, L1, L2, N1 to N4) and QA round 3
  test gaps on PR #177 head `800f11a`. Przemek approved fixing all of
  it in this PR. Eight local commits on
  `cursor/migrations-from-empty-efd9`, not pushed: the coordinator
  pushes. Revisions `0002` to `0012` are unchanged; `0013` changed.
- Round 3 QA result on `800f11a`, recorded here: 3129 passed, 91
  mutants with 66 killed, and the `AumAmount` refactor checked
  equivalent with 42,204 checks and 0 mismatches. The coordinator
  verified `/ui` in Chrome on 2026-12-09: a decimal revenue saved
  exactly and the edit form prefill was exact.
- M1: `abs()` on a `Decimal` with an exponent above Emax raises
  `decimal.Overflow`, an `ArithmeticError` that Pydantic does not
  turn into a validation error, so `"1e999999999"`, `"-1E+425000000"`
  and a long digit string were HTTP 500. The cap check uses
  `copy_abs()`, which only flips the sign and never rounds, and an
  `ArithmeticError` in the check or the quantize step becomes the cap
  `ValueError` (422). `quantize_amount`, `MoneyAmount` and 0013's
  legacy reader catch `ArithmeticError` and use `copy_abs()`. Checked
  and left alone: the AUM validator only compares (comparisons do not
  round), the price `abs()` calls run on an already quantized value,
  and the UI AUM and TER parsers already catch it. A form field above
  1024 KB is refused by Starlette with HTTP 400 before the form is
  read, so the `/ui` tests use one million digits; a test pins that
  the 2,000,000-digit post is 400 with nothing written.
- N3: the `/ui` metrics form shows `error.amount_range` ("Podaj
  kwotę od -1e18 do 1e18 albo zostaw pole puste." / "Enter an amount
  from -1e18 to 1e18, or leave the field empty.") when the model
  message names the cap. The API message already named it.
  `1e309` and a 5,000-digit amount moved from the finite-number test
  to a cap test. `DATABASE_SETUP.md` says the columns hold up to 1e20
  and the API and form accept 1e18.
- N4: `_amount_in` refuses `_` in a string, as the TER and AUM form
  parsers do. The AUM API (`FundAttributesCreate`) then still
  accepted `"1_000"`; `b704167` made it refuse that (422) and
  `b51a824` did the same for the repository path.
- N2: `MoneyAmount.process_result_value` returns `Decimal(0)` for a
  value that quantizes to zero, so a cell such as `-0.00000000` is
  not shown as `-0`.
- L2: SQLite adoption requires the autoincrement id to be declared
  `INTEGER` (`PRAGMA table_info`) with no primary-key index of origin
  `pk` (`PRAGMA index_list`). The index check also refuses
  `WITHOUT ROWID` and a column-level `PRIMARY KEY DESC`, which are not
  rowid aliases either. PostgreSQL adoption requires an identity, or a
  default equal to `nextval('<seq>'::regclass)` where `<seq>` is
  `pg_get_serial_sequence(table, 'id')::regclass::text`. Reading
  Alembic's `autogen_column_reflect` showed why: it drops a `nextval`
  default when the sequence is owned by any column with the same
  name, so `companies_id_seq` on `watchlist_items.id` passed the
  diff. Reading `alembic/ddl/impl.py`, an identity id is still
  refused by Alembic's identity comparison, because the models have
  none; that was not run on PostgreSQL.
- N1: 0013 checks `sqlite_master` for `_alembic_tmp_financial_metrics`
  before the upgrade and the downgrade and raises
  `LeftoverBatchCopyError` with a fixed message (no URL). The check
  runs before the column read, so it also covers a missing
  `financial_metrics`. A check in 0012 would have changed 0012, so
  the 0012 recovery step is in the `DATABASE_SETUP.md`
  troubleshooting section, with 0013's.
- L1: the 0013 docstring says the downgrade is lossy (nearest double)
  and that PostgreSQL `ROUND` rounds a tie away from zero while SQLite
  and the app round half-even. The SQLite downgrade now writes NULL
  for a cell that does not read as a finite double (`abc`, `NaN`,
  `1e400`), where the batch copy cast it to 0.0 or infinity.
- QA gaps 1 to 5: cap on PUT and on the `/ui` edit, half-even ties
  (`1.000000025` in the migration table, API `0.000000025`, the
  column bind), the `-1e-9` and float `1.000000015` binds, the AUM
  column limits, and the troubleshooting entries for
  `OversizedStatementAmountError`, `OversizedAumError`, the leftover
  copy, and `EmptyVersionTableError`. The fixed-guidance list now
  names the behind-head and empty-version cases.
- Verification (macOS, no `.env`, `DATABASE_URL` unset, no `demo/`
  in the worktree, the CI SQLite command): 3176 passed, 2 failed (the
  known #122 tests in `tests/test_price_bar_migration.py`), 287
  deselected, coverage 96.70%. black, isort, and flake8 clean on the
  13 changed Python files. `alembic heads`: `0013 (head)`. PostgreSQL
  was not run (no server on this Mac); the new integration test (an
  id default from another table's sequence, and from an unowned
  sequence) runs in CI.
- Security round 4 on `b704167` approved with nits: M1, L1, L2 and N1
  to N4 closed (`b704167` made the AUM API refuse `"1_000"`). N5: the
  read and migration paths were more lenient than the write path, so
  a stored `'1_000'`, `'١٢'` or `'\xa012'` read as a number and the
  0013 SQLite downgrade cast it to a float. `is_plain_decimal_text`
  in `app/models/money_amount.py` (ASCII, no `_`, no surrounding
  whitespace) now makes such a cell unreadable on read; 0013 holds a
  frozen copy of the same rule, so its upgrade refuses the row and
  its downgrade writes NULL. 0012 is unchanged. The write models keep
  their own checks: they still accept surrounding ASCII whitespace.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 15:17 to 15:36 CET, N5 about 15:40 to 15:55 CET, on
  2026-12-09.

## 2026-12-09 - Code review round 1 fixes and money as Numeric on the empty-database migrations (Refs #8, Refs #10)

- Scope: the code review of PR #177 head `3d486d2` (F1 to F5, two
  questions), Przemek's decisions on those questions, and QA's round-2
  test gaps. Przemek approved all of it for this PR. Local commits on
  `cursor/migrations-from-empty-efd9`, not pushed. One new Alembic
  revision, `0013`, and a new API contract for five financial-metrics
  fields. Revisions `0002` to `0012` are unchanged; `0001` changed
  only in its docstring.
- A, money precision (requirements open question 8, decided
  2026-12-09 by Przemek: Numeric). `revenue`, `net_income`,
  `total_assets`, `total_liabilities` and `total_equity` are
  `Numeric(28, 8)` on PostgreSQL and the 8-place text on SQLite.
  Ratios, margins, growth and multiples stay Float.
  - Size: eight places match prices and AUM. Twenty integer digits
    hold about 1e12 USD of revenue in a currency near 1e6 per USD
    (IRR), about 1e18, with room. `Numeric(24, 8)` stops at 1e16.
    28 digits is Python's default decimal context, so every stored
    value is exact without a custom context. The API cap is 1e18 in
    absolute value, below the column limit, as AUM caps 1e15 below
    1e16.
  - Reuse: the AUM column logic moved to `MoneyAmount`
    (`app/models/money_amount.py`). `AumAmount` and the new
    `StatementAmount` are subclasses; AUM behaviour and messages are
    unchanged. `PriceAmount` was left alone. `alembic/env.py` renders
    any `MoneyAmount` as `sa.Numeric(p, s)`.
  - Revision `0013` follows `0012`: `extra_float_digits` 3 and
    `ROUND((col::text)::numeric, 8)` on PostgreSQL; `repr` of the
    float, half-even, one batch rebuild and the canonical text on
    SQLite; NaN, infinity, unreadable text, and a rounded value of
    1e20 or more stop the upgrade with
    `OversizedStatementAmountError` before anything changes. A
    rounded zero is positive zero. Only money columns that exist are
    converted (the legacy test stub has none). Downgrade returns
    FLOAT and is the lossy direction. `0001` still creates FLOAT.
  - API: the five fields are JSON strings with 8 places, like AUM;
    input accepts a number or a numeric string. A boolean, non-ASCII
    digits and an amount above 1e18 in absolute value are 422.
    `-0` is stored as `0`. The read model drops an unreadable cell to
    null and does not apply the write cap.
  - Readers and writers checked: the repository create, update, and
    collected upsert (collectors write ratios only); the API
    serializer; `/ui` table (`_period_view` now keeps a Decimal) and
    the edit form (`_input_amount`); the legacy `init_db` sample rows
    (Decimal literals); `scripts/smoke_demo.py` (string compare);
    `scripts/seed_demo.py` and both fixtures (JSON numbers in, no
    change needed); scoring (reads ratios only). No code does
    arithmetic on these amounts, so no Decimal and float mix.
- B, F2: adoption compares each model table's primary key with
  `get_pk_constraint`, and on PostgreSQL requires a `nextval(...)`
  default or an identity on the autoincrement id. Reading
  `alembic/ddl/postgresql.py` (Alembic 1.12.1) confirmed that
  `compare_server_default` skips a SERIAL primary key. The docs no
  longer say primary keys are not compared.
- D1: `init_db()` defaults to `upgrade_versioned=False`;
  `setup_database.py` passes True. `python -m app.core.init_db` stops
  on a database behind head with the not-at-head message, which now
  names that command.
- D2: tables plus an `alembic_version` with no row stay at base.
  `--adopt-existing` raises `EmptyVersionTableError` with fixed text
  about the empty version table. Without the flag, the state is
  detected before anything runs: when the tables match the models,
  setup, startup, and the module raise `EmptyVersionTableError` with
  fixed guidance (back up, drop the empty table, adopt). Mapping the
  upgrade's own failure was not clean: an OperationalError covers
  unrelated failures, and Alembic's SQLite DDL is not transactional,
  so a failed upgrade could leave part of a revision applied. Tables
  that do not match (the pre-`0001` legacy path) still upgrade from
  base. The demo seed maps the error to its own message.
- C: F4 unticks the PostgreSQL-run and review item in the 2026-09-08
  plan (the CI job replaces the local run; the box stays open until
  the review) and drops `0011`. F5 rewrites the `0001` docstring
  lines. F3 is this work-state update.
- E: QA round-2 probes N20, N21, N42, N04, N32 and N31 are in the
  suite. The `trigger_body` case now puts its trigger on a table the
  models do not have, so only the body match can refuse it.
- Verification (macOS, no `.env`, `DATABASE_URL` and `SECRET_KEY`
  unset, the CI SQLite command): 3129 passed, 2 failed (the known
  #122 tests in `tests/test_price_bar_migration.py`), 285
  deselected, coverage 96.67%. black, isort, and flake8 clean on the
  44 changed Python files. `alembic heads`: `0013 (head)`. SQLite CLI
  round trip on a scratch file: `python setup_database.py`, `alembic
  downgrade 0012` (amount back to REAL), `alembic upgrade head` (exact
  text), `alembic downgrade base`, `alembic upgrade head`, setup again
  ("already at the Alembic head 0013"), `python -m app.core.init_db`.
  `scripts/smoke_demo.py` passed against uvicorn on 127.0.0.1 with a
  fresh SQLite file. PostgreSQL was not run: no server on this Mac;
  the new integration tests (0013 conversion and refusals, the API
  round trip, a missing primary key, an id without its sequence) run
  in CI. The `/ui` change was not driven in Chrome.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 14:09 to 14:55 CET on 2026-12-09.

## 2026-12-09 - QA and security fixes on the rebased empty-database migrations (Refs #8, Refs #10)

- Scope: the QA and Security findings on PR #177 head `dfc97dd`.
  Przemek approved fixing all of them in this PR. Local commits on
  `cursor/migrations-from-empty-efd9`, not pushed (the coordinator
  pushes after re-verification). No new Alembic revision and no
  change to `0001`; `0012` is the head.
- Owner question on issue #10 closed: on 2026-12-09 Przemek approved
  both scope changes. Adoption stamps head, not `0001` then upgrade.
  Startup stops on a versioned database behind head instead of
  upgrading it. The PostgreSQL CI job replaces the local
  `scripts/test_postgres.py` run log. The issue #10 body says so in
  "Scope changes".
- 1, `--adopt-existing` upgraded a versioned database behind head:
  setup kept the default `upgrade_versioned=True`. Decision: the flag
  only records existing tables, whatever `upgrade_versioned` says. A
  versioned database behind head raises `DatabaseNotAtHeadError` with
  `ADOPT_VERSIONED_MESSAGE`. An empty database is refused too
  (`SchemaMismatchError`, `NOTHING_TO_ADOPT_MESSAGE`), as recommended.
  A versioned database at head is left alone, so a repeat succeeds.
  The test that pinned the old empty-database upgrade is replaced.
- 1 and 6, progress lines: `prepare_database` and `init_db` take a
  `report` callable, and setup passes one. The line comes from the
  code that classified the database, right before the step: "The
  database has no tables. Running `alembic upgrade head`...",
  "Current revision 0008, head 0012. Running `alembic upgrade
  head`...", "already at the Alembic head", or the adoption check line
  and then "The tables match the models. Running `alembic stamp
  head`...". The ids printed are known script revisions. Startup
  passes nothing and stays quiet. No prompt.
- 2, test gap M01: startup on an unversioned matching file and a
  dry-run demo seed on a `create_all` demo file now have tests
  (from QA's probe). They fail on the "do not upgrade means adopt"
  mutant.
- 3: the `ThesisSchemaError` text now matches its only case, a file
  stamped past `0008` without `closed_at`: back up, `alembic stamp
  0007`, then `python setup_database.py`. An in-process test follows
  that advice to head.
- 4, M19: a revision row with no user tables raises
  `VersionWithoutTablesError` (fixed text, no URL, nothing changed),
  printed by setup and mapped to a `SeedError` in the demo seed. An
  empty `alembic_version` table with no other tables is still empty.
- 5: `uq_companies_ticker` is compared whole: the folded SQLite
  `CREATE UNIQUE INDEX` text, and the PostgreSQL `indexdef` with or
  without the schema prefix. Composite, partial, collated (SQLite) and
  INCLUDE (PostgreSQL) indexes are refused.
- 7: `_config` sets `prepend_sys_path` to an empty string, so
  `prepare_database` no longer puts the working directory at the front
  of `sys.path` on each call. The repository root was not used: it
  would still be prepended on every call.
- 8, decision: on SQLite, adoption refuses a trigger or view whose
  table or SQL names a compared table (whole-word match; a false match
  only refuses). A view on no compared table is accepted.
  `DATABASE_SETUP.md` says PostgreSQL triggers and views are not
  checked, collations are not compared, and PostgreSQL CHECKs are
  compared by name.
- 9, decision: `0001` is not changed. Naming the CHECK in the SQLite
  ADD COLUMN would fix the name only: SQLAlchemy reflects SQLite
  CHECKs one per line, and ADD COLUMN puts every later column on the
  same line, so the reflected SQL still differs. A fix needs a table
  rebuild in `0001`, which is the risky change. `DATABASE_SETUP.md` now
  limits the claim to a fresh build and describes the round trip. A
  test pins that the round-trip CHECK is unnamed and still enforced.
  The PR body sentence "A database built by this branch is the same
  schema as one `create_all` built and then stamped at head" needs
  the same narrowing.
- 10: the head is `0012` in the migrations docstring, the empty-upgrade
  test docstring, and `docs/HANDOFF.md`; a test checks the HANDOFF
  sentence against the script head.
- 11: the two column checks end their own read on a caller's
  connection and keep a transaction the caller opened. The migrations
  docstring says the adoption comparison and the stamp are two
  transactions on one connection.
- Verification: no `.env`, `DATABASE_URL` unset. macOS, the CI SQLite
  command: 3069 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 276 deselected, coverage
  96.55%. black, isort, and flake8 clean on the 15 changed Python
  files. `alembic heads`: `0012 (head)`. The PostgreSQL tests (new:
  the weaker `upper(ticker)` index cases) were not run locally; there
  is no server here, and CI runs them.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 12:09 to 12:31 CET on 2026-12-09.

## 2026-12-08 - Rebase the empty-database migrations onto the seed guard (Refs #8, Refs #10)

- Scope: rebase pull request #177 from `0c63be0` onto master
  `af300d7`, after Przemek merged #176, #175, and #167, and do the
  code review round 1 leftovers F4 (PR body) and F6 (setup output).
  Przemek asked for the rebase. No new Alembic revision; `0012` is the
  head.
- Conflicts: `setup_database.py` only in the first commit. The #175
  version is the base, with `--adopt-existing` and
  `init_db(adopt_existing=...)` added and the module docstring saying
  the command runs `alembic upgrade head`. `app/core/init_db.py` keeps
  `RECORD_SOURCE_DEMO` and drops `Base`. `tests/test_init_db.py` keeps
  the #175 seed tests and the no-`create_all` test. The setup docs and
  the journal and work state keep both sides.
- Fit commit: #175 told the owner to run `alembic stamp head` after
  `python setup_database.py`, because that built tables with
  `create_all`. Setup now records the revision, so the hand stamp is
  gone from `DATABASE_SETUP.md`, `README.md`, and
  `DOCKER_INVESTIGATION.md`, and the doc test checks that no setup
  block stamps by hand (it fails when the stamp line comes back). The
  `--seed` bash block this branch had added is removed, as the seed
  guard requires. The e2e seed-guard tests built unversioned files,
  which setup now refuses before it seeds; they build the schema with
  Alembic, abort the metrics insert with a trigger, and stamp head for
  the schema-error cases. README and `docs/api-demo.md` add `0012`
  (after 2026-12-08 12:04) to the stamp list.
- F6: setup printed "Creating database tables" and "tables created"
  while it migrates or adopts, and `init_db` printed the success line
  again. Setup now names the step; `init_db` prints "Database schema
  is at the Alembic head." The four migration errors carry fixed text
  with no URL, so `printable_setup_errors` lists them. The new tests
  (output, adoption output, unversioned and mismatch messages) failed
  first.
- F4: the PR body describes startup, `0001`, the head `0012`, the
  #175 integration, an Undo section, and this test run.
- Known gap: the commits between the first one and the fit commit
  have the old seed-guard tests, which fail there. The head passes.
- Verification: no `.env`. macOS, the CI SQLite command: 3037 passed,
  2 failed (#122, as on master on this machine), 273 deselected,
  coverage 96.54%. black, isort, and flake8 clean on the changed
  Python files. `alembic heads`: `0012`. PostgreSQL runs in GitHub
  Actions.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 12:05 to 12:22 CET on 2026-12-08.

## 2026-12-04 - Code review round 1 fixes on the empty-database migrations (Refs #8, Refs #10)

- Scope: five commits on local `fix-177`, on top of the pushed PR #177
  head `b1532d7` (base master `9062f72`). Not rebased and not pushed
  in this session; the coordinator rebases after PRs #176 and #175
  merge. No new Alembic revision, but `0001`'s empty-database path
  changed (Przemek reviews `0001`). `setup_database.py` not edited.
  F1, F4, and F6 are left for the coordinator.
- F3: on an empty SQLite file `0001` created `companies`, then ran the
  ALTER that adds `instrument_type` with an unnamed CHECK. It
  reflected garbled, failed this branch's own CHECK comparison, and a
  batch rebuild dropped it. Decision: when `0001` creates `companies`
  itself, the table has `instrument_type` with a named, column-level
  `ck_companies_instrument_type`, `isin`, and `uq_companies_isin`, and
  the ALTER is skipped. Column-level, because a table-level CHECK
  stops SQLite's `DROP COLUMN` in the downgrade. A database that
  already has `companies` keeps the old ALTER (pre-existing
  behaviour).
- Security Low: SQLite reflects a CHECK out of a `--` comment in the
  stored `CREATE TABLE`. Adoption on SQLite now stops with a fixed
  `COMMENT_MESSAGE` (`SchemaMismatchError`) when a compared table or
  index has `--` or `/*` outside quoted text. The index part also
  covers the `upper(ticker)` check, which reads the stored
  `CREATE INDEX`.
- QA M19: a test pins that adoption accepts a CHECK that differs only
  in keyword case and spacing outside the quotes.
- F5: `CompanySchemaError` is reached only by a database stamped with
  `0001` or later without the columns. The message now says to stamp
  the revision its tables really have (`alembic stamp base` when none)
  and then run `python setup_database.py`; a test follows that advice
  to head.
- Reviewer question 2: README and `docs/api-demo.md` list the stamp
  revision by build date up to `0011`. Times come from the
  first-parent commit that added each revision file on
  `origin/master` (the method reproduces the existing 0005 to 0007
  times), plus the rule for a boundary or unknown date.
- F2: the #177 section of `docs/work-state.md` is one current
  snapshot.
- Verification: F3, the comment refusal, and F5 each had a test fail
  first. SQLite CI command (`python -m pytest -q -p no:cacheprovider
  -W error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-report=term-missing --cov-fail-under=80`,
  `DATABASE_URL` unset): 2747 passed, 2 failed (the known #122 tests
  in `tests/test_price_bar_migration.py`), 267 deselected, coverage
  96.88%. black, isort, and flake8 clean on the changed Python files.
  PostgreSQL not run locally (no server on this Mac); CI runs it.
- Model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: 09:24 to 09:35 CET (from `date`).

## 2026-12-04 - Round-2 QA and security fixes on the empty-database migrations (Refs #8, Refs #10)

- Scope: three commits on local `fix-177` after `10e261c`, for the
  round-2 QA and Security findings on PR #177. No rebase, no push, no
  new Alembic revision. `setup_database.py` is not edited. The
  `scripts.postgres_backup` references stay (PR #176 lands first).
- CHECK text: `_folded_sql` folded case and whitespace inside quoted
  literals, so a CHECK listing `'stock'` or `'ST OCK'` was adopted and
  then rejected `'STOCK'`. It now folds only outside single-quoted
  literals (a doubled quote stays inside the literal).
- Demo seed: a dry run (no `--apply`) migrated an older demo file, which
  went against the startup ruling. Decision: the seed passes
  `upgrade_versioned=apply`. A dry run on a file at `0008` stops with a
  fixed `SeedError` and leaves it at `0008`. `--apply`, and so
  `run_demo --keep`, still upgrades it, because the demo file is
  disposable demo data; a real database keeps the backup-then-setup
  step. `docs/RUN_DEMO.md` says both.
- Ahead of head: a database at a revision these scripts do not have got
  the behind-head advice, and `setup_database.py` then failed with
  "Can't locate revision". `_at_head` now raises
  `DatabaseAheadOfCodeError` on startup and on explicit setup, with a
  fixed message: switch to the newer code or restore a backup. The demo
  seed maps it to its own fixed message. `DATABASE_SETUP.md` explains
  it. The new messages have no URL, host, path, or SQL.
- Verification: each fix had its test fail first. SQLite CI command
  (`python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning
  --cov=app --cov=main --cov=scripts --cov-branch
  --cov-report=term-missing --cov-fail-under=80`, `DATABASE_URL` unset):
  2694 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 267 deselected, coverage
  97.12%. black, isort, and flake8 clean on the changed files.
  PostgreSQL not run locally (no server on this Mac); CI runs it.
- Model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: about 08:40 (start not read from the clock) to 08:55 CET.

## 2026-12-04 - QA and security fixes on the empty-database migrations (Refs #8, Refs #10)

- Scope: new commits on the PR #177 head `eaba23e`, for the QA and
  Security findings. No rebase and no push here; the coordinator
  rebases onto master. No new Alembic revision. `setup_database.py`
  is not edited: PR #175 rewrites it, and it keeps calling
  `init_db(adopt_existing=...)`, whose default still upgrades.
- Demo (Critical): `python -m scripts.run_demo` did not start, because
  `seed_sqlite_database` built the file with `create_all` and the
  startup `init_db` refused a file with no `alembic_version`. The seed
  now calls `prepare_database`, the Alembic path a real database
  takes. Decision: `create_all` plus adoption was not used, because it
  would keep a second schema path that only the demo exercises, and a
  later revision would then be checked against `create_all` output
  instead of the migrations. A demo file an older version built with
  `create_all` stops with a fixed `SeedError` that says to rebuild it
  without `--keep`. `docs/RUN_DEMO.md` says so.
- Adoption (Medium): `--adopt-existing` now turns on Alembic's
  `compare_server_default` and compares CHECK constraints itself, by
  name on both dialects and by folded SQL text on SQLite. PostgreSQL
  stores a rewritten CHECK (`IN (...)` comes back as
  `= ANY (ARRAY[...])`), so only names are compared there; the docs
  and refusal messages list exactly what is and is not compared
  (primary keys are not). An unnamed or extra CHECK is a mismatch.
  The `upper(ticker)` index check has tests for missing, raw-column,
  and non-unique indexes. PostgreSQL integration cases drop the CHECK,
  the ticker index, or a server default; they were not run locally.
- `script_location` is set to the absolute `alembic/` path, so
  `init_db()` works from any working directory.
- `prepare_database(connection)` raises `OpenTransactionError` when the
  connection already has a transaction open, instead of rolling back
  the caller's work. The PostgreSQL versioned-upgrade test now commits
  before it calls `init_db`.
- Messages and `CompanySchemaError` warn against a manual
  `alembic stamp head` and point at `--adopt-existing`.
- Startup ruling (coordinator; Przemek left it to the team): lifespan
  calls `init_db(upgrade_versioned=False)`. An empty database is built
  to head and a database at head starts without running Alembic. A
  versioned database behind head raises `DatabaseNotAtHeadError` with
  a fixed message: back up first (`python -m scripts.postgres_backup
  backup`, `docs/postgres-backup.md`, both from PR #176), then run
  `python setup_database.py`. Explicit setup and the demo seed still
  upgrade. `DATABASE_SETUP.md` has the steps. The backup command does
  not exist on this branch until #176 lands.
- The hardening plan no longer ticks the timezone, cascade, and
  rollback item.
- Verification: `python -m pytest -q -p no:cacheprovider -W
  error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-report=term-missing --cov-fail-under=80` with
  `DATABASE_URL` unset: 2685 passed, 3 failed, 267 deselected,
  coverage 97.11%. Two failures are the known #122 tests in
  `tests/test_price_bar_migration.py`. The third,
  `test_child_process_does_not_inherit_dotenv_database`, failed only
  because the manual demo run below had left `demo/` in the worktree;
  after removing it, `tests/test_run_demo.py` passed (42). Each
  behaviour fix had its test fail first. `python -m scripts.run_demo
  --port 8799` seeded the demo file, logged "Application startup
  complete", and `/ui` returned 200; it was then stopped. black,
  isort, and flake8 clean on the changed Python files. PostgreSQL was
  not run: no Docker or PostgreSQL on this Mac; CI runs it.
- AI model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: 08:08 to 08:22 CET on 2026-12-04.

## 2026-12-03 - Empty database built by alembic upgrade head (Refs #8, Refs #10)

- Scope: one branch from master `71ec7d5`. That tip had not moved.
  Refs #8. Refs #10. One pull request to master. No new Alembic
  revision file. `0001` still has `down_revision = None`, and `0011`
  is still the head, so a revision that revises `0011` still applies.
- `0001` creates `companies` and `financial_metrics` when those tables
  are missing, in the shape from before its own columns, then adds
  `instrument_type` and `isin` as before. A database that already has
  the tables takes only the ALTER. Later revisions are unchanged.
  `alembic upgrade head` on an empty SQLite file and on an empty
  PostgreSQL schema matches the models (`compare_metadata` is empty,
  and both ticker indexes are present). Downgrade to base and upgrade
  again keeps a company row and lands on STOCK.
- `init_db()` runs that upgrade. Lifespan still calls it with no
  arguments. A supplied engine is used, and `settings.DATABASE_URL`
  is not opened on that path. Tables with no `alembic_version` raise
  `UnversionedDatabaseError` and are not changed. `--adopt-existing`
  on `setup_database.py` stamps head only when the live schema matches
  the models, and the rows stay. A mismatch raises
  `SchemaMismatchError` and changes nothing. Stamping `0001` and
  upgrading was not used: a current `create_all` database is already
  at head, and replaying `0002` onward would rebuild tables.
- The `if args.seed` block in `setup_database.py` is unchanged.
  `seed_sample_data` still skips a database that already has a company.
  No ticker-cleanup migration: the seed tickers and `fixtures/demo-v1.json`
  already match `^[A-Z0-9._\-^=]{1,20}$` (the existing pattern test).
  `create_all` is gone from `app/`, `main.py`, and `setup_database.py`.
  It remains in test fixtures and `scripts/seed_demo.py`.
- Docs: `DATABASE_SETUP.md`, `README.md`, and `docs/ide-startup.md`
  describe upgrade head for an empty database and `--adopt-existing`
  for an unversioned one. `docs/api-demo.md` and `docs/HANDOFF.md`
  say the same. `docs/RUN_V1_LOCAL.md` was not created.
- Not done: the plan item for cleanup after a migration that fails
  halfway. Adoption and the unversioned refusal leave the database
  unchanged. A crash in the middle of `upgrade` is still Alembic's
  transaction rollback.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2669 passed,
  264 deselected, coverage 97.10%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  264 passed, 2669 deselected. The head comparison was then pointed at
  the script head instead of the literal `0011`, and the new SQLite
  and PostgreSQL tests were run again (23 passed, 6 deselected, then
  6 passed). No live market data. black, isort, and flake8 clean on
  the new modules and tests. `setup_database.py` still imports the app
  after `sys.path.append`, which flake8 reports as E402. Two unused
  imports that were already there (`Session` and `engine`) are gone.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 10:54 to 11:15 CET on 2026-12-03.

## 2026-12-08 - Rebase the fund AUM branch and code review round 2 (Refs #142)

- Scope: rebase pull request #167 from `e800238` onto master
  `7f4273a`, after Przemek merged #176 and #175, and fix the two
  Minor findings of code review round 2 (terminal only, on
  `e800238`). Przemek asked for both.
- Rebase: only the last commit conflicted, in
  `docs/development-journal.md` (both sides added entries at the
  top). Both are kept in date order. Outside the journal and work
  state, the change from the old head is exactly master's
  `9062f72..7f4273a`.
- F5: an amount from `9999999999999999.999999995` up to just below
  `1e16` passed the `>= AUM_LIMIT` check, rounded up to `1e16`, and
  got "aum exceeds Numeric(24, 8)". An amount just above `1e15`, such
  as `1000000000000000.000000004`, rounded down and was stored as
  `1e15`. The write model and `_aum_amount` now compare with
  `AUM_MAX` before rounding, and the check after rounding is gone.
  Every amount above the cap gets "aum must not be greater than
  1e15", as `docs/api-demo.md` says. The four new cases in the two
  cap tests failed before the fix.
- F6: the work-state section names the current base, the test run on
  this head, and round 2. The PR body's Verification paragraph is
  updated.
- Verification: no `.env`. macOS, the CI SQLite command: 2981 passed,
  2 failed (#122, as on master on this machine), 264 deselected,
  coverage 96.63%. black, isort, and flake8 clean on the changed
  Python files. `alembic heads`: `0012`. PostgreSQL runs in GitHub
  Actions.
- AI model: Claude Opus 5.5 (Claude Code); Code Reviewer subagent on
  the same model.
- Time: about 11:49 to 11:55 CET on 2026-12-08.

## 2026-12-08 - Rebase the seed guard onto master with #176 (Refs #171)

- Scope: rebase pull request #175
  (`cursor/block-seed-on-production-db-b891`) from `77b702c` onto
  master `38f03d2`, after Przemek merged #176. Przemek asked for the
  rebase.
- Conflicts: only `docs/development-journal.md` and
  `docs/work-state.md`. Both sides added entries at the top; both are
  kept, the #171 entries above the #170 ones. Outside those two files,
  the change from the old head to the new head is exactly the change
  from `9062f72` to `38f03d2`. The #176 work-state section is marked
  merged.
- Verification: see the work-state section for the test run on the
  rebased head. PostgreSQL runs in GitHub Actions.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 11:36 to 11:50 CET on 2026-12-08.

## 2026-12-04 - Seed-guard QA round 4 notes (Refs #171)

- Scope: one commit on pushed head `cadd0c6` (pull request #175).
  QA said ready with two Minors; Security approved with one docs nit.
- Changes: the stamp doc test now also covers the Manual Setup block
  (the one that starts the app with uvicorn); deleting that block's
  `alembic stamp head` now fails the test. `DATABASE_SETUP.md` says
  to stamp only the empty database this version just built.
  `docs/work-state.md` no longer says the fixes are unpushed.
- Verification: the stamp test passes, and fails with the Manual
  Setup stamp removed. CI SQLite command: 2770 passed, 2 failed
  (the known #122 float-boundary tests). black, isort, and flake8
  are clean on the test file.
- Follow-up after Code Reviewer round 2 (ready with fixes, F6
  Minor): the `printable_setup_errors` docstring now says other
  errors print the failure line and the class-name pointer, and
  `DOCKER_INVESTIGATION.md` adds the `alembic stamp head` step.
  Docs and a docstring only.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 09:10 to 09:25 CET on 2026-12-04.

## 2026-12-04 - Seed-guard code review round 1 (Refs #171)

- Scope: new commits on the local branch `fix-175` on top of the
  pushed head `fe95ece` (pull request #175, base master `9062f72`).
  No rebase and no push in this step. Refs #171. Refs #136. No
  Alembic revision and no new API contract.
- F1 (Critical, pre-existing, folded in): the three legacy sample
  companies got the column defaults `is_synthetic=False` and source
  `manual`, so made-up figures looked like the owner's own data. They
  now get `is_synthetic=True` and `RECORD_SOURCE_DEMO`; Apple's two
  metrics rows get source `demo` (`FinancialMetricsDB` has no
  `is_synthetic` column). A test checks the literal values.
- F2 (Important): `python setup_database.py` and startup build tables
  with `create_all`, which records no Alembic revision, so a later
  `alembic upgrade head` failed at `0001`. Every description of the
  v1.0 path (`DATABASE_SETUP.md` safe path, manual setup, local v1.0;
  `README.md`) now runs `alembic stamp head` right after the tables
  are created and before newer code is pulled, with the reason. A doc
  test pins the order. Checked on a scratch SQLite file: setup, then
  stamp, then upgrade gives `0011 (head)`. PR #177 is expected to
  replace this flow with Alembic-built databases later.
- F3: the work-state section now records base `9062f72`, head
  `fe95ece`, and the review passes as the next action.
- F4: `docs/ide-startup.md` step 2 ran `setup_database.py` in a shell
  without `DATABASE_URL`, which reached `.env` or the code default.
  The command is gone (startup creates the tables); the `--seed`
  warning stays and the text no longer calls the disposable
  database the real one.
- Question 1, accepted: a failure that is not a schema error now
  prints a second fixed line, `Error type: <ClassName>. See
  Troubleshooting in DATABASE_SETUP.md.` Only `type(exc).__name__`
  is used, because a class name comes from code while `str(exc)` can
  hold the URL and password. Schema errors keep their own guidance
  line instead. Troubleshooting explains the line and the wrong
  password case.
- Question 2, accepted: `--allow-sample-seed` without `--seed` is a
  usage error through `parser.error` (exit 2, nothing opened).
- F5 (PR body) and question 3 (closing #171 by hand) are for the
  coordinator and Przemek.
- Verification: no `.env`, `DATABASE_URL` unset. The CI SQLite
  command: 2770 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 258 deselected, coverage
  96.99%. black, isort, and flake8 clean on `setup_database.py`,
  `app/core/init_db.py`, `tests/test_init_db.py`, and
  `tests/test_setup_database_seed_guard.py`. PostgreSQL not run
  locally; it runs in CI. No live market data.
- AI model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: 08:56 to 09:04 CET on 2026-12-04.

## 2026-12-04 - Seed-guard QA round 2 (Refs #171)

- Scope: new commits on the local branch `fix-175` on top of
  `a45597d` (pull request #175). No rebase and no push in this
  step. Refs #171. No Alembic revision.
- QA Minor 1: the success prints ran after the seed commit but
  inside the broad `except Exception`. A stdout that failed there
  (QA: `BrokenPipeError` with output piped to `head -n 7`) made the
  command say "No sample rows were written" while AAPL, MSFT, and
  TSLA were stored. Decision: `seed_sample_data` returns True after
  its commit (False when it skips a database with a company) and no
  longer prints the success line. `setup_database.py` prints it and
  keeps a `seeded` flag; once it is set, any later error prints
  "Database setup failed after the sample rows were written. AAPL,
  MSFT, and TSLA are stored." Moving the prints out of the `try`
  was rejected: a print error would then end in a raw traceback.
- QA Minor 2: removing `db.rollback()` passed every test. Two
  same-session tests in `tests/test_init_db.py` now fail without it:
  a Python error after the companies flush (the session must hold no
  flushed company) and a database error from a trigger (the session
  must stay usable and empty). Checked by deleting the rollback.
- QA probes: adopted into the existing files without duplicates. The
  schema-error test checks the exact two stderr lines with and
  without `--seed`; the failed-seed test checks the exact stderr
  line; new tests pin a failure inside `open_database` and the
  printable error list.
- Verification: no `.env`, `DATABASE_URL` unset. The CI SQLite
  command: 2725 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 258 deselected, coverage
  97.22%. black, isort, and flake8 clean on the four changed Python
  files. PostgreSQL not run locally; it runs in CI. No live market
  data.
- AI model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: 08:24 to 08:32 CET on 2026-12-04.

## 2026-12-04 - Seed-guard QA and Security fixes (Refs #171)

- Scope: new commits on top of the reviewed head `3be7d3a` of pull
  request #175. No rebase and no push in this step. Refs #171. No
  Alembic revision. Sample ratios stay percents (Refs #136).
- QA Important 1: `seed_sample_data` committed the three companies
  and then inserted the metrics. A failed metrics insert (for
  example an older `financial_metrics` table that `create_all`
  keeps) left AAPL, MSFT, and TSLA stored while the command said no
  sample rows were written. Decision: make the seed atomic instead
  of softening the message. The companies are flushed, which
  assigns their IDs inside the same transaction, and one commit
  follows; a failure rolls back. This keeps the message true and
  changed only the seeder's transaction handling.
- QA Important 2 and 3: tests now pin that an empty `companies`
  table (after a tables-only run) is still seeded, and that the
  refusal for an unreadable or non-SQLite URL prints no part of the
  URL. Both kill the QA mutants M07 and M21. Other QA probes that pin
  real behaviour were added too; the probe that asserted the old
  partial seed was rewritten to assert that no rows remain.
- Security Low: `CompanySchemaError` and `ThesisSchemaError` were
  hidden behind the fixed failure line, so the owner lost the
  Alembic instruction. They are printed after that line now.
  `printable_setup_errors()` returns the tuple of such types, so a
  later type is added in one place. It is called only after
  `open_database()` succeeded: importing `app.core.init_db` builds
  the engine, and if that import had failed, importing it again in
  the error handler would raise a second time. Until then the tuple
  is empty, so nothing is printed except the fixed line.
- Docs: `DATABASE_SETUP.md` says that the override still creates
  missing tables and that a failed seed writes no rows. The #175
  section of `docs/work-state.md` keeps one test snapshot.
- Verification: no `.env`, `DATABASE_URL` unset. The CI SQLite
  command: 2718 passed, 2 failed, 258 deselected, coverage 97.22%.
  The 2 failures are the known #122 tests in
  `tests/test_price_bar_migration.py`. The seed-guard file is 61
  passed; `tests/test_init_db.py` is 15 passed. black, isort, and
  flake8 clean on `setup_database.py`, `app/core/init_db.py`, and
  both test files. PostgreSQL not run locally (no server on this
  Mac); it runs in CI. No live market data.
- AI model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: 08:07 to 08:12 CET on 2026-12-04.

## 2026-12-03 - Seed-guard review notes (Refs #171)

- Scope: a new commit on `cursor/block-seed-on-production-db-b891`,
  on top of `8314f598276cf7c7224b740b8f62b1c11a976b9d`. No rebase and
  no force-push. Refs #171. Refs #136. The companies-table rule is
  unchanged: a database that already has a company is still refused,
  and the seeder still skips that database when the override is set.
  No Alembic revision. Sample ratios stay percents.
- I1: `ArgumentParser` now sets `allow_abbrev=False`. `--seed --a`,
  `--seed --allow`, and `--seed --allow-s` are unknown arguments.
  Each exits 2, writes nothing, and does not import the engine.
  The full flag `--allow-sample-seed` still reaches the seeder.
- L3: the generic setup failure prints `Database setup failed. No
  sample rows were written.` on stderr. The driver text, the SQL,
  the host, and the URL are not printed. The exit status is 1.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2693
  passed, 258 deselected, coverage 97.22%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2693 deselected. No live market data. black, isort,
  and flake8 clean on `setup_database.py` and
  `tests/test_setup_database_seed_guard.py`. The seed-guard file
  is 35 passed.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 11:11 to 11:20 CET on 2026-12-03.

## 2026-12-03 - Keep setup_database.py --seed off a real database (Refs #171)

- Scope: one branch from master `71ec7d5`. That tip had not moved.
  Refs #171. No Alembic revision. Sample ratio values are unchanged
  (they stay percents; Refs #136). Models, collectors, and the score
  were not edited.
- `python setup_database.py --seed` now stops before it imports the
  database engine when `DATABASE_URL` is PostgreSQL. That includes
  the `postgres://` alias, a driver suffix such as
  `postgresql+psycopg2`, and the code default
  `postgresql://investment_ai@localhost:5432/investment_ai` when the
  variable is unset. Any other non-SQLite URL is refused too, and so
  is a URL that cannot be parsed. A SQLite file that already has a
  company is refused as well. The message goes to stderr, says why,
  says that no sample rows were written, and does not repeat the
  URL. The process exits with status 1.
- The engine import stays behind that check on purpose. Importing
  `app.core.database` builds the engine, and creating tables then
  connects. A refused `--seed` does neither.
- An empty SQLite file can still be seeded. `--allow-sample-seed`
  is the only override, and it is a command-line flag. An
  environment variable does not unlock the command, so a forgotten
  `.env` line cannot. With the flag, the existing seeder still
  skips a database that already has a company, so sample rows are
  not added beside real ones. A failure while checking for
  companies is also a refusal. The driver error is not printed,
  because it can contain the URL.
- Docs: `DATABASE_SETUP.md` now leads with the v1.0 path (create
  the database, create tables with no `--seed`, import real
  instruments). `README.md`, `docs/ide-startup.md`, and the demo
  and Docker notes say the same. Copy-paste shell blocks no longer
  run `--seed`.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2688
  passed, 258 deselected, coverage 97.22%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2688 deselected. No live market data. black, isort,
  and flake8 clean on `setup_database.py` and
  `tests/test_setup_database_seed_guard.py`. The new file is 30
  passed. One Starlette deprecation warning comes from
  `fastapi.testclient` and is not from this change.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 10:25 to 10:40 CET on 2026-12-03.

## 2026-12-04 - Code review round 1 on the backup command (Refs #170)

- Scope: four commits and this docs commit on top of `fix-176` at
  `a3bfd3c` (the pushed PR #176 head, base `9062f72`). Refs #170.
  No Alembic revision. Not rebased and not pushed by this agent.
- F2: the restore emptiness check runs psycopg2 inside this
  process, so libpq read `PGPORT`, `PGHOSTADDR`, `PGHOST`,
  `PGSERVICE`, and the rest from the shell, and a URL without a port
  left the port to libpq. `pg_restore` gets `--port=5432` and a
  cleaned environment, so the check could inspect another server.
  Ruling: the command ignores `PG*` variables everywhere. The engine
  URL now carries port 5432 when the URL has none, and
  `database_relations` runs inside a context manager that removes
  every `PG*` key from `os.environ` and puts it back afterwards. A
  context manager was chosen over deleting the keys in `main()` so a
  caller (or a test) gets its environment back. The new test fakes
  `psycopg2.connect`, sets the parent `PG*` variables (including
  `PGPORT=1` and `PGHOSTADDR=127.0.0.2`), and checks the host, port
  5432, database, role, an empty `PG*` environment at connect time,
  and that the variables are restored. It failed before the fix.
- F1: exit 1 is also returned before any tool runs (dump directory
  or file not creatable, restore target not openable). The codes
  stay; the module docstring and `docs/postgres-backup.md` now list
  every case behind exit 1 and exit 2. Two tests pin exit 1 for the
  directory and file cases.
- F3: the "Check the copy" commands use `psql -h -p -U -d` instead
  of `"$RESTORE_DATABASE_URL"`, which is empty when the URL lives in
  `.env` and puts the password in argv when exported.
- F4: the PR's work-state section is one current snapshot.
- QA Minor: the fuzz test compares each refusal with the fixed
  messages, built from example URLs without the fuzzed password,
  instead of checking for no `q` or `z`.
- F5 (PR body) left to the coordinator, as instructed.
- Verification: no `.env`, `DATABASE_URL` unset. The CI SQLite
  command: 2868 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 260 deselected, coverage
  96.85%, `scripts/postgres_backup.py` 94%. black, isort, and flake8
  clean on the changed Python files. PostgreSQL integration not run
  here (no PostgreSQL on this Mac); CI covers it.
- Follow-up after Code Reviewer round 2 (ready with fixes): the
  app-alignment paragraph names PGHOSTADDR and PGSERVICE too (F6),
  and the module docstring lists an unreadable dump file under
  exit 2 (F7). Docs and a docstring only.
- Follow-up (coordinator, QA round 5 Low): a test that the PG*
  variables come back after a check that succeeds. It fails when
  they are restored only on an exception.
- AI model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: about 09:05 to 09:16 CET on 2026-12-04.

## 2026-12-04 - Third review round on the backup URL (Refs #170)

- Scope: one code commit and this docs commit on top of `fix-176`
  at `0da270e` (already rebased onto `origin/master` `9062f72` and
  pushed). Refs #170. #170 stays open. No Alembic revision. Not
  rebased and not pushed by this agent.
- `make_url` reads the text before `@` as role and password only
  when the role has no `/`. `postgresql://me/x:pa?ss@127.0.0.1/db`
  or a `:///` typo left the username unset, so `pa` became part of
  the database name (`--dbname`, the default file name, "Restored
  into database ...") and `?sslmode=Leak9@host` put text into
  `PGSSLMODE`. The command now refuses a URL with an `@` and no
  parsed username, with fixed text that says to write `/` in the
  role as `%2F`. An empty role (`://:pw@host`) parses as `""` and
  still works. With one `@` read as the user part, everything
  between `://` and `@` is role or password, so no other field can
  carry that text.
- The port must be from 1 to 65535 (fixed message).
- New `tests/test_postgres_backup_url_shapes.py`: the QA shapes for
  backup (with and without `--output`) and restore; a fuzz test
  (seed 176, 3000 URLs, about 1580 accepted) that checks argv,
  environment values other than `PGPASSWORD`, the default file name,
  and refusal messages for any character typed only in the
  password; redaction of the typed spelling `p%40ss?w` and the
  encoded spelling `pa%3Fss`; and the port range. Each new test was
  run against a hand-made mutant (the new `@` rule removed,
  `secrets.append(typed)` removed, the `quote` entry removed) and
  fails on it. 40 seeds x 3000 URLs in a scratch run: none leaked.
- `docs/postgres-backup.md` states the `%2F`, `:///`, and port
  rules.
- Verification: no `.env`, `DATABASE_URL` unset. The CI SQLite
  command: 2864 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 260 deselected, coverage
  96.76%, `scripts/postgres_backup.py` 92%. The backup test files
  alone: 169 passed. black, isort, and flake8 clean on the changed
  Python files. PostgreSQL integration not run here (no Docker and
  no PostgreSQL on this Mac); CI covers it.
- AI model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: about 08:45 to 08:53 CET on 2026-12-04.

## 2026-12-04 - Second QA and security round on the backup URL (Refs #170)

- Scope: one code commit and this docs commit on top of local
  branch `fix-176` at `1743489`, after QA and Security reviewed that
  head. Refs #170. #170 stays open. No Alembic revision. Not rebased
  and not pushed by this agent.
- `make_url` ends the password at the first `@`. With a second
  unencoded `@` followed by `/`, the rest of the password became the
  database name (`postgresql://owner:abc@/Leak9@127.0.0.1/...`) or
  the host (`...abc@Leak9/ghi@127.0.0.1/x`) and reached `--dbname`,
  `--host`, the default dump file name, and messages. The command
  now refuses a URL with more than one `@` in its raw text, or an
  `@` in the host or the database name, with one fixed message. The
  raw count was chosen over field checks alone because a `?` after
  the split sends the fragment into a query key that `make_url`
  drops, leaving a host that looks normal. An encoded `%40` in the
  role or password still works; a raw `@` in the role is now
  refused (the old test that accepted it now uses `%40`).
- A control character (any non-printable character, such as NUL or
  a tab) in the role, password, host, or a query value is refused,
  so `subprocess` never raises "embedded null byte". A comma in the
  host is refused, because libpq reads it as a host list that the
  live-database check cannot compare.
- New tests in `tests/test_postgres_backup_url_fields.py`: both QA
  URLs and three more split shapes, for backup (with and without
  `--output`) and restore, check that nothing printed, no argv, and
  no environment value holds the fragment. They also pin
  case-insensitive redaction, `postgres:`/`POSTGRES://` and
  non-printable database names, and a header read that counts bytes
  from a 1 MB dump. The old header test, which only blocked
  `read_bytes`, is removed. Each of these tests was checked against
  a hand-made mutant of the code and fails on it.
- `docs/postgres-backup.md` states the `@`, control-character, and
  host-list rules.
- Verification: no `.env`, `DATABASE_URL` unset. The CI SQLite
  command: 2803 passed, 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 260 deselected, coverage
  96.97%, `scripts/postgres_backup.py` 92%. The backup test files
  alone: 147 passed. The 2765 recorded in the previous entry was
  wrong; QA counted 2769 on that head. black, isort, and flake8
  clean on the changed Python files. PostgreSQL integration not run
  here (no Docker and no PostgreSQL on this Mac); CI covers it.
- AI model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: about 08:25 to 08:32 CET on 2026-12-04.

## 2026-12-04 - QA and security fixes on the backup command (Refs #170)

- Scope: three new commits on top of PR #176 head `5be8e6e`, after
  the QA and Security reviews of that head. Refs #170. #170 stays
  open. No Alembic revision. No change to `tests.yml`. Not rebased
  and not pushed by this agent.
- The URL is parsed once, with SQLAlchemy `make_url`. The query
  allowlist, the client command, the client environment, the
  emptiness-check engine, and the redaction all come from that
  result. Before, `urlsplit` and a regex read the same URL
  differently, so `postgresql://owner:Q?Leak9@...` printed part of
  the password, and a `/`, space, or `:` in the password escaped
  redaction. Refusal messages are now fixed text, and redaction
  uses the parsed password, ignoring case.
- A database name with `=`, `#`, a space, or a `postgresql:` prefix
  is refused. `pg_dump`/`pg_restore` read such a `--dbname` as a
  connection string that overrides `--host` and `--port`. Refusing
  was chosen over `PGDATABASE` because it does not depend on how
  libpq expands environment defaults.
- An unencoded `@` in the password is refused (write `%40`).
  `postgres://` works for restore. `::` and short IPv4 forms such as
  `127.1` count as this machine. The restore header check reads five
  bytes. An empty query value is ignored, as `make_url` and the app
  ignore it, instead of refused.
- QA's 35 gap tests are in `tests/test_postgres_backup_behaviour.py`.
  The URL regressions are in `tests/test_postgres_backup_url_safety.py`.
  The duplicate existing-file test is removed.
- `docs/postgres-backup.md`: restore only your own dumps; use
  `pg_dump`/`pg_restore` 16.10 or later (CVE-2025-8714,
  CVE-2025-8715); the URL and database-name rules.
- Verification: no `.env`, `DATABASE_URL` unset. The CI SQLite
  command: 2765 passed (QA counted 2769 on this head; see the next
  entry), 2 failed (the known #122 tests in
  `tests/test_price_bar_migration.py`), 260 deselected, coverage
  96.94%, `scripts/postgres_backup.py` 92%. The backup test files
  alone: 113 passed. black, isort, and flake8 clean on the changed
  Python files. PostgreSQL integration not run here (no Docker and
  no PostgreSQL on this Mac); CI covers it.
- AI model: Claude Opus 5.5 (Claude Code), developer subagent.
- Time: about 08:05 to 08:17 CET on 2026-12-04.

## 2026-12-03 - Private dump file and client environment (Refs #170)

- Scope: one new commit on `cursor/postgres-backup-restore-c3ac`,
  after the security review of `123066b`. Refs #170. #170 stays
  open. No Alembic revision. No force-push and no rebase.
- The dump file is created with `os.open`
  (`O_CREAT|O_EXCL|O_WRONLY`, mode 0600) before `pg_dump` writes it.
  `O_EXCL` refuses an existing file. A `finally` block removes the
  file unless the dump succeeded, including when the command is
  interrupted.
- The client environment is an allowlist: `PATH`, `HOME`, `LANG`,
  `LC_*`, `TMPDIR`, and only the `PG*` variables the command sets
  from the URL. `PGSERVICEFILE`, `PGOPTIONS`, a parent `PGSSLMODE`,
  and `PGPASSFILE` are not passed on.
- `127.0.0.0/8`, `::1`, `localhost`, a Unix socket, and `0.0.0.0`
  count as this machine. The same database name and port on one of
  those is the live database.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2696
  passed, 260 deselected, coverage 96.80%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  260 passed, 2696 deselected. No live market data. black, isort,
  and flake8 clean on the changed Python files.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 11:00 to 11:10 CET on 2026-12-03.

## 2026-12-03 - Local PostgreSQL backup and restore (Refs #170)

- Scope: one branch from master `71ec7d5`. That tip had not moved.
  Refs #170. #170 stays open. No Alembic revision. No change to
  models, migrations, collectors, scoring, or the `/ui` pages.
- `scripts/postgres_backup.py` writes a custom-format dump
  (`pg_dump -Fc`) and restores it with `pg_restore` into another
  database. The password is read from `DATABASE_URL` (the
  environment, then `.env`) and passed as `PGPASSWORD`. It is not
  placed on the command line and it is not printed.
  `RESTORE_DATABASE_URL` may also live in `.env`. `--target-url`
  overrides it.
- The default dump path on macOS is
  `~/Library/Application Support/Investment-AI-Companion/backups/`
  with a UTC timestamp in the file name. The directory is mode
  `0700` and the file is mode `0600`. An existing file is left in
  place. A path inside the repository is refused. `*.dump` is in
  `.gitignore`.
- Restore refuses the database named by `DATABASE_URL`, including
  another loopback host, a different role, or the same name and
  port when one URL is local. A target that already has relations
  is refused unless `--allow-non-empty` is set. That flag does not
  drop objects. `pg_restore` runs in one transaction. A failed
  `pg_dump` removes a partial file. Exit 2 is a refusal. Exit 1 is
  a tool failure.
- Docs: `docs/postgres-backup.md` (macOS commands, a sample path,
  and a retention habit) and a short pointer in `README.md`.
  The sample path uses `~` and `$HOME`. Issue #173 can link to
  that page. This change does not add `docs/RUN_V1_LOCAL.md`.
- The PostgreSQL job installs `postgresql-client-16` so the
  integration test can run `pg_dump` and `pg_restore`. The test
  creates two databases beside `TEST_POSTGRES_DSN`, dumps one
  known row, restores it into the empty database, and checks the
  row. A second restore is refused and the row stays.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2691
  passed, 260 deselected, coverage 96.86%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  260 passed, 2691 deselected. No live market data. black, isort,
  and flake8 clean on the changed Python files.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 10:25 to 10:50 CET on 2026-12-03.

## 2026-12-04 - Rebase the fund AUM branch onto master again (Refs #142)

- Scope: rebase pull request #167 (`cursor/fund-aum-decimal-b33b`)
  from `3fb5cb2` onto master `9062f72`, which holds the #172 Yahoo
  import. Przemek asked for the rebase. #169 carries the old commits
  and is to be closed without a merge.
- Conflicts: only `docs/development-journal.md` and
  `docs/work-state.md`, in all seven commits. Both sides added entries
  at the top; both are kept, the newer #172 entries above the #142
  ones. Outside those two files, the change from the old head to the
  new head is exactly the change from `71ec7d5` to `9062f72`.
- Verification: no `.env`. macOS, the CI SQLite command on the
  rebased head: 2728 passed, 2 failed, 262 deselected, coverage
  96.75%. The two failures are the `tests/test_price_bar_migration.py`
  float-boundary tests (#122), the same as on master on this machine.
  `alembic heads`: `0012`. PostgreSQL runs in GitHub Actions.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 07:55 to 08:15 CET on 2026-12-04.

## 2026-12-02 - Import and refresh an instrument from Yahoo in /ui (Refs #172)

- Scope: one branch from master `71ec7d5`. Refs #172. Refs #54.
  No Alembic revision. Models, the database schema, collector
  routes, data collectors, scoring, and AI adapters were not edited.
  The pages call `fetch_company_data`, `fetch_financial_metrics`, and
  `refresh_prices` in process. They do not HTTP-call this app.
- What the pages do: `GET` and `POST /ui/import` take a ticker
  (strip, length, allowed characters, plus `clean_text`). A stock
  then gets TTM metrics, and every import refreshes five years of
  prices. The detail page has a refresh of the same three steps.
  The watchlist has a prices-only refresh. Polish is the default;
  English uses the same keys. The import form states Yahoo's
  personal-use terms. There is no schedule and no new provider.
- Errors before anything is stored: an invalid ticker is 422, no
  data is 404, and a provider failure, rate limit, or deadline is
  502, each re-rendering the form or the detail page. After the
  company row is stored, a later failure is a 303 to the detail
  page with `?notice=`. The watchlist refresh is always a 303,
  including a rate limit, which stops the rest of the list. A
  generic provider failure after the save says the save was
  partial (`yahoo.partial`), not the total-failure sentence. The
  HTTP routes still fold rate limit and deadline into `Data
  provider error`. The page tells them apart only when the
  exception text equals one of the guard's fixed sentences, not
  when it merely contains one. Any other text, including a
  provider body, is not stored or shown. A missing number stays
  missing.
- Provenance stays with the existing routes. A manual, demo, or
  fixture metrics row and fund-attribute row are left as stored.
  fetch-company still writes the company row as `manual` and does
  not copy the collector's synthetic flag. That was already the
  route. An ETC that Yahoo labels `EQUITY` is still created as
  `STOCK`; the form says to change the type. AUM is still entered
  by hand when the provider has no dated value.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2688
  passed, 258 deselected, coverage 96.80%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2688 deselected. No live market data. black, isort,
  and flake8 clean on the changed Python files. The new tests are
  `tests/test_ui_yahoo_import.py` (30 passed).
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 17:52 to 18:15 CET on 2026-12-02.

## 2026-12-03 - QA gaps on the Yahoo import (Refs #172)

- Scope: the same branch, follow-up commit `e8d2eb1`, no rebase.
  Still /ui only.
  QA of `aebaa76` had no blockers. The added tests lock equality
  for guard sentences, a metrics rate limit that skips prices, a
  watchlist rate limit that stops after the first row, the fund
  unavailable and fund-provider sentences, an ETC import that does
  not fetch stock metrics, the unexpected-exception path, and the
  HTMX list fragment carrying the notice. A provider failure after
  the company is stored uses `yahoo.partial`.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2695
  passed, 258 deselected, coverage 96.98%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`: 258 passed, 2695 deselected. No live market
  data. black, isort, and flake8 clean on the changed Python files.
  `tests/test_ui_yahoo_import.py`: 37 passed.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 10:42 to 11:20 CET on 2026-12-03.

## 2026-12-03 - QA delta on the Yahoo import (Refs #172)

- Scope: one follow-up commit after `e8d2eb1`, no rebase. Still /ui
  and tests. The ETC import already succeeded. The metrics route
  returns 400 for a non-stock before it calls the collector, so the
  earlier call-list assertion did not notice a widened type check.
  The test now requires `notice=imported` and no partial sentence.
  A price failure after stored metrics is `notice=partial`. An
  unknown `notice` query is dropped from the language-switch field
  and is not rendered.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2697
  passed, 258 deselected, coverage 96.98%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`: 258 passed, 2697 deselected. No live market
  data. black, isort, and flake8 clean on the changed Python files.
  `tests/test_ui_yahoo_import.py`: 39 passed.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 11:00 to 11:40 CET on 2026-12-03.

## 2026-12-03 - Percent-encoded notice (Refs #172)

- Test-only follow-up of `5d95032`: the unknown-notice test parses the PL and EN language-switch `next` values on the full page and the HTMX fragment, requires no `notice` param, rejects `%3Cscript%3E`, and keeps the other query params.

## 2026-12-02 - Code review round 1 on the fund AUM branch (Refs #142)

- Scope: `/review-pr 167` on `d5aa770` (CI green, SQLite and
  PostgreSQL). 1 Critical, 3 Minor. All four fixed.
- F1 (Critical, docs lie): `_cap_amounts` said it capped AUM, and
  `_fund_error_field` said the AUM cap error had an empty `loc`. The
  AUM cap is a field validator now. The model validator is renamed
  `_cap_ter`, and the form helper no longer guesses `aum` from the
  sentence.
- F2: a finite AUM of `1e20` or more answered "aum is not a finite
  decimal", because quantizing it to 8 places overflows the 28-digit
  context. The write model and the repository now check
  `>= AUM_LIMIT` before quantizing, so every amount above the cap,
  `1e16` included, gets "aum must not be greater than 1e15". The
  old "exceeds Numeric(24, 8)" branch after it could not run and is
  removed.
- F3: a test posts `"aum": true` and expects 422. Deleting the
  boolean check makes it fail.
- F4: the PR body now has an Undo section: downgrade to `0011`
  before reverting, or Alembic on master cannot find `0012`.
- Verification: the six cap tests failed first (the "finite"
  sentence). No `.env`. macOS, the CI SQLite command: 2689 passed,
  2 failed (#122, as on master), 262 deselected, coverage 96.97%.
  black, isort, and flake8 clean on the changed Python files.
- Open for Przemek: whether this closes #142 (the body says Refs),
  and whether `docs/api-demo.md` should mention that the score API
  prints AUM with 8 places.
- AI model: Claude Opus 5.5 (Claude Code); Code Reviewer subagent on
  the same model.
- Time: about 14:35 to 14:55 CET on 2026-12-02.

## 2026-12-02 - QA and Security notes on the fund AUM branch (Refs #142)

- Scope: QA and the Security Engineer reviewed pull request #167 at
  `174ef70` in parallel, as AGENTS.md "Team agents" orders. CI on
  that head was green (SQLite and PostgreSQL 16.15).
- Fixed:
  - QA I1: the `/ui` edit form printed `UnreadableAum()` as the
    amount when the stored cell was not a decimal. `_input_amount`
    now treats it as missing, like the API and the detail page.
  - Security Low 1: `AumAmount.process_result_value` checked that a
    stored value fits but returned it unrounded. A SQLite cell
    `1e-50000000` became a 50 MB edit form. It now returns the value
    rounded to 8 places.
  - QA M1: `Decimal` reads Arabic-Indic and full-width digits, so
    `"١٢٣"` was stored as 123. The float field before this change
    answered 422, and TER still does. The write model and the
    repository now refuse a non-ASCII string.
  - QA C1 (wording): the 0012 docstring and the work state said the
    SQLite check `aum >= 0` compares numbers. It compares text with
    `'0'`. A leading `-` is still refused.
  - QA M3: a test docstring named a PostgreSQL file that does not
    exist.
  - QA I2 to I4: `tests/test_fund_aum_edges.py` pins the `1e16`
    upgrade abort, half-even rounding of a ninth decimal, the exact
    text on the score section and the detail page
    (`1234567890123.4567`), zero as `0.00000000`, and each repository
    rejection on the seed path. QA showed these tests kill mutants
    that the existing tests let survive.
- Not changed: the `/score` value text for AUM is now
  `250000000.00000000` (it was `250000000.0`); the field was already
  a decimal string. An unreadable AUM is still shown as missing
  without a log line (Security Low 2, a server-phase concern).
- Verification: the four new behaviour tests failed first
  (`UnreadableAum()` in the form, a 50,004,294-character page, two
  201s). No `.env`. macOS, the CI SQLite command: 2682 passed,
  2 failed (#122, as on master), 262 deselected, coverage 96.88%.
  black, isort, and flake8 clean on the changed Python files.
  PostgreSQL runs in GitHub Actions.
- AI model: Claude Opus 5.5 (Claude Code); QA Engineer and Security
  Engineer subagents on the same model.
- Time: about 14:20 to 14:35 CET on 2026-12-02.

## 2026-12-02 - Rebase the fund AUM branch onto master (Refs #142)

- Scope: rebase pull request #167 (`cursor/fund-aum-decimal-b33b`)
  from `d328773` onto master `71ec7d5`, which holds the #164 score
  follow-ups. Przemek asked for the conflicts to be resolved. #169
  carries the same commits.
- Conflicts: only `docs/development-journal.md` and
  `docs/work-state.md`. Both sides added entries at the top; both are
  kept, the #142 entries above the #164 ones. `app/ui/score_view.py`
  and `docs/scoring.md` merged without a conflict. `git range-diff`
  shows no code change in the three commits. Alembic still has one
  head: `0012` revises `0011`.
- Verification: no `.env`. macOS, the CI SQLite command on the
  rebased head: 2663 passed, 2 failed, 262 deselected, coverage
  96.68%. The two failures are
  `tests/test_price_bar_migration.py` float-boundary tests (#122);
  they fail the same way on clean master `71ec7d5` on this machine.
  PostgreSQL is not installed locally; the GitHub Actions PostgreSQL
  job checks it.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 14:00 to 14:20 CET on 2026-12-02.

## 2026-12-01 - Legacy AUM floats that still fit (Refs #142)

- Scope: QA on pull request #167 at `a5b65e0`. A float that fits
  `Numeric(24, 8)` was rejected. `9999999999999998` is exact in
  float64. PostgreSQL `float8::numeric` and SQLite `CAST AS TEXT`
  both turn it into `1e16`.
- Change: PostgreSQL sets `extra_float_digits` to 3 and rounds
  `aum::text::numeric`. SQLite reads the float in Python and
  quantizes `repr`. The same preflight still stops NaN, infinity,
  and a value outside `Numeric(24, 8)`, and those tests name
  `OversizedAumError` with the version left at `0011`. The SQLite
  docstring now says ordering AUM text is lexical. A new write's
  raw SQLite cell is the 8-place text. NaN and infinity from the
  repository say `aum must be finite`.
- Verification: SQLite 3.45.1, the CI command, 2662 passed, 262
  deselected, coverage 96.68%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, 262 passed, 2662 deselected. The wide-float
  test and the finite-message test failed first.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 17:00 to 17:10 CET on 2026-12-01.

## 2026-12-01 - Fund AUM stored as Decimal (Refs #142)

- Scope: a fund's assets under management were a float. They are now
  a decimal from the column through the repository, the API, the
  collectors' integer inputs, and the `/ui` form and detail page.
  TER, volatility, and drawdown stay floats. The single `demo`
  label is unchanged. No live market data.
- Decision: `PriceAmount` is `Numeric(20, 8)`, which cannot hold
  `1e15`. AUM uses `Numeric(24, 8)`: sixteen digits before the
  point and eight after, the same JSON spelling as a price
  (`0.10000000`). SQLite stores that text. A float input is read
  with `Decimal(str(value))`, so `0.1` stays `0.1`.
- Migration: Alembic `0012`, `down_revision` `0011`, the only head.
  PostgreSQL alters the column with `ROUND(aum::numeric, 8)` and
  recreates `ck_fund_attributes_aum_gte_zero`. SQLite rebuilds
  `fund_attributes` in batch mode and rewrites each amount to the
  8-place string. Downgrade returns FLOAT. A value that does not
  fit stops the upgrade before rows change.
- Verification: SQLite 3.45.1, the CI command, 2658 passed, 260
  deselected, coverage 96.64%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, 260 passed, 2658 deselected. The new tests
  failed first (AUM was still a float, and revision `0012` did not
  exist).
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 16:15 to 16:40 CET on 2026-12-01.

## 2026-12-01 - Code review notes on the score follow-ups (Refs #164)

- Scope: a new branch from master `86b64d4` (pull request #165).
  That tip had not moved. Refs #164. #164 stays open. No Alembic
  revision. No change to scoring rules, weights, normalization, or
  the JSON response shape. Models, migrations, collectors, and AI
  adapters were not edited.
- M1: `score_view.build` takes `price_metrics` as a required
  keyword-only argument. `detail_page` already passed the page's
  metrics. The None path in `_fund_figures` stays, because the JSON
  route has no price block and still reads the bars there. The #165
  journal line that said build no longer reads bars when the caller
  omits them was wrong for an ETF or an ETC. It now says build
  stopped calling `price_metrics_for` itself, and that omitting the
  metrics still read the bars inside `load_score_inputs`.
- M2: `utc_today` lives in `app/instrument_score.py`.
  `compute_score` uses it when `on_date` is None. The copies in
  `score_view.py` and `api/scores.py` are gone. A direct test passes
  `on_date`. An HTTP test replaces this one `utc_today`.
- M3: the research-panel docstring says `ui.js` repeats a 404 only
  for an element that carries `data-plain-fallback` and is still in
  the page. The note add and the new-thesis post are not marked.
- Nits: a stock score no longer clears `price_metrics`. Its figures
  do not use them. The size sentence builds "1 {base} counts as
  1 {quote}" from `SIZE_CURRENCIES`, the same way it fills
  `{currencies}`. A test compares every JSON score field with
  `compute_score` for the same company and day.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2658 passed,
  258 deselected, coverage 97.22%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2658 deselected. No live market data. black, isort, and
  flake8 clean on the changed Python files.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 17:07 to 17:15 CET on 2026-12-01.

## 2026-12-01 - Score UI follow-ups from the #163 review (Refs #164)

- Scope: one branch from master `d328773`. That tip had not moved.
  Refs #164. Refs #163. No Alembic revision. No change to scoring
  rules, weights, normalization, or the JSON response shape. Models,
  the database schema, collectors, and AI adapters were not edited.
- M1: `score_view.build` stopped calling `price_metrics_for` itself.
  Omitting the metrics for an ETF or an ETC still read the bars
  inside `load_score_inputs`, and the page then had no price reason.
  The only production caller is `detail_page`, and it always passes
  the metrics `get_instrument` already computed. The research form
  reaches that page the same way. The test that called `build` with
  only the company row is removed. A stock still ignores price
  metrics, so its score still reads no bars.
- M2: both catalogs build the size sentence with `{currencies}`. The
  page fills it from `SIZE_CURRENCIES` (`EUR, USD` today). The clause
  "1 EUR counts as 1 USD" stays. That is the exchange-rate assumption,
  not the list of currencies the scale accepts.
- M3: `compute_score` in `app/instrument_score.py` loads the weight
  set and the stored figures, then calls `score_instrument`. The JSON
  route and the `/ui` page both call it. The route still answers 500
  when the weights cannot be read. The page still shows the rest of
  the instrument. The caller passes the score day, so the existing
  `utc_today` patches still decide freshness. A test checks the
  hand-worked stock total `56.25`.
- QA Low, included: an HTMX request for the research panel returned
  200 when the company was deleted during the request. The plain page
  already answered 404. HTMX now does too, before it renders the
  panel. A 404 is not swapped, so `ui.js` repeats the request without
  HTMX and the browser shows the instrument 404. The new test failed
  with status 200 before this check.
- Not in this change: #142 (AUM as Decimal), #152 (metrics form
  rounding), and #155 (metrics `source` on the JSON response). No
  open pull request for those was on master, and this branch does not
  edit their files.
- Verification: no `.env`. SQLite 3.45.1, the CI command, 2657 passed,
  258 deselected, coverage 97.22%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2657 deselected. No live market data. black, isort, and
  flake8 clean on the changed Python files.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 16:16 to 16:30 CET on 2026-12-01.

## 2026-12-01 - Rebase onto master and two review notes (Refs #154)

- Scope: rebase pull request #162 (`feat/154-three-year-prices`) onto
  master `3014e40`, and apply the two review notes. Przemek approved
  the rebase and the force-push on 2026-12-01 at 09:41 CET.
- Conflicts were only `docs/work-state.md` and
  `docs/development-journal.md`. Both sides stayed. The score-section
  entries stay above this branch's 2026-11-30 entry, which ends
  earlier that afternoon. Pull request #163 is recorded as merged at
  master `3014e40`. The #154 heading now says five years. The base,
  the parallel line, and the active agents match that master.
- Review notes: the refresh test requires `return_3y` start to be
  `2023-09-29` (Friday, the last session on or before Saturday
  2023-09-30, three years before the fake as-of date). `docs/api-demo.md`
  says five years is enough for an instrument with at least three
  years of history; a shorter listing stays `insufficient_history`.
- Verification: SQLite 3.45.1, the CI command, 2655 passed, 258
  deselected, coverage 97.21%. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`,
  258 passed, 2655 deselected. No live market data.
- AI model: Grok 4.7 (Cursor cloud agent).
- Time: about 09:42 to 09:55 CET on 2026-12-01.

## 2026-11-30 - Score section: code review round 3 (Refs #35)

- Scope: code review round 3 on PR #163 at `d1d70fa`: 0 Critical,
  0 Important, 2 Minor.
- F1: since round 1 the plain research page called `get_instrument`
  and passed its result on without a check, so a company deleted
  during the request raised `AttributeError` (500). It now answers the
  instrument 404, like the note and thesis routes for the same race. A
  test that deletes the row from a second session inside
  `build_panel` failed first.
- F2: the work state still named the round-1 reason text and an old
  count.
- Verification: full suite 2648 passed and the two #122 float tests;
  `app/ui/research_forms.py` at 100%; black and flake8 clean.
- AI model: Claude Opus 5.5.
- Time: about 15:10 to 15:17 CET on 2026-11-30 (commit `87904d6`).

## 2026-11-30 - Score section: code review round 2 (Refs #35)

- Scope: code review round 2 on PR #163 at `836a9a3`: 0 Critical,
  0 Important, 3 Minor.
- F1: the round-1 reason "wartość poza skalą" named the wrong rule. A
  P/E of 50 is past the end of its scale and scores 0; a P/E of -5 is
  refused because a multiple at or below 0 is not meaningful. The text
  is now "wartość, której ta skala nie ocenia" / "a value this scale
  does not score", shown only for a dated value, so an AUM without its
  date stays a bare "brak danych". `docs/scoring.md` lists the reason.
- F2: `detail_page(request, db, page, ...)` takes the whole
  `InstrumentPage`, so a caller cannot pass a view built without fund
  attributes again (the round-1 F1 bug). The `db.get` fallback is gone.
- F3: the PR body has current counts, the research page change, and an
  undo note. The English scope text quotes the type, like the Polish.
- Verification: two tests failed first (the renamed reason, the
  undated AUM); full suite 2646 passed and the two #122 float tests;
  black, isort, flake8 clean.
- AI model: Claude Opus 5.5.
- Time: about 14:55 to 15:05 CET on 2026-11-30 (commit `20bcd2c`);
  the QA follow-up test about 15:10.

## 2026-11-30 - Score section: code review round 1 (Refs #35)

- Scope: code review round 1 on PR #163 at `10655ac`, terminal only:
  0 Critical, 1 Important (pre-existing), 3 Minor, 3 questions.
- Fixes, each with a test that failed first:
  - F1: the plain (non-HTMX) research page built the page from
    `to_instrument(company)`, so an ETF lost its fund and price
    blocks while the score section showed TER and volatility. It now
    uses `get_instrument` and passes the row and price metrics on.
  - F2: the no-score hint now says no component with a weight above 0
    has usable data (a zero-weight component with data was shown below
    "no component has usable data").
  - F3: a stored value the scale rejects (P/E -5) names the reason
    "wartość poza skalą" / "value outside the scale".
  - F4: journal times now follow the commit times; one test count in
    the work state.
  - Questions: the type name is quoted ("typu „akcja”"), and the
    partial-coverage note is hidden when there is no total.
    `price_metrics_for` stays in `app/instrument_score.py`.
- Verification: full suite 2645 passed and the two #122 float tests;
  black, isort, flake8 clean.
- AI model: Claude Opus 5.5.
- Time: about 14:45 to 15:00 CET on 2026-11-30.

## 2026-11-30 - Score section: QA re-check gaps (Refs #35)

- Scope: QA and Security re-checked PR #163 at `5280240` and both
  approved. The main session (Claude Opus 5.5) closed QA's last gaps:
  a test that the research form page shows the same score as the
  detail page (deleting the router's company fallback hid it, and no
  test failed), the English "no data: no prices" reason, a test that a
  stock's score reads no price bars, and the removal of a check that
  could never change the result (`item.value is None`).
- Chrome check of the fix round on a scratch demo database: ratios in
  percent, the short-history reason on volatility and drawdown.
- Verification: each new test fails on its mutant (router fallback
  removed, stock reading bars, English text changed). Full suite:
  2642 passed and the two #122 float tests; black, isort, flake8 clean.
- AI model: Claude Opus 5.5.
- Time: about 14:25 to 14:40 CET on 2026-11-30 (commit `10655ac`).

## 2026-11-30 - Score section fix round after QA, Security, Chrome (Refs #35)

- Scope: the findings on PR #163 at `4547ab3`. New commits on
  `feat/35-score-ui`, no amend, no force-push.
- Chrome check: every ratio in the score table is now in the unit
  `docs/scoring.md` gives it. ROE, net margin and revenue growth are
  percents like volatility and drawdown ("10%"); debt-to-equity is a
  stored percent ("100%"); P/E, P/B and the current ratio stay plain.
  A missing price figure now names the price block's reason ("za
  krótka historia", "brak notowań") instead of a bare "brak danych".
- Security: the ETF/ETC page read the price bars and ran
  `metrics_from_bars` twice. `get_instrument` now returns an
  `InstrumentPage` (view, row, price metrics), the router passes the
  row and metrics into `score_view.build`, and `load_score_inputs`
  takes an optional `price_metrics`. With None (the JSON route) it
  reads the bars as before, through the new `price_metrics_for`. No
  scoring or API change. Decision: that keyword on the shared loader
  was the only way to avoid copying its fund and synthetic rules
  into the view.
- QA: sum lines under partial coverage, the JSON-equality test now
  also matches each figure's shown value (read back in the API unit),
  normalized score and share, mixed sources (weight 1 and 0), the
  demo ETC, the window text with the real length ("okno cen ma 797
  dni, więcej niż 458") on a gapped series, the partial line absent
  at 4 of 4, six more blocklist words. `build` lost its unused
  `today` parameter; the clock is still `utc_today`.
- Tests first: 10 tests failed before the change for the expected
  reasons; `tests/test_ui_score.py` now has 26 tests (with the
  parametrized cases). One more covers `build` without price metrics,
  the research-form path.
- Verification: the CI SQLite command (`python -m pytest -q -p
  no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main
  --cov=scripts --cov-branch --cov-report=term-missing
  --cov-fail-under=80`): 2640 passed, 2 failed (the known #122 float
  tests), coverage 97.21%. black, isort, flake8 clean on the changed
  Python files.
- AI model: Claude Opus 5.5 (Frontend Developer subagent).
- Time: about 14:05 to 14:22 CET on 2026-11-30 (commits `ed745d1`,
  `5280240`).

## 2026-11-30 - Instrument score on the /ui page (Refs #35)

- Scope: the UI part of #35 (S1). Przemek wanted to read an
  instrument's score on `/ui/instruments/{id}` instead of calling
  `GET /api/v1/instruments/{id}/score` in Swagger. A read-only
  section for STOCK, ETF, and ETC. Out of scope: the weights settings
  page, the compare view, sorting by score.
- Built: `app/ui/score_view.py` makes the same three calls as the JSON
  route (`ScoreWeightsRepository.load`, `load_score_inputs`,
  `score_instrument`) and reshapes the result for the template; no
  HTTP call and no arithmetic of its own. `partials/score_section.html`
  shows the total or "brak oceny", the coverage ("3 z 4 składników"),
  the weight-set version, the score date, the oldest input date, the
  sum of the contributions ("25,00 + 16,67 + 16,66 = 58,33"), and a
  table with one row per component (score, weight, share,
  contribution, source, date) and one row per figure (value, score or
  the reason it was not used, source, date, price window). A note
  under it lists the freshness windows, the EUR = USD assumption for
  funds, partial coverage, and the limits. `format_decimal` prints a
  score part with exactly its own digits. 43 new catalog keys in PL
  and EN. No model, schema, scoring, or API change.
- Decisions for Przemek to check:
  - A manual row's source shows as "wpis ręczny" / "entered by hand".
    The rest of the page hides the word `manual` and shows "no data";
    "no data" next to a stored figure would be wrong here.
  - The scale ends (which value gives 0 and which 100) are not on the
    page. They live in private specs in `app/scoring.py`; showing them
    needs a public accessor from the backend. The page points to
    `docs/scoring.md`.
  - An unreadable weight row leaves the page up with one sentence in
    the section; the JSON route answers 500 there.
  - The section sits right after the instrument facts, before the
    metric tables.
  - No advice words and no traffic-light colours; the scope line says
    that a score is for its own type only. No "not investment advice"
    notice (AGENTS.md, requirements section 12).
- Tests first (`tests/test_ui_score.py`, 17 tests, plus two formatter
  tests): the hand-worked 56.25, renormalized 58.33, custom weights
  65.00 with version 2 and the total redone from shares, no score,
  zero weight, stale figure, demo-v2 `DEMO_ETF_GPW` at 2 of 4 with
  the PLN reason, TER as a percent, English, the type scope line, an
  advice-word and traffic-light blocklist in PL and EN, page numbers
  equal to the JSON score, an unreadable weight row, and table labels.
  `test_missing_metrics_are_not_rendered_as_zero` now counts only
  metric-table cells, since the score table also has cells.
- Verification: full SQLite suite with `-W error::DeprecationWarning`
  and coverage (the CI command): see the work state for the counts.
  black, isort, flake8 clean on the changed Python files. Not checked
  in a browser by this agent (no browser here); the main session
  checks it in Chrome.
- AI model: Claude Opus 5.5 (Frontend Developer subagent).
- Time: about 13:10 to 14:10 CET on 2026-11-30.

## 2026-11-30 - Five years of prices for the three-year return (Refs #154)

- Scope: one price refresh fetches enough history for every price
  metric. Issue #154.
- Cause: the refresh used the collector default `period="1y"`. Each
  anchor in `app/price_metrics.py` is the last close on or before
  "as of minus N years", and a provider window of exactly N years
  starts just after that date. So `return_3y` was always missing, and
  `return_1y`, volatility, and drawdown were usually missing too (the
  2026-11-26 probe saw this on AAPL).
- Decision: `PRICE_HISTORY_PERIOD = "5y"` in `app/api/prices.py`.
  yfinance has no `3y` period; `5y` is the next one and leaves the
  margin. A first Yahoo refresh now stores about 1,260 bars per
  instrument instead of about 250.
- Verification:
  - Two tests failed first: every price metric is a number after one
    fake refresh (a stock, an ETF, an ETC), and a refreshed ETF scores
    volatility and drawdown. Setting the period back to `1y` fails
    six tests (one checks that `5y` reaches yfinance).
  - `tests/test_run_demo.py` pinned 252 refreshed fake bars; now
    1,260.
  - Full suite on the head after code review round 1: 2616 passed and
    the 3 known local failures; coverage 97%.
  - Code review round 1 on `ec5060c`: F1 Important, the fund-score test
    read the real date (`utc_today`) and would fail from 2027-01-01,
    when the fake's 2026-09-30 bars pass the 92-day freshness limit; it
    now freezes the score date, and a run with 2027-01-01 fails, which
    shows the freeze is used. F2 to F4: counts now name the head, the
    metrics test stores a real STOCK, ETF, and ETC, and the score
    status is asserted. black, isort, flake8 clean on the changed files.
  - Live (real Yahoo, temporary database): SPY, VWCE.DE, AAPL, and
    PKN.WA stored 1,252 to 1,273 bars; all four metrics computed;
    VWCE.DE gets its first fund score (volatility and drawdown).
- AI model: Claude Opus 5.5.
- Time: about 13:20 to 14:00 CET on 2026-11-30.

## 2026-11-27 - Yahoo instrument type and fund attributes (Refs #153)

- Scope: an ETF fetched from Yahoo is stored as `ETF` with its fund
  attributes, so it gets the fund score. Issue #153. Design
  `docs/superpowers/specs/2026-11-27-yahoo-fund-type-design.md`.
- Probe first (manual, real Yahoo, not a test): `quoteType` is `ETF`
  for VWCE.DE, IWDA.AS, EUNL.DE, SPY, and ETFBW20TR.WA, and `EQUITY`
  for the ETCs 4GLD.DE, PHAU.L, and SGLN.L, with no field that tells
  an ETC from a share. `netExpenseRatio` is a percent. Yahoo has no
  distribution policy, domicile, replication, or underlying.
- Decisions (Claude's calls, in the design): an ETC is set by hand and
  a refresh never changes a stored `ETF` or `ETC`; a refresh may turn
  a stored `STOCK` into a fund type (superseded in review round 1: a
  refresh never changes the type); AUM is stored only with
  `financialCurrency` (superseded in review round 1: Yahoo gives no
  AUM); the retrieval date is `as_of`; provider
  facts pass through `FundAttributesCreate` like a person's input; a
  fund-fact failure after the company is saved answers 200 with
  `fund_attributes: "unavailable"` (review round 1 added
  `provider_error` for a provider failure).
- Not done: refusing a fund in `fetch-financial-metrics` from the
  provider's own `quoteType` (a new instrument takes its type from
  Yahoo; an instrument stored as `STOCK` before is fixed on the form);
  other quote types still become `STOCK`.
- Verification:
  - Each behavior had a failing test first (Yahoo mapping, fake type,
    repository upsert, API).
  - Five mutants (ETC demoted on refresh, manual row overwritten, TER
    left as a percent, AUM kept without a currency, empty snapshot
    stored) were each killed, then reverted.
  - Full suite with `-W error::DeprecationWarning` and coverage: see
    the work state for the counts. black, isort, flake8 clean on the
    changed files.
  - Live: `fetch-company` with `DATA_COLLECTOR=yahoo` on a temporary
    SQLite database for VWCE.DE, SPY, IWDA.AS, ETFBW20TR.WA, 4GLD.DE,
    and AAPL (results in the work state). SPY's fund score: 95.28.
- Review of `5f54049`, in the order of the AGENTS.md "Team agents"
  section: QA and Security in parallel (general agents reading the new
  role files, since Claude Code loads new agents only after a restart).
  Security: approve with nits; a `GBp` AUM would show the fund 100
  times too small (fixed), the docstring (fixed), the owner-chosen
  `STOCK` (accepted), the non-atomic check (#161). QA: request
  changes, test gaps only; all seven gaps got tests, and every
  surviving mutant QA named, plus a missing-rollback mutant, is now
  killed. After the fixes: 2608 passed and the 3 known local failures.
- Code review round 1 on `676c354` (code-reviewer, terminal only):
  2 Critical, 3 Minor. F1: the instrument page showed "no data" as the
  source of a `yahoo_finance` row, because the view treated every
  non-synthetic row as manual; it now shows the stored source and
  hides only `manual`. F2: the AUM was dated by the fetch day, against
  the rule that an undated AUM is no data; Przemek chose not to store
  Yahoo's AUM at all, so `provenance.as_of` is None too and the `GBp`
  check is gone. F3: `provider_error` is its own status, and a row
  from another source answers `kept` without a provider call. F4: the
  two Yahoo calls per ETF are documented. F5: the PR body now has the
  command, current counts, and an undo note. Each fix had a failing
  test; four mutants of the new rules were killed (one survivor got a
  test for the fake collector refreshing its own row).
- The reviewer asked whether #54 should change, since it said
  `quoteType` never sets the type. The requirements doc (US4.1,
  section 7) and #26 said the same, and the first cut broke that rule:
  it typed on create and turned a stored `STOCK` into `ETF` on refresh.
  Przemek decided: the provider type is the starting value on create
  only, and a refresh never changes the type. The refresh change is
  removed, the requirements doc updated, and #26 and #54 have a
  comment.
- Live re-check: SPY scored 90.55 from cost alone, page source
  `yahoo_finance`. Full suite: 2607 passed, the 3 known local failures.
- QA re-check of `13d3c32`: approve; two tests added in `aacec20`
  (a demo or fixture row is kept without a provider call; another
  collector's row is kept through the conflict branch).
- Code review round 2 on `aacec20`: 1 Critical, 2 Minor. F6: the early
  read added for F3 left the row in the session, so `upsert_collected`
  saw the old `source` and a manual save made during the Yahoo call
  was overwritten under the `manual` label. `upsert_collected` now
  reloads the row with `populate_existing()`; a test that saves a
  manual TER from a second session inside the provider call failed
  first. F7: these notes and the work state. F8: the `kept` docstring.
  Full suite after the fix: 2611 passed, the 3 known local failures.
- AI model: Claude Opus 5.5; QA, Security, and code review on Opus 5.5.
- Time: about 17:05 to 18:50 CET on 2026-11-27.

## 2026-11-27 - Team agent subagents: review and index (Refs #143)

- Scope: Przemek asked to check that pull requests #146 to #150 make
  Claude Code subagents that match the Grok Bot team roles, and to
  file the next backend tasks. Docs and agent definitions only.
- Review of the five agent files against `AGENTS.md`, the code, and
  each other. Paths and facts in the files match `master` (for
  example `safe_next`, `EXTERNAL_LINK_REL`, the demo-seed HMAC, the
  CI PostgreSQL DSN). Three inconsistencies:
  - review order: #147 and #148 said Code Reviewer, then QA; #149
    said QA, Security, then Code Review; #146 pointed to a section
    that has no order. The Grok Bot team ran QA and Security, then
    Code Reviewer (journal 2026-10-08). The order now lives once in
    the new `AGENTS.md` "Team agents" section, and the agents point
    to it;
  - #148 and #149 carried the 80% usage stop, which `AGENTS.md`
    limits to the Grok bot (decision of 2026-11-26). Removed;
  - #146 and #147 required owner approval for `--force-with-lease`
    on an agent's own branch, which `AGENTS.md` allows. Aligned.
- Fix commits: `381a2f3` (#146), `21b1063` (#147), `000389b` (#148),
  `b6c7da7` (#149), pushed without force. #150 unchanged.
- This branch: the "Team agents" section and table in `AGENTS.md`,
  and `git mv` of the code-reviewer definition into
  `.claude/agents/code-reviewer/`. The `researcher` agent is not
  added: its Grok prompt is not in the repository.
- Verification: the Claude Code subagent docs confirm recursive
  discovery of `.claude/agents/`, the `effort` and `model` fields,
  and that subagents load `AGENTS.md`. `grep` found no code or test
  that reads the old code-reviewer path. Tests not run (docs only).
- Issues filed from the 2026-11-27 proposals: #153 ETF and ETC
  typing and fund attributes from Yahoo, #154 three years of daily
  prices for `return_3y`, #155 `source` on the `FinancialMetrics`
  response, #156 P/E rule when the latest quarter is a loss.
- AI model: Claude Opus 5.5.
- Time: about 16:00 to 17:00 CET on 2026-11-27.

## 2026-11-27 - Rebase of #131 and its review round 1 (Refs #34, Refs #28)

- Scope: at Przemek's request, rebase pull request #131 (the `/ui`
  fund-attribute forms, written by a Cursor agent) onto master after
  #144, #145, and #151, run `/review-pr 131`, and fix every finding.
- Rebase: onto `9e114a6`. Only this journal and `docs/work-state.md`
  conflicted; both sides were kept. An earlier rebase resolution had
  dropped the AI model, time, and next lines of the "Delete fund
  attributes" entry (#130), because the new entry ends with the same
  lines; they are restored. The four #131 entries now sit at their
  dates instead of the top.
- Review round 1 (code-reviewer, terminal only, on `4cabd87`):
  2 Critical, 3 Important, 2 Minor. Fixed, each code fix with a test
  that failed first:
  - F1: a blank `as_of` on edit was a 400 "not unique" page, because
    the repository refuses to clear `as_of` since #139. It is now 422
    "required" on the field, and the stored date stays.
  - F2 and F6: the TER bound is checked on the `Decimal` before the
    division. `1e1000002` was a 500 and is 422;
    `100.00000000000000001` was stored as 100% and is 422; `0_07`
    (Pydantic reads it as 7) is a number error; `-0` is stored as 0.
  - F3: the edit form printed AUM with 12 significant digits, so
    saving it rewrote a larger amount (1234567890123.45 became
    1234567890120.0). It now prints the shortest exact text.
  - F4 and F5: the work state and the PR body described the branch
    before the rebase; the lost journal lines above.
  - F7: one `except` for the three delete failures.
- Owner answers: AUM accepts one decimal comma like TER (done here,
  with tests); #142 covers the `/ui` form path too; a company's price
  source is never `manual`, it always comes from the network, so the
  missing "manual" source label on the fund block was not added.
- Verification:
  - `tests/test_ui_fund_forms.py`: the new tests failed before the
    fixes (500, 400, rounded AUM, rejected comma) and pass after.
  - Full suite with `-W error::DeprecationWarning`: 2525 passed and
    3 failed, the known local ones (two 0006 float tests, #122, and
    the `run_demo` `.env` test).
  - black, isort, and flake8 on the changed Python files: passed.
- Review round 2 (code-reviewer, terminal only, on `0a05c84`):
  0 Critical, 0 Important, 3 Minor; all seven round-1 findings fixed.
  Fixed, with tests that failed first:
  - F8: AUM had the gaps F6 closed for TER. `0_07` was stored as 7
    and `-0` as -0. AUM now goes through `aum_text`, which refuses
    `_` and turns zero into `0`.
  - The reviewer asked whether `250,000` should still be read as 250
    (one comma is a decimal mark since Przemek's answer). It is now
    refused as ambiguous: a comma after one to three digits and
    before exactly three. `1234,567` is still a decimal. Losing three
    zeros silently costs more than asking the user to retype.
  - F9: the time below was wrong.
  - F10: `fund_payload` lost its unused `update` argument and returns
    its own field errors, so the TER is parsed once.
- Issue #152 records the 12-digit rounding in the metrics edit form,
  the pre-existing twin of F3.
- AI model: Claude Opus 5.5 (Claude Code); the reviews on the
  `code-reviewer` agent.
- Full suite after round 2: 2531 passed and the same 3 local
  failures.
- Time: about 13:25 to 15:10 CET on 2026-11-27.

## 2026-11-27 - Real stock metrics from Yahoo, TTM snapshot (Refs #54, Refs #35)

- Scope: Przemek wants to use the app on real data. A real stock had
  a company row and prices but scored `0 of 4`, because
  `fetch-financial-metrics` was a placeholder. Design and plan are in
  `docs/superpowers/`. Przemek chose approach A (one TTM row from
  Yahoo `info`, statements history later) and subagent-driven
  execution.
- Decisions: Yahoo units stay (fractions, debt-to-equity in percent,
  the units `docs/scoring.md` uses). The row is dated by
  `mostRecentQuarter`; P/E, P/B, and EV/EBITDA use the price when the
  collector retrieved the snapshot, which `docs/api-demo.md` now says. A fund gets 400 because the fund score
  does not read these rows. A row from another source is never
  overwritten (409), compared case-insensitively on `ttm`. New record
  sources: `yahoo_finance` and `fake`. Pydantic validates the request
  and shapes the response; the Yahoo-to-column mapping is plain
  Python so one NaN becomes `None` instead of rejecting the snapshot.
- Process: three tasks, each by a fresh implementer with a task
  review (all approved, minors parked), then a whole-branch review
  on Opus: 1 Critical (`docs/ide-startup.md` still called the route
  a placeholder), 1 Important (source and price timing not visible),
  minors. One fix wave fixed the Critical, the docs part of the
  Important, a column-typo guard test, the `TTM` case, an
  `OverflowError` in the quarter date, and stale wording; a scoped
  re-review checked it.
- Verification:
  - Each behavior change had a failing test first (recorded in the
    task reports).
  - Full suite with `-W error::DeprecationWarning`, after the
    pull-request review fixes below: 2460 passed and 3 failed, the
    known local ones (two 0006 float tests, #122, and the `run_demo`
    `.env` test, which passes in a clean checkout).
  - black and isort clean; flake8 clean on the changed files.
  - Live probe against real Yahoo on a temporary copy with #144's
    fix (this branch alone still has the timeout bug): AAPL 54.68,
    PKN.WA 77.62, CDR.WA 46.82, all `4 of 4`; rows dated 2026-09-26
    and 2026-09-30, source `yahoo_finance`.
- Pull request #151, review round 1 (code-reviewer, terminal only, on
  `0ef88d7`): 1 Critical, docs that did not match the code. The API
  guide tied P/E and P/B to `updated_at`, but a repeat fetch within
  the key-metrics cache time reuses the snapshot, and EV/EBITDA also
  uses the price; the module docstring said one TTM row per company
  (it is per quarter); the work state had the old base commit and the
  pre-fix test count. 3 Minor: `10**400` in one ratio failed the
  whole fetch with 502 (now `None` for that field); the collected-row
  lookup used `.first()` without ORDER BY, so a collector `ttm` row
  plus a later manual `ttm ` row gave a database-dependent answer
  (now every match is checked and any foreign row is a conflict);
  the 404 and 400 details and the `updated_at` move were not asserted.
  The two code fixes have tests that failed first (502 and no
  conflict for `ttm `).
- Review round 2 (terminal only, on `f91f263`): 0 Critical,
  0 Important, 2 Minor, both fixed: this journal bullet sat inside the
  Verification list, and the 409 detail named the first foreign row of
  an unordered query (the lookup now orders by id).
- Follow-ups: a `source` field on the `FinancialMetrics` response; a
  concurrent duplicate fetch answers 502; a future quarter date is
  accepted; statements history; ETF typing and fund attributes.
- AI model: Claude Opus 5.5 controller; implementers and task
  reviewers on Sonnet, the Task 3 and whole-branch reviews on Opus.
- Time: about 07:50 to 08:50 CET on 2026-11-27; the pull-request
  review fixes about 09:50 to 10:25 CET.

## 2026-11-26 - Real Yahoo calls failed on a positional timeout (Refs #54)

- Scope: Przemek wants to use the app himself on real data as soon
  as possible, backend first (UI waits for a dedicated UI agent).
  Before choosing the next slice, a manual probe ran the API with
  `DATA_COLLECTOR=yahoo` against real Yahoo on a throwaway SQLite
  file outside the repository: AAPL, PKN.WA, VWCE.DE.
- Root cause: every `fetch-company` answered 502. The traceback
  showed `TypeError: YfData.get() got multiple values for argument
  'timeout'`. `_with_capped_timeout` (the per-request HTTP timeout
  cap) set `kwargs["timeout"]`, but yfinance 1.7
  `YfData.cache_get` calls `self.get(url, params, timeout)` by
  position. `yf.Ticker("AAPL").info` without the wrapper worked. The
  offline tests called the wrapped methods only with `timeout=`, so
  they could not see it. Every real company lookup failed this way.
- Fix: when the wrapped method names a `timeout` parameter, the
  wrapper binds the call with `inspect.signature(...).bind_partial`
  and replaces the bound timeout, so it is sent once. A method that
  takes the timeout only through `**kwargs` (`requests.Session.get`)
  keeps the keyword path.
- Test first: `test_a_positional_timeout_is_capped_and_not_sent_twice`
  failed on master with the production `TypeError`, and passes with
  the fix.
- Review round 1 (code-reviewer, terminal only, on `f13bb2c`):
  0 Critical, 0 Important, 2 Minor, both fixed. F1: the fake `get`
  was a plain method, so nothing covered the yfinance detail the fix
  relies on (`functools.wraps` in `log_indent_decorator`, which lets
  `inspect.signature` see `timeout`). The new test
  `test_the_real_yfinance_cache_get_chain_is_capped` borrows the real
  `YfData.get`, `post`, and `cache_get` and replaces only
  `_make_request`. It fails on the master collector with the
  production `TypeError`. A second test covers the fallback when the
  signature cannot be read. F2: the first docstring line now says the
  timeout argument is capped, not only the keyword. The reviewer's
  CI run in a clean checkout: 2423 passed, 2 failed (#122), so the
  `run_demo` failure below is specific to this checkout.
- Probe after the fix: all three instruments created, 251, 251, and
  253 daily bars stored. It also showed what still blocks real use:
  - `fetch-financial-metrics` is a placeholder, so each real stock
    scores `0 of 4` components;
  - VWCE.DE is stored as `STOCK` and gets no fund attributes;
  - the one-year price refresh leaves `return_3y` without history,
    and AAPL's `return_1y` too.
- Verification, from the repository root:
  - `env -u DATABASE_URL PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_yahoo_finance_collector.py -k positional`:
    1 failed before the fix, 1 passed after.
  - The CI command (`-W error::DeprecationWarning`, coverage at
    least 80): 2422 passed and 3 failed on local SQLite 3.54.1,
    coverage 97.38%. The failures fail on master the same way: the
    two 0006 float tests (#122) and the `run_demo` `.env` test (the
    ignored `demo/` folder in this checkout).
  - `black --check`, `isort --check-only`, and `flake8` on the two
    changed Python files: passed.
  - The probe needs the network, so it is not an automated test. It
    is not in the repository.
- AI model: Claude Opus 5.5 (Claude Code).
- Time: about 18:40 to 19:00 CET.

## 2026-11-23 - Fund-attribute AUM trio on PUT (Closes #139)

- Scope: at Przemek's request, delete the merged `#140` branch and
  fix #139. Branch `fix/fund-attributes-aum-partial-139`, from
  `origin/master` `8d8c4ca`, pull request #141.
- Before this: Przemek merged #140 on 2026-11-23 (`8d8c4ca`). Its
  tree equals the reviewed head `c889ebf` (`git rev-parse` of both
  trees: `45577254`). The branch was deleted locally and on GitHub
  (`git branch -d`, `git push origin --delete`). Missed step: the
  code-reviewer did not run again on `c889ebf` after that push, as
  AGENTS.md asks. The push held only the three Minor docs fixes.
- Root cause: `_check_aum` judged a partial update by the values it
  sent, and it skipped the clearing step on updates. Reproduced on
  master through the app (in-process ASGI, in-memory SQLite, a fund
  row with AUM 1250000000 EUR as of 2026-06-30):
  `{"aum_as_of": null}` and `{"aum_currency": null}` returned 200
  and kept the amount; `{"aum": null}` returned 200 and kept `EUR`
  and `2026-06-30`. The third case was not in #139.
- Fix: the keys decide. A currency or a date without `aum` is 400
  `aum currency and aum_as_of require aum`, and a null amount clears
  the other two on create and on update. The test commit comes
  first and fails 3 of 3 on master.
- Checked for the same mistake elsewhere: the company, metrics, note,
  and thesis updates have no fields that must change together. That
  check missed one in this same `update`, found in review round 2:
  `create` requires `as_of`, but `{"as_of": null}` returned 200 and
  stored a null snapshot date (then TER is `no_data` in the score).
  Now it is 400 `as_of is required`. Its test commit `1b6edfa` comes
  before the fix and failed with 200.
- Not done: stored rows with a broken trio are not repaired.
- Review round 1 (code-reviewer, terminal only, on `cf31648`):
  1 Critical. The `FundAttributesUpdate` docstring, which FastAPI
  shows as the PUT body description in `/docs`, and the
  `update` docstring said omitted fields stay as stored;
  `{"aum": null}` now clears two of them. Fixed in both docstrings
  and in `docs/api-demo.md`. Question answered: `update` has one
  caller, the PUT route (the seed calls only `create`), so the
  route test covers it and no separate repository test was added.
  Declined to judge, for Przemek: AUM is stored as `Float`; whether
  a fund size is a money amount under the `Decimal` path rule.
- Review round 2 (terminal only, on `81c066d`): 0 Critical,
  0 Important, 3 Minor ("except one" read as one field; the PUT
  route docstring, which `/docs` shows first, did not state the
  rule; the time and head of the checks below). All three fixed,
  together with the `as_of` question above.
- Review round 3 (terminal only, on `01c7117`, 2026-11-25):
  0 Critical, 0 Important, 2 Minor. F5: `docs/api-demo.md` read as
  if POST `{"as_of": null}` is 400; Pydantic rejects it first with
  422, so the sentence now speaks of `PUT` only. F6: the work state
  still listed the AUM question as open. Also "two" changed Python
  files below, where there are four. All fixed in docs only, no
  code change. The reviewer's CI run on `01c7117` matched the
  counts below.
- Decision: Przemek decided on 2026-11-25 that AUM is a money
  amount, so the `Decimal` path rule applies. The `Float` column is
  pre-existing and needs a migration, so it is issue #142, not part
  of this pull request.
- Verification, from the repository root:
  - `env -u DATABASE_URL PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider tests/test_fund_attributes_api.py -k together`:
    3 failed on `2f85bae`, 3 passed on the fix.
  - The CI command (`-W error::DeprecationWarning`, coverage at
    least 80), on the head after the `as_of` fix: 2426 passed and 2 failed on local SQLite 3.54.1, coverage
    97.40%. The two failures are the 0006 float tests from #122,
    which fail on master the same way.
  - `black --check`, `isort --check-only`, and `flake8` on the four
    changed Python files: passed.
- AI model: Claude Opus 5.5 (Claude Code). A read-only subagent
  assessed what the first release still needs; that answer went to
  Przemek in the chat, not into this repository.
- Time: about 17:55 to 18:24 CET on 2026-11-23; round 3 and its
  docs fixes on 2026-11-25, about 17:30 to 17:55 CET.

## 2026-11-20 - Merge of #135, issue #139, and the demo database (Refs #35)

- Scope: at Przemek's request, delete the unsubmitted review
  5971406643 on #135, open the follow-up issue, merge #135, and run
  the migration. The records are on `docs/record-pr-135-merge`, from
  `origin/master` `4ea0514`, pull request #140.
- Done:
  - Review 5971406643 (PENDING, on the pre-fix head `d041b1c`):
    `gh api -X DELETE repos/Waber/Investment-AI-Companion/pulls/135/reviews/5971406643`.
    #135 then had no review.
  - Issue #139: a partial fund-attribute update can clear
    `aum_as_of` or `aum_currency` and keep the AUM amount.
  - The agent ran the merge on Przemek's explicit instruction:
    `gh pr merge 135 --rebase --match-head-commit 3f3a40272604014b1e1d390c58b04e599036d75c`.
    Master `4ea0514` has the same tree (`git diff 3f3a402 4ea0514`
    is empty).
- Decision (agent's call, for Przemek to confirm): "run the
  migration" had no Alembic-managed database to run on. This machine
  has no `.env` and nothing on `localhost:5432`, so the default
  PostgreSQL database does not exist. The only database is
  `demo/investment_demo.db`, built by `create_all` on 2026-10-28,
  without `alembic_version`, `fund_attributes`, or `score_weights`.
  `alembic upgrade head` cannot run on it. So the demo file was
  copied and rebuilt the way `python -m scripts.run_demo` does by
  default, and its one hand-added row was put back. Revision `0011`
  was checked on a separate scratch database.
- Commands, from the repository root:
  - Demo rebuild, after `cp -p demo/investment_demo.db
    demo/investment_demo.db.bak-2026-11-20`:
    `env -u DATABASE_URL -u SECRET_KEY .venv/bin/python -c "from pathlib import Path; from scripts.run_demo import build_demo_plan, configure_demo_process, seed_demo_database; plan = build_demo_plan(Path.cwd()); configure_demo_process(plan); print(seed_demo_database(plan, reset=True))"`.
    It seeds without starting the server. The watchlist row went back
    with `sqlite3`: `INSERT INTO watchlist_items (company_id,
    added_at, label)` with the id of `DEMO_PL_TECH`,
    `2026-10-28 11:00:30.094048`, and NULL.
  - Score check: the same plan, then `demo_asgi_app(plan)` behind
    `httpx.ASGITransport` with base URL `http://127.0.0.1`.
    `GET /api/v1/instruments/{id}/score` for each of the 10 company
    ids, `GET /api/v1/score-weights/STOCK`, and `GET /ui`.
  - `0011` check, in a scratch directory `$T`:
    `git worktree add --detach $T/old ac23710`; export
    `DATABASE_URL=sqlite:///$T/migrate.db` and a random `SECRET_KEY`;
    in `$T/old`, `Base.metadata.create_all` with that URL and
    `alembic stamp head` (that is `0010` there); back in the
    repository, `alembic upgrade head`, `alembic downgrade -1`, and
    `alembic upgrade head`. Then `git worktree remove --force $T/old`.
- Results:
  - The rebuilt demo has `fund_attributes` (4 rows) and
    `score_weights` (empty), 10 synthetic companies, 20 metric rows,
    and 1777 prices. The watchlist row for `DEMO_PL_TECH` is back.
  - Every demo score is 200, and the coverage on 2026-11-20 matches
    the table in `docs/scoring.md` (`DEMO_ETF_GPW` 2 of 4,
    `DEMO_SG_EARLY` 3 of 4, `DEMO_PL_EMPTY` `no_score`). Every source
    is `demo` and `is_synthetic` is true. `GET /ui` is 200.
  - `0011`: `alembic_version` went `0010` to `0011` with
    `score_weights` created, back to `0010` with it dropped, and to
    `0011` again. On an empty database `alembic upgrade head` fails
    at `0001`, which expects `companies` from `create_all`. That is
    the existing design (`app/core/init_db.py`, issue #8).
- Review of #140 (code-reviewer, round 1, terminal only): 0 Critical,
  0 Important, 3 Minor: this entry had no commands or decision line;
  `docs/HANDOFF.md` was still dated 2026-10-30 with #104 unmerged
  and head `0007` (pre-existing); and it listed #139 under #35. All
  three are fixed in this pull request. `REVIEW.md` and the
  "Agents never merge" line in `docs/HANDOFF.md` were left as they
  are: changing the merge rule is Przemek's decision.
- AI model: Claude Opus 5.5 (Claude Code), with the code-reviewer
  subagent. Account usage could not be read in this session.
- Time: 2026-11-20, about 14:25 to 14:36 CET for the merge, the
  demo database, and this pull request; about 14:40 to 15:25 CET for
  its review and these fixes.

## 2026-11-19 - Instrument score review fixes, rounds 1 and 2 (Refs #35)

- Scope: fix the code-reviewer findings on PR #135. Przemek merged
  #138 and asked for the #135 review to be fixed. Branch
  `cursor/instrument-score-s1-90ae`, rebased onto `origin/master`
  `ac23710` (only this journal and `docs/work-state.md` conflicted;
  both sides kept, nothing else moved). Refs #35, Refs #136. No live
  market data. No `/ui` change. Migration `0011` did not change.
- Round 1 (review 5971406643 on `d041b1c`, still PENDING): 3 Critical,
  7 Important, 3 Minor. All fixed:
  - the demo mark: `is_synthetic` on the score and the source `demo`
    on every figure of a synthetic company or a synthetic fund row,
    also after an edit set the row to `manual`;
  - `docs/work-state.md`: four snapshots of this branch, the oldest
    with three rules the code no longer follows, are one section;
  - `ScoreWeightsSaveError` is raised outside the `except`, so it has
    no `__context__` with the driver text;
  - AUM is scored only in EUR or USD (`unsupported_currency`
    otherwise), and the input shows the currency;
  - totals and contributions use exact `Fraction` arithmetic, so an
    exact half-cent total rounds up and an equal tie gives the cent
    to the earlier component;
  - AUM is dated by `aum_as_of` only; a price window longer than 458
    days is `window_too_long`, and the input shows its `start`;
  - `save()` reads its version and weights before the commit;
  - PUT has an OpenAPI `requestBody` with one example per type,
    checks the type before it reads the body, and returns whole
    weights as JSON integers;
  - `period_type` is compared after `strip` and `casefold`;
  - tests for every mutant the review listed as surviving;
  - the PR body has an Undo section.
  Two of the three Minor findings dropped under the cap are fixed
  too: `-0.00` at the zero end of a reversed scale, and a
  Content-Length of thousands of digits (now 413, not 500). The
  third, `alembic upgrade 0010:0011 --sql`, is not: `0010` and the
  earlier revisions fail in offline mode the same way.
- Round 2 (a workflow on `20a55ae`: the code-reviewer agent, a
  34-mutant run, and five adversarial verifiers): all round-1
  findings confirmed fixed except the PR body, which was not edited
  yet. New:
  - Critical: a PUT that re-sent the weights it had loaded wrote only
    the version. SQLAlchemy skips an unchanged column, so after a
    concurrent PUT the new version kept the other caller's weights,
    and the answer reported them. This was in the PR from the start.
    Fix: `flag_modified(row, "weights")`. A thread probe with 1200
    saves per mode found 42 (repository) and 517 (route) answers
    with someone else's weights before the fix, and 0 after.
  - Important: no test told half up from half to even on the total
    (73.655 rounds the same both ways); a synthetic fund row on a
    real company had no test.
  - Minor: `insufficient_history` meant "too short" elsewhere and
    "too long" here (now `window_too_long`); the Swagger example was
    rejected; four survivors (start after as-of, the order of the
    date and currency checks, three attempts, the fund row flag);
    wording in the save error, the API docs, and this file.
  All fixed, each with a test that fails without it.
- Decision (agent's call, for Przemek to confirm): size is scored in
  EUR and USD only, with one euro treated as one dollar (about 2.5
  points at most from 2015 to 2025 rates). Other currencies wait for
  an FX source. `docs/scoring.md` says so.
- Open for Przemek: the FX question, a formula version and computed
  time on the response (US6.1), and keeping old weight versions.
- Not done: the follow-up issue for the `_check_aum` hole (a partial
  update `{"aum_as_of": null}` or `{"aum_currency": null}` keeps the
  amount; verified on the repository). The auto-mode classifier
  refused `gh issue create`, so Przemek opens it.
- Verification: CI command on SQLite 3.54.1, no `DATABASE_URL`:
  2421 passed, 3 failed, 258 deselected, coverage 97.40%. The 3
  failures are local only: the two 0006 float tests
  (SQLite 3.54.1) and the ignored `demo/` folder in this checkout.
  The three score suites: 127 passed; `app/scoring.py`,
  `app/instrument_score.py`, and the repository at 100% line and
  branch coverage. black, isort, and flake8
  passed on the changed Python files. PostgreSQL was not run
  locally; GitHub Actions runs it on the pushed head.
- AI model: Claude Opus 5.5 (Claude Code), with subagents for the
  review round. Account usage could not be read in this session.
- Time: about 16:38 to 17:30 CET on 2026-11-19.

## 2026-11-19 - Code Reviewer agent draft, the GitLab Duo way (Refs #102)

- Scope: a reusable review agent for every pull request, modeled on
  GitLab Duo Code Review. Branch `feat/code-reviewer-agent-102`, from
  `origin/master` `7402df2`. Refs #102. No application code, no
  Alembic revision, no live market data. Pull request #138, not
  merged.
- Decision (Przemek, option B): the review runs on demand in Claude
  Code, and `--post` leaves a PENDING GitHub review that only Przemek
  sees until he submits it. GitHub Actions automation stays out of
  scope, as #102 says (API key and cost decision).
- Duo mapping, from the Duo docs and GitLab's code: assign
  `@GitLabDuo` is `/review-pr <N>`; Duo's draft notes plus a summary
  note are a pending review; `.gitlab/duo/mr-review-instructions.yaml`
  is `.agents/review/instructions.toml` with the same three fields; a
  comment from a path rule starts with `Path rule '<name>':`; a
  follow-up round reads the last reviewed head from a hidden marker
  and does not repeat earlier points.
- Added:
  - `.claude/agents/code-reviewer.md`: read-only subagent, opus at
    xhigh effort. It follows `REVIEW.md` from the base branch and the
    path rules, proves each finding, and returns JSON plus a summary.
  - `.claude/skills/review-pr/SKILL.md`: gathers the PR, linked
    issues, comments, and earlier rounds into a bundle, checks out
    the head in a separate worktree, delegates, checks the evidence
    of every Critical and Important finding, and posts only with
    `--post`.
  - `scripts/pending_review.py`: report plus diff to the request
    body. No `event`, so the review stays PENDING. A finding on a
    line outside the diff goes into the summary, because GitHub
    refuses the whole request for one such comment.
  - `scripts/review_instructions.py` and
    `.agents/review/instructions.toml`: ten path rules (migrations,
    models, API, /ui, collectors, scores, tests, CI, docs,
    fixtures) and a glob matcher. TOML because Python 3.12 reads it
    without a new dependency. A test fails when a plain filter
    matches no tracked file.
  - AGENTS.md "Code Reviewer Agent", one line in REVIEW.md, and the
    #102 entry in docs/HANDOFF.md.
- Tests first. Both modules started from a failing import. A first
  mutation run left four parser mutants alive: within a hunk the
  commentable lines are always the header range, so only a line
  that looks like a file header (`+++ b/...`), a hunk with no count,
  or a short hunk tell a broken parser apart. Tests for those were
  added, and the dead `/dev/null` branch was removed. 12 of 12
  parser and payload mutants and 9 of 9 matcher mutants are killed.
- Acceptance (#102): a local throwaway branch
  `scratch/planted-defects-102` with a `float` price change, an
  inline `style`, `|safe` on the company name, and a new 30-day rule
  with no test. The reviewer reported all four (3 Critical,
  1 Important) plus a Minor for the missing test command. Its JSON
  built a payload with four inline comments and one summary item.
  The branch is local only.
- Run on PR #135 through the skill steps, without `--post`: 2
  Critical, 2 Important, 3 Minor. A separate multi-agent workflow
  (6 reviewers, one verifier per finding, mutation and migration
  checks) confirmed all 16 of its findings. The single reviewer
  found the top two Critical and two Important ones, and two new
  Minor ones. It missed the refresh race, the OpenAPI body, and the
  test gaps. The merged review is 3 Critical, 7 Important, 3 Minor.
  After Przemek's OK it was posted as PENDING review 5971406643 on
  `d041b1c`: 12 inline comments and the summary, no `event`.
- Verification on this branch, CI command, local SQLite 3.54.1, no
  `.env`: 2283 passed, 3 failed, 256 deselected, coverage 97.17%.
  Two failures are the known 0006 float tests. The third,
  `test_child_process_does_not_inherit_dotenv_database`, fails only
  because this checkout has an ignored `demo/investment_demo.db`; it
  passes in a copy without `demo/` (96 passed with the new tests).
  black, isort, and flake8 passed on the new Python files.
  PostgreSQL was not run.
- AI model: Claude Opus 5.5 (`claude-opus-5-5`) in Claude Code,
  xhigh effort. The PR #135 workflow ran 28 subagents. Account
  usage was not available in this session.
- Pushed and opened #138 after Przemek's OK. GitHub Actions run
  44485683800 passed both jobs on `735d04f`.
- Round 1 on #138, by the code-reviewer agent itself: 0 Critical,
  4 Important, 3 Minor. All fixed on the branch, tests first where
  code changed:
  - `pending_review` now prints "Also at:" for `other_locations`,
    keeps a suggestion outside the diff as plain code, and lists
    the earlier-finding statuses;
  - the skill fetches the base branch and copies `REVIEW.md` and
    `instructions.toml` from it, so a PR or the checkout's branch
    cannot change its own rules;
  - the agent's round rules follow `previous-review.md`, so a
    rebased round still does not repeat itself;
  - this entry and work-state now say what was pushed and posted;
  - the marker test is a literal;
  - the drift test checks each filter against `git ls-files`. The
    three score filters were removed until #135 lands;
  - `COVERAGE_FILE` keeps `.coverage` out of the worktree.
  From the questions: `--paths-from` keeps PR file names off the
  shell command line, and a PENDING draft blocks only `--post`.
  `gh pr view --comments` failed on GitHub's Projects (classic)
  GraphQL deprecation, so the skill reads comments through REST.
- Round 2 on #138 (`696a83b`, run 44488391248 green): the seven
  round-1 findings are fixed. New: 2 Important, 3 Minor, fixed on
  the branch, tests first:
  - every posted label carries the finding id, so a later round's
    "F3 (round 1): open" points at a real comment;
  - earlier rounds are read from the review body as well as the
    inline comments, and thread state from GraphQL `reviewThreads`,
    because REST review comments have no resolved field;
  - every line of a summary body is indented, so a second paragraph
    stays inside its list item;
  - the skill says Comment, because GitHub does not offer Request
    changes to a PR's author;
  - these verification numbers.
  From the questions: the matcher is copied from the base branch too
  and run as a lone file with `python -I` (a test pins that it needs
  only the standard library), and only a posted review counts as a
  round.
- Verification on the round-2 fixes, same CI command and machine:
  2291 passed, 3 failed (the same local-only three), 256 deselected,
  coverage 97.20%. The two new test files: 62 passed. black, isort,
  and flake8 pass. Mutants for the label id, the indentation, and an
  application import in the matcher are each killed.
- Time: about 08:00 to 09:50 CET on 2026-11-19, including the
  PR #135 review and two rounds on #138.
- Left over: a GitHub Actions trigger (follow-up issue if wanted),
  answering replies in a thread (Duo's "@GitLabDuo" in a thread), a
  CODEOWNERS entry for `.agents/review/` (Duo recommends protecting
  its instructions file), and a check that the head marker survives
  a real submit.

## 2026-11-18 - UI delete form for fund attributes (Refs #34, Refs #28)

- Scope: one normal commit on `f5e0964`. No rebase and no
  force-push. The branch stays based on `1db5931`. Master
  has since moved to `7402df2` (#134, tests and docs). That
  second rebase waits for the owner. Branch
  `cursor/ui-fund-attributes-forms-98e5`. Pull request #131.
  Refs #34 and Refs #28. Both issues stay open.
- `GET /ui/companies/{id}/fund-attributes/delete` reuses
  `confirm_delete.html`. GET does not delete. `POST` calls
  `FundAttributesRepository.delete` directly. The demo-seed
  header is not read. Success is 303 to the instrument page,
  or to `safe_next` when `next` was posted. `//evil`,
  `https://evil`, and `javascript:` become `/ui`.
- A stock, a bad id, an unknown id, and an ETF or ETC with
  no row are the HTML 404. A stock that still has a leftover
  row is 404 and the row stays. `FundAttributesDeleteError`,
  `IntegrityError`, and `ValueError` render the confirmation
  page again with 400. The session is rolled back. The page
  uses the catalog sentence and does not show driver text.
- The detail page shows "Usuń atrybuty" / "Delete attributes"
  only when an ETF or ETC has a row. A stock and an empty
  fund do not.
- The happy path removes the attribute row and keeps the
  company, its price bar, its note, and its thesis.
- Verification: no `.env`. `DATABASE_URL` was not a personal
  database. SQLite 3.45.1, the CI pytest command: 2282
  passed, 256 deselected, coverage 96.93%. PostgreSQL
  16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2282 deselected. black, isort, and flake8
  passed on the Python files this change touches. No live
  market-data calls. The HTML was checked through the test
  client. A desktop browser was not driven. One
  `StarletteDeprecationWarning` on the PostgreSQL job comes
  from importing Starlette's `TestClient`. It is not a
  `DeprecationWarning`, so `-W error::DeprecationWarning`
  still exits 0.
- AI model: Grok 4.7. This session did not read the usage
  meter.
- Time tracking (UTC): 2026-11-18, from 16:36.
- Next: GitHub Actions on this commit. Do not rebase onto
  `7402df2` until the owner agrees. Do not merge.

## 2026-11-18 - QA pass on the score head (Refs #35, Refs #136)

- Scope: the QA checklist on pull request #135 at `beee628`.
  New commits on `cursor/instrument-score-s1-90ae`. No rebase
  and no force-push. Refs #35. Refs #136. Does not finish
  either issue. The agent does not merge. No live market data.
- Tests first. A Content-Length of the character `²` passed
  `isdigit` and `int` raised `ValueError`. The route now
  accepts only ASCII digits, and that header is 413 with the
  same sentence as an oversized body. The body is not read.
  A body of exactly 16 KiB is still accepted. One more byte
  is 413. An instrument id that is not a number is 422.
- Mutants, each reverted after its test failed: dropping
  `scaleb(-2)`; skipping the leftover cents; `>` changed to
  `>=` on the declared length; removing the stream cap;
  reading the body before the Content-Length check; adding 1
  in Python; a missing score returned as `0.00`.
- `docs/demo-data.md` names `python -m scripts.run_demo`,
  which deletes the demo file and seeds it again. `--keep`
  does not.
- Verification: no `.env`. `DATABASE_URL` was not set for the
  pytest runs. SQLite 3.45.1, CI command: 2332 passed, 258
  deselected, coverage 97.32%. One warning, the known
  `StarletteDeprecationWarning` from importing `TestClient`.
  PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2332 deselected, the same warning. Alembic
  upgrade, `downgrade -1`, and upgrade again on SQLite and
  PostgreSQL dropped only `score_weights` and then recreated
  it. black, isort, and flake8 passed on the Python files
  this change touches. No live market-data calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-18, from 20:36 to 20:41.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-18 - Score cent strings and the body cap (Refs #35, Refs #136)

- Scope: the follow-up review of pull request #135, from
  `20facf5` to `37a3345`. New commits on
  `cursor/instrument-score-s1-90ae`. No rebase and no
  force-push. Refs #35. Refs #136. Does not finish either
  issue. The agent does not merge. No live market data.
- Tests first. Four equal components at 50 printed `12.5`
  instead of `12.50`. A half-cent case printed `0` instead of
  `0.00`. A Content-Length of 100000 on a small body was 200.
  A chunked body with no length was read all the way to 64 KiB
  before the 413.
- Contributions now use `scaleb(-2)`, so a whole number of
  cents keeps two decimal places. The weight body checks
  Content-Length before any read. A length that is not a
  non-negative integer is the same 413 sentence. A stream
  stops once 16 KiB plus one byte has arrived. The legacy
  sample ROE of `15.6` is Refs #136. `docs/demo-data.md`
  says an already seeded demo database has to be reset and
  seeded again, because the seeder does not update rows.
- Verification: no `.env`. `DATABASE_URL` was not set for the
  pytest runs. SQLite 3.45.1, CI command: 2329 passed, 258
  deselected, coverage 97.32%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2329 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-18, from 17:41 to 17:47.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-18 - Score review fixes (Refs #35)

- Scope: the review of pull request #135 at `20facf5`. New
  commits on `cursor/instrument-score-s1-90ae`. No rebase and
  no force-push. Refs #35. Does not finish the issue. The
  agent does not merge. No live market data.
- Tests first. Each review item has a test that failed on
  `20facf5` before the change: collector debt-to-equity 45
  scored 0, a tiny score produced a contribution of -0.01, a
  bad weight body was 500, the route was a coroutine, a deep
  stored row was not the fixed 500, a stale in-memory version
  became 3 instead of 10, and a lost first insert raised
  instead of retrying. The demo coverage test uses
  2026-11-18, not the fixture date.
- Debt-to-equity is a percent. 0 scores 100 and 200 scores 0.
  Price volatility and drawdown stay fresh for 92 days. The
  2025 annual demo rows now store the collector ratios.
  Contributions use largest-remainder rounding. The weight
  PUT is a sync route. Its body is read by an async
  dependency, capped at 16 KiB (413), and `ValueError` plus
  `RecursionError` are 422. A stored row that cannot be
  parsed, including a deep array, is the fixed 500. The
  version update is `version + 1` in SQL. A unique conflict
  on the first insert is rolled back and tried once.
- On 2026-11-18 the demo scores are the table in
  `docs/scoring.md`. `DEMO_ETF_GPW` is 3 of 4. The five stocks
  that have ratios score. `DEMO_PL_EMPTY` is `no_score`.
  `DEMO_SG_EARLY` is 3 of 4. 2026-12-30 is the first day
  those price figures are stale.
- Verification: no `.env`. `DATABASE_URL` was not set for the
  pytest runs. SQLite 3.45.1, CI command: 2325 passed, 258
  deselected, coverage 97.33%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  258 passed, 2325 deselected. Upgrade, downgrade, and upgrade
  of `0011` ran on both engines from a legacy schema. black,
  isort, and flake8 passed on the Python files this change
  touches. No live market-data calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-18, from 17:22 to 17:32.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-18 - Backend instrument score (Refs #35)

- Scope: the first slice of the instrument score. One branch,
  `cursor/instrument-score-s1-90ae`, from `origin/master`
  `7402df2`. One pull request to master. Refs #35. Does not
  finish the issue. The agent does not merge. No live market
  data. The `/ui` templates, catalogs, and the files named in
  the task were not edited. No score history, no ranking, and
  no language-model call.
- Tests first. `tests/test_instrument_score.py` failed with
  `ModuleNotFoundError: app.scoring`. The API tests then failed
  with `ModuleNotFoundError: app.api.scores`. The migration
  tests failed because the head was still `0010`.
- Completed: `app/scoring.py` is pure. It takes stored figures
  and a weight set and returns a 0–100 total, or `no_score`
  with a null total when nothing is usable. Each component
  carries the raw input, the normalized score, the configured
  weight, the share after renormalizing, the contribution, the
  source, and the as-of date. Missing and stale figures are
  labelled `no data` and left out. Alembic `0011` revises
  `0010` and creates an empty `score_weights` table. The
  built-in equal weights are version 1 and are not inserted.
  The first PUT stores version 2. Each later PUT adds 1.
  `GET /api/v1/instruments/{id}/score` computes on request.
  `GET` and `PUT /api/v1/score-weights/{instrument_type}` read
  and replace the set. PUT does not read the demo-seed header
  and does not check `Origin`. Weight errors are fixed
  sentences and do not repeat the payload. The rules are in
  `docs/scoring.md`.
- Decisions are in `docs/work-state.md` for this date. The
  scales, the three freshness windows, and the cent adjustment
  on the last contribution are the ones a reviewer should
  check. Tracking difference is not a component. The score
  reads stored ratio columns and does not recompute them.
- Verification: no `.env`. `DATABASE_URL` was not set for the
  pytest runs. SQLite 3.45.1, CI command: 2316 passed, 257
  deselected, coverage 97.36%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  257 passed, 2316 deselected. On a legacy schema, upgrade
  reached `0011`, downgrade returned to `0010` and dropped
  `score_weights`, and upgrade reached `0011` again, on SQLite
  and on PostgreSQL. black, isort, and flake8 passed on the
  Python files this change touches. No live market-data calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-18, from 16:46 to 17:15.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-18 - Test debt from the cleanup pull request (Refs #133)

- Scope: the test debt left from the cleanup pull request.
  Branch `cursor/test-debt-133-8a99`, from `origin/master`
  `1db5931`. No Alembic revision. No live market data.
  The owner is Przemek. Refs #133. Production code was not
  edited.
- Tests first. `FundAttributesRepository.delete` still
  catches only `IntegrityError`. When `commit` raises
  `OperationalError`, that error propagates and is not
  `FundAttributesDeleteError`. A fresh session still has
  the row, because that commit never removed it. The test
  does not count `session.rollback()` calls. CR: no
  rollback in delete; get_db close handles it. Production
  code was not edited.
- The HTTP check uses
  `TestClient(app, raise_server_exceptions=False)`. DELETE
  is 500. The body is the text `Internal Server Error`, the
  same plain body as the `ValueError` check. `database is
  locked` is not in the body, and neither is
  `Delete failed due to constraint violation`. The row stays.
- The unhandled panel error now runs with `HX-Request` and
  without it, for `note-add` and for `thesis-status`. Each
  is 500, the body is `Internal Server Error`, and
  `HX-Research-Panel` is absent.
- The helper
  `assert_operational_error_on_delete_propagates` sets
  `commit` with `monkeypatch.setattr`. It does not patch
  `rollback` and does not assert that `rollback` was skipped.
- Already covered, checked on this master, no new test:
  - a DELETE that reads `request.scope["headers"]` and
    raises fails
    `test_delete_result_ignores_the_demo_seed_header` with
    `RuntimeError: scope read`. That test is in
    `tests/test_fund_attributes_delete.py`
    (`assert_delete_result_ignores_the_demo_seed_header`),
    from `8d0636d` (master `35338dd`, same tree);
  - `_set_thesis_status` with `except Exception` fails
    `test_unhandled_research_error_has_no_panel_marker` for
    `thesis-status`. The body is the panel, not
    `Internal Server Error`. `note-add` still passed. That
    parameter is from `d8c3d3e` (master `1db5931`, same
    tree). The handler in `app/ui/research_forms.py` still
    catches only `ResearchStorageError`.
- Mutants for the new assertions, each reverted after the
  test failed:
  - the route returns HTTP 500 `detail=str(error)`:
    `test_operational_error_on_delete_is_a_plain_500` gets
    JSON containing `database is locked`, not
    `Internal Server Error`;
  - note add catches `Exception` when the request has no
    `HX-Request`: `[note-add-False]` is the full page. The
    other three cases passed;
  - thesis status does the same: `[thesis-status-False]`
    is the full page. The other three cases passed.
- Verification: no `.env`. `DATABASE_URL` was not set.
  SQLite 3.45.1, CI pytest command: 2232 passed, 256
  deselected, coverage 97.19%. One
  `StarletteDeprecationWarning` (`UserWarning`, not
  `DeprecationWarning`) from importing `TestClient`.
  PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2232 deselected. The same warning on the
  PostgreSQL HTTP delete. black, isort, and flake8 passed
  on the Python files this change touches. No live
  market-data calls. The CR follow-up, which drops the
  rollback-call assert, re-ran those commands with the same
  counts.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-18, from 15:54.
- Next: GitHub Actions on this head. Then Code Reviewer
  review, QA check, and CR merges under Przemek's standing
  merge rule (non-critical change). The agent does not merge.

## 2026-11-18 - QA follow-up on the cleanup pull request (Refs #104, Refs #28)

- Scope: QA of pull request #132 at `cd513ec` did not approve.
  New commits on `cursor/cleanup-104-130-nits-f107`. No rebase,
  no force-push, no pull-request edit. No Alembic revision.
  No live market data. The owner is Przemek. Refs #104.
  Refs #28.
- Tests first. Production delete code is unchanged.
  `FundAttributesRepository.delete` still catches only
  `IntegrityError`.
- A commit that raises `OperationalError` propagates that
  error. It is not `FundAttributesDeleteError`. After
  `rollback`, a fresh session still has the row, same id,
  issuer `Stay`, and company. The HTTP check uses
  `TestClient(app, raise_server_exceptions=False)` with the
  same commit patch. DELETE is 500. The body does not contain
  `Delete failed due to constraint violation`. The row is
  still stored. Both run on SQLite and on PostgreSQL.
- Mutants, each reverted after the test failed:
  - catching `OperationalError` on the `IntegrityError` path
    raises `FundAttributesDeleteError` from the repository
    and returns HTTP 400 from the route;
  - `except Exception` around `commit` does the same.
- The demo-seed check now compares three deletes: no header,
  the real token, and 64 hex characters that are not the
  token. `DEMO_SEED_ENABLED` is true. Status 204, empty body,
  the attribute row gone, and the company still there are
  the same in all three. A route that reads
  `request.scope["headers"]` and raises failed that test
  with `RuntimeError`. The header spy from the previous
  commit stays.
- An unhandled error on a thesis status change is already
  the plain 500. `_set_thesis_status` catches
  `ResearchStorageError` only, the same as note add, so
  that file was not edited. The unhandled-error test is now
  parametrized over `note-add` and `thesis-status`. Changing
  the thesis handler to `except Exception` fails
  `thesis-status` (the body is the panel, not
  `Internal Server Error`). `note-add` still passed.
- Verification: no `.env`. `DATABASE_URL` was not set.
  SQLite 3.45.1, CI pytest command: 2230 passed, 256
  deselected, coverage 97.19%. One `StarletteDeprecationWarning`
  (`UserWarning`, not `DeprecationWarning`) from importing
  `TestClient`. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2230 deselected. black, isort, and flake8
  passed on the Python files this change touches. No live
  market-data calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-18, from 15:24.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-12 - Small TER percents stay visible (Refs #34, Refs #28)

- Scope: the detail page only. One commit on top of the review
  follow-up. No rebase, no force-push, and master was not
  merged in. Branch `cursor/ui-fund-attributes-forms-98e5`.
  Pull request #131. Refs #34 and Refs #28.
- `format_number` rounds to four decimal places, so a TER of
  0.00001 percent was shown as 0%. The detail page now formats
  the stored fraction with `Decimal` (`fraction * 100`) and
  keeps the significant digits. 0.00001 percent, 0.07 percent,
  and 0 are covered in Polish and English. Zero stays 0. A
  missing TER is still "brak danych" / "no data".
- The UI delete form is not in this commit.
  `FundAttributesRepository.delete` is not on this branch
  (base `1dab8fc`). It landed on master in pull request #130
  at `883718e`. The method was not copied here. The delete
  form needs the owner's approved rebase first.
- Verification: no `.env`. `DATABASE_URL` was not a personal
  database. SQLite 3.45.1, the CI pytest command: 2247
  passed, 254 deselected, coverage 96.97%. PostgreSQL
  16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  254 passed, 2247 deselected. black, isort, and flake8
  passed on the Python files this change touches. No live
  market-data calls. The HTML was checked through the test
  client. A desktop browser was not driven.
- AI model: Grok 4.7. This session did not read the usage
  meter.
- Time tracking (UTC): 2026-11-12, from 17:47.
- Next: rebase onto master `883718e` only after the owner
  approves it, then the UI delete form can call the
  repository delete. Do not merge.

## 2026-11-12 - Fund form review follow-up (Refs #34, Refs #28)

- Scope: one commit on `ac5ef91`. No rebase, no force-push,
  and master was not merged into the branch. Branch
  `cursor/ui-fund-attributes-forms-98e5`. Pull request #131.
  Refs #34 and Refs #28. Both issues stay open.
- A single comma in a TER percent is a decimal mark. `0,07`
  is 0.07 percent and stores the fraction `0.0007`. `1,5`
  stores `0.015`. `1,2,3` and a mix such as `1,5.2` are 422
  `error.number`. The typed text stays, and no row is
  created. The edit field still shows a period.
- `ter=100.0001` is 422. The page says "TER musi być
  procentem od 0 do 100." No row is created.
- `GET /ui/companies/{id}/fund-attributes/new` when a row
  already exists is 303 to the edit form. A safe `next`
  query is kept. `//evil` becomes `next=/ui`. `POST /new`
  when a row exists stays 400.
- The detail page has no `fund-attributes/delete` link.
  The JSON DELETE exists on master in #130. This slice has
  no UI delete form yet. `FundAttributesRepository.delete`
  is not in this checkout, and the method was not copied
  onto this branch.
- The AUM cap sentence contains the letters `ter` inside
  `greater`. The form matches `ter` and `aum` as whole
  words, so that error stays on the AUM field.
- Verification: no `.env`. `DATABASE_URL` was not a personal
  database. SQLite 3.45.1, the CI pytest command: 2243
  passed, 254 deselected, coverage 97.06%. PostgreSQL
  16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  254 passed, 2243 deselected. black, isort, and flake8
  passed on the Python files this change touches. No live
  market-data calls. The HTML was checked through the test
  client. A desktop browser was not driven.
- AI model: Grok 4.7. This session did not read the usage
  meter.
- Time tracking (UTC): 2026-11-12, from 17:47.
- Next: show a very small TER on the detail page without
  rounding it to zero. A UI delete form needs a rebase onto
  master `883718e` before it can call the repository
  delete. That rebase waits for the owner's approval.

## 2026-11-12 - ETF and ETC attribute forms (Refs #34, Refs #28)

- Scope: the `/ui` create and edit forms for fund attributes.
  Branch `cursor/ui-fund-attributes-forms-98e5`, from
  `origin/master` `1dab8fc` (pull request #128). One pull
  request to master. Refs #34 and Refs #28. Both issues stay
  open. No merge. No Alembic revision. `0009` and `0010` were
  not edited. Models, the schema, collectors, scoring, AI
  adapters, and the Yahoo collector were not edited.
  This slice did not add a JSON route. Pull request #130,
  merged on master, adds `FundAttributesRepository.delete`
  and the JSON DELETE. This checkout does not have that
  method, and this slice has no UI delete form yet.
- Routes: `GET` and `POST /ui/companies/{id}/fund-attributes/new`
  and `.../edit`. There is no delete form. Invalid input is
  422 and the form is rendered again with the field error.
  A repository `ValueError` is 400. A bad id, an unknown id,
  a stock, and an edit when the instrument has no row are the
  HTML 404. `require_same_origin` is the CSRF check. There is
  no token. A successful save redirects through `safe_next`.
- The handlers validate with `FundAttributesCreate` and
  `FundAttributesUpdate` and write through
  `FundAttributesRepository`. They do not call the JSON API.
  The demo-seed header is not read. Create stores
  `source=manual` and `is_synthetic` false. Update stores
  `source=manual` and leaves `is_synthetic`. A posted `source`
  or `is_synthetic` is ignored. `as_of` is required on create.
  The edit page shows `updated_at`.
- TER is entered as a percent from 0 to 100. The hint says
  `0.07` means 0.07 percent. The form converts that to the
  stored fraction `0.0007` with `Decimal`, so `0.07 / 100`
  does not become the float `0.0007000000000000001`. The edit
  field converts the stored fraction back to the percent,
  using `str` of the float so the shortest round-trip comes
  back as `0.07`. Empty TER stays null. `0` and `100` percent
  are the fractions `0` and `1`. The write model and the
  `Float` column still store a float. That is the existing
  column. This slice does not add a numeric column.
- The detail page shows "Dodaj atrybuty" when an ETF or ETC
  has no row, and "Edytuj atrybuty" when it has one. A stock
  has neither link. Polish is the default. English uses the
  paired catalog strings.
- Leftover, behaviour unchanged: changing an ETF or ETC to
  STOCK while a row exists does not delete the row. The
  detail page still shows the issuer. The form routes answer
  404, and the page has no add or edit link. A test locks
  that. A later change can decide what to do with the row.
- The JSON DELETE exists on master in #130. This slice has
  no UI delete form yet. Opening the create form when a row
  already exists shows an empty form; saving it is 400
  because the row exists. The follow-up on this branch
  changes that GET to a redirect.
  Yahoo still does not implement `FundAttributes`.
- Verification: no `.env`. `DATABASE_URL` was not a personal
  database. SQLite 3.45.1, the CI pytest command: 2234 passed,
  254 deselected, coverage 96.67%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  254 passed, 2234 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls. The HTML was checked through the test client. A
  desktop browser was not driven.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-12, from 15:21.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-12 - Review nits from the panel and the attribute delete (Refs #104, Refs #28)

- Scope: the three test nits left from pull request #104, the two
  deferred code-review minors from #130, and the QA and security
  nits from that same delete. One branch,
  `cursor/cleanup-104-130-nits-f107`, from `origin/master`
  `883718e` (pull request #130, merged). No Alembic revision.
  `instrument_detail.html` and `app/ui/templating.py` were not
  edited. No live market data. The owner is Przemek. Refs #104.
  Refs #28. Does not finish either issue.
- RED first for the echoed delete error. A `ValueError` whose
  text was `driver said unique violation` came back as HTTP 400
  with that text. After the change it is Starlette's plain 500,
  `Internal Server Error`, and the sentence is absent.
- Delete now raises `FundAttributesDeleteError`, a `RuntimeError`,
  after the rollback and outside the `except`, so `__cause__` and
  `__context__` stay empty. The route catches that class only and
  returns the constant
  `Delete failed due to constraint violation`. It does not copy
  `str(error)`. `OperationalError` is still not caught.
  `create` and `update` do not catch it either. `get_db` closes
  the request session, which rolls the connection back, and the
  client sees the plain 500.
- The HTTP 400 test no longer stubs `repo.delete`. It patches
  `Session.commit` to flush and then raise `IntegrityError`. The
  answer is 400 with that exact detail. The same row, same id
  and issuer `Stay`, is still stored. The driver token
  `secret-driver-token` is not in the body.
- The happy path reads `ThesisDB` for that thesis id. The row
  is still there, with the same id, company, and title `Kept`.
- DELETE does not read `X-IAC-Demo-Seed`. The test spies on
  `Headers.get`, `__getitem__`, `getlist`, and `in`. A read of
  that key becomes a 500.
- Panel. A failed thesis status change carries
  `HX-Research-Panel: 1`. An unhandled `RuntimeError` on the note
  add is the plain 500 and has no marker. The test client does
  not re-raise, so the headers on the response Starlette already
  sent can be read. The helpers in `tests/ui_html.py` are public
  names. Call sites that would hide the function use `db`,
  `opened`, `note_path`, or `thesis_path` for the local.
- Docs. `docs/api-demo.md` and `README.md` record the DELETE 400
  body. The row stays.
- Mutants, each reverted after the matching test failed:
  - the panel marker only when `prefix == "note-new"`:
    `test_failed_thesis_close_marks_the_research_panel` raises
    `KeyError: 'hx-research-panel'`. The note-add test still
    passed;
  - the note add catches `Exception` and renders the marked
    panel: `test_unhandled_research_error_has_no_panel_marker`
    no longer sees `Internal Server Error`;
  - DELETE's `except ValueError` copies `str(error)`:
    `test_delete_does_not_echo_a_value_error` gets 400, not 500;
  - DELETE calls `request.headers.get("X-IAC-Demo-Seed")`:
    `test_delete_does_not_read_the_demo_seed_header` gets 500,
    not 204;
  - `delete` also removes `ThesisDB` rows:
    `test_delete_returns_204_then_a_second_delete_is_404` finds
    no thesis row (`assert None is not None`);
  - `delete` lets `IntegrityError` out of `commit`:
    `test_delete_maps_a_constraint_error_to_400` raises
    `IntegrityError` with `secret-driver-token`.
- Verification: no `.env`. `DATABASE_URL` was not set. SQLite
  3.45.1, CI pytest command: 2226 passed, 256 deselected,
  coverage 97.19%. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2226 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-12, from 17:47.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-12 - QA gaps on fund-attribute delete (Refs #28)

- Scope: the four mutants QA left alive on pull request #130
  at `7bf3e3f`, plus the bare commit and two nits. Branch
  `cursor/delete-fund-attributes-ddd6`. New commits. No amend,
  no force-push, no rebase, no merge. Refs #28. Does not close
  #28. The owner is Przemek.
- RED first for the failed commit. The new test raised
  `IntegrityError` from the bare `commit` and did not roll the
  delete back. The other new tests passed on the code that was
  already there. They fail when the mutant is put back:
  - deleting every `fund_attributes` row fails
    `test_repository_delete_leaves_the_other_fund` (`count`
    is 0) and `test_http_delete_leaves_the_keeper_fund`;
  - deleting `.first()` and ignoring `company_id` fails those
    same two tests (the keeper, inserted first, is the row
    that disappears);
  - deleting only when `instrument_type == "ETF"` fails
    `test_delete_an_etc_returns_204_and_keeps_prices_and_notes`
    (404 instead of 204);
  - calling `request_is_demo_seed(..., enabled=True)` from
    DELETE fails `test_demo_seed_header_is_ignored_on_delete`
    with `RuntimeError: DELETE must not call request_is_demo_seed`.
    Each mutant was reverted after that failure.
- A keeper and a victim both have attributes. Delete targets
  the victim. One row remains, with the keeper's `company_id`
  and issuer. The HTTP delete also sends a JSON body and
  `?company_id=<keeper id>`. Both are ignored. An ETC with a
  row is 204 and an empty body, then GET shows
  `fund_attributes` null, and the prices, note, and thesis
  stay. The first DELETE of an ETC with no row is 404
  `{"detail": "Fund attributes not found"}`.
- The Latin-1 comment was wrong. `_is_seed_token` returns
  false before `compare_digest`, so that header does not
  raise. The test now patches
  `app.api.instruments.request_is_demo_seed` to raise.
- `FundAttributesRepository.delete` catches `IntegrityError`,
  rolls back, and raises `ValueError` with
  `Delete failed due to constraint violation`. The route
  turns that into 400, the same shape as an update. A later
  `commit` on that session leaves the row in place. The
  stock PUT test now requires that exact detail:
  `fund attributes are only stored for an ETF or an ETC`.
- Verification: no `.env`. `DATABASE_URL` was not set.
  SQLite 3.45.1, CI pytest command: 2222 passed, 256
  deselected, coverage 97.19%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2222 deselected. black, isort, and flake8
  passed on the Python files this change touches. No live
  market-data calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-12, from 15:54.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-12 - Delete fund attributes (Refs #28)

- Scope: remove one instrument's fund-attribute row without
  removing the instrument, its prices, or its notes. Branch
  `cursor/delete-fund-attributes-ddd6`, from `origin/master`
  `1dab8fc` (pull request #128). One pull request to master.
  Refs #28. Does not close #28. No Alembic revision. No merge.
  The owner is Przemek.
- RED first. The repository tests failed with
  `AttributeError: FundAttributesRepository has no delete`.
  The HTTP tests failed with 405, because the path had no
  DELETE yet. An id of `2**63` on that missing route was 405,
  not 422. One price-bar fixture was invalid (`high` below
  `close`) and was corrected before the missing-method
  failure was the one that counted.
- `FundAttributesRepository.delete` looks up the company, then
  the attribute row. True means the row was deleted. False
  means there was no row. A missing company raises
  `CompanyNotFoundError`. `self.db.delete` deletes that child
  row only. The foreign key cascades the other way.
- `DELETE /api/v1/instruments/{instrument_id}/fund-attributes`
  uses the same `ItemId` as the other instrument routes
  (`gt=0`, `le=2**63-1`). Success is 204 and the body is
  empty. `GET /api/v1/instruments/{id}` then has
  `fund_attributes` null, and the instrument is still there.
  A second DELETE is 404
  `{"detail": "Fund attributes not found"}`. An unknown
  instrument is 404 `{"detail": "Instrument not found"}`.
  Id `0` and a negative id are 422 `greater_than` with
  `ctx.gt` 0. Id `2**63` is 422 `less_than_equal` with
  `ctx.le` 9223372036854775807. The `loc` is
  `["path", "instrument_id"]`.
- Decision. A stock is that same 404, not 400. POST and PUT
  still reject a stock, because those requests would store a
  row the type does not allow. DELETE finds no row, which is
  the same fact as an ETF that never had attributes. The
  demo-seed header is not read. A valid HMAC still deletes
  the row. A 64-character Latin-1 header, sent as raw ASGI
  because httpx refuses it, is 204 and not 500. Creates
  remain the only request that honors the header.
- No migration. The table from revision `0010` already holds
  the row. Nothing about the columns changes.
- Verification: no `.env`. `DATABASE_URL` was not set. SQLite
  3.45.1, CI pytest command: 2216 passed, 256 deselected,
  coverage 97.19%. PostgreSQL 16.15, `REQUIRE_POSTGRES=1`,
  DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  256 passed, 2216 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-12, from 15:21.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-12 - Pin the TER and AUM cap literals (Refs #28)

- Scope: tests only, plus the work-state next action. The caps
  stay `1` and `1e15`. Branch
  `cursor/etf-etc-attributes-28-0a55`. One new commit. No
  rebase, no force-push, no amend, no merge, and no
  pull-request edit or comment. The owner is Przemek.
- The HTTP and repository tests used `TER_MAX` and `AUM_MAX`,
  so changing `AUM_MAX` to `1e30` still passed. They now send
  the literals `1` and `1e15`, and `math.nextafter` of those
  literals. They also assert `TER_MAX == 1` and
  `AUM_MAX == 1e15`. The repository imports those constants
  and does not keep a second copy.
- A cap rejection is 422 `value_error` with the cap sentence.
  A repository 400 is a string `detail` and does not satisfy
  that check.
- Verification: no `.env`. `DATABASE_URL` was not the personal
  database. SQLite 3.45.1, CI pytest command: 2206 passed, 254
  deselected, coverage 97.18%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  254 passed, 2206 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-12, from 08:27.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-12 - QA test gaps on the attribute slice (Refs #28)

- Scope: tests that kill the mutants QA found, plus two comments
  and one decision. Branch
  `cursor/etf-etc-attributes-28-0a55`. New commits on top of
  `1ba5cd5`. No rebase, no force-push, no amend, no merge, and
  no pull-request edit or comment. The owner is Przemek.
- Tests first. They lock behavior that was already in the code:
  - three closes (2025-01-02, 2025-07-01, 2026-01-02) have a
    volatility. Two log returns are enough. `len(returns) < 3`
    would report `insufficient_history`.
  - `ter=1` and `aum=1e15` are stored. `math.nextafter` of each,
    toward infinity, is rejected. The HTTP models return 201 and
    422. The repository guard is called directly and raises.
  - Each text field stores its model `max_length` and rejects
    one more character as `string_too_long` with that
    `ctx.max_length`. The widths read from the model are 255,
    255, 100, 64, and 64.
  - After Alembic `0010`, on SQLite and PostgreSQL, `ter=0` and
    `aum=0` insert. `ter=-1` and `aum=-1` raise `IntegrityError`.
    A check written as `> 0` would reject the zeros.
- Anchor. No code change. The latest close on or before the
  target date is used, with no maximum gap. A series ending
  2027-02-28 whose only earlier close is 2024-02-29 has a
  one-year return from 2024-02-29 (`100 / 80 - 1 = 0.25`) and a
  missing three-year return, because 2024-02-29 is after
  2024-02-28. A close on 2024-01-02 is the start of the one-year
  return for a series that ends 2026-01-02. The module docstring
  says the start date and the as-of date show that gap.
- GET `/api/v1/instruments/{id}` for a stock is 200.
  `fund_attributes` is null. Every price metric is `no_prices`.
  Only POST and PUT of attributes on a stock are 400.
- Synthetic flag. A public update, and an update that sends the
  demo-seed header, both record `source=manual` and leave
  `is_synthetic` true. The flag is not cleared. Reason: the flag
  means the row was created as demo data. One later edit of a
  field does not make the rest hand-entered. `demo_seed_auth`
  does not apply the header to updates, so the seeder proof
  cannot rewrite an existing row. That is the same rule as the
  provenance slice. A test locks both the public update and the
  header update.
- The `--base-url` comment in `scripts/seed_demo.py` now names
  fund-attribute creates.
- Verification: no `.env`. `DATABASE_URL` was not the personal
  database. SQLite 3.45.1, CI pytest command: 2206 passed, 254
  deselected, coverage 97.18%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  254 passed, 2206 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-12, from 08:03.
- Next: GitHub Actions on this head, then QA, code review, and
  security look at the delta. Przemek decides on merge. Do not
  merge.

## 2026-11-10 - Security nits on the attribute routes (Refs #28)

- Scope: the five nits from the security review of pull request
  #128 at `31a7ce5`. Approve with nits. No High and no Medium.
  New commits on `cursor/etf-etc-attributes-28-0a55`. No
  force-push, no history rewrite, no merge, no pull-request
  comment. The owner is Przemek.
- RED first. `tests/test_fund_attributes_security.py` failed
  before the fixes. An id of `2**63` raised `OverflowError` on
  GET, POST, and PUT. `ter=1e308` was stored (201). Hidden
  characters in the issuer were stored (201). A blank price
  source raised `ValueError: source must not be blank`. The
  seeder comment still said company and metric creates only.
- L1. Every `instrument_id` on `app/api/instruments.py` uses the
  research `ItemId` (`gt=0`, `le=2**63-1`). A larger id is 422.
  `2**63-1` is still a 404.
- L2. `ter` is a fraction. The page shows it times 100 with a
  percent sign, so `0.0022` is 0.22 percent and `1` is 100
  percent. The write model rejects a TER above 1 and an AUM
  above `1e15`. The values stay floats. The read model does not
  repeat the cap, so a row planted in the database can still be
  read. `_finite_number` drops a number above `1e15` instead of
  turning `1e308` into a huge int. `format_number` returns None
  on `OverflowError` and `ValueError`. The detail page for a
  planted `1e308` is 200 and shows missing data.
- L3. Issuer, underlying, domicile, replication method, and
  distribution policy go through `clean_text` with newlines
  disallowed and blanks allowed. A bidi mark, a NUL, a newline,
  or another control character is 422 and is not stored. A
  blank string is stored as null.
- N1. `metrics_from_bars` treats a blank price source as no
  usable series. GET detail and `/ui` stay 200 with
  `no_prices`.
- N2. The seeder comment now names fund-attribute creates.
- Verification: no `.env`. `DATABASE_URL` was not the personal
  database. SQLite 3.45.1, CI pytest command: 2194 passed, 254
  deselected, coverage 97.07%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  254 passed, 2194 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-10, from 10:42.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-10 - ETF and ETC attributes and price-derived metrics (Refs #28)

- Scope: the attribute row for an ETF or an ETC, and the four
  numbers computed from stored closes. Alembic `0010` revises
  `0009` and is the only head. `0009` was not edited. One pull
  request to master. No merge. The owner is Przemek.
- RED then GREEN. The price-metric tests failed first with
  `ModuleNotFoundError: app.price_metrics` (commit `8ea9ca9`).
  The migration tests failed because the only head was `0009`,
  not `0010`. The API tests failed with
  `ModuleNotFoundError: app.repositories.fund_attributes_repository`.
  Each of those was then made to pass.
- Decisions. The table is `fund_attributes`, one row per company.
  Issuer, underlying (the tracked index for an ETF, or the asset
  for an ETC), TER, domicile, replication method, distribution
  policy, and AUM are nullable. A missing TER or AUM stays null.
  It is not stored as zero. TER and AUM, when present, must be
  at least zero. `source` is a string with no CHECK. The
  application accepts `manual`, `demo`, and `fixture`.
  `is_synthetic` defaults to false and `source` defaults to
  `manual`. There was nothing to backfill. Downgrade drops the
  table and leaves companies, metrics, and price bars. Upgrade
  again starts from an empty table. A `create_all` database
  already has the table, so the create runs only when it is
  missing.
- The public JSON models have no `source` and no `is_synthetic`.
  A create or update that sends those keys still stores
  `manual` and does not set the flag. The demo-seed header is
  the only HTTP way to store `demo`, and only on create. An
  update records `manual` and leaves the flag. A stock is
  rejected.
- Price metrics are computed, not stored. The one-year and
  three-year figures are total price returns: last usable close
  divided by the latest usable close on or before the same
  calendar day one or three years earlier, minus one. February
  29 steps back to February 28. They are not annualized and they
  do not include dividends. Volatility and maximum drawdown use
  that same one-year window. Volatility is the sample standard
  deviation of close-to-close log returns, multiplied by the
  square root of `365.25 / average gap in days`. That is not the
  252-trading-day convention, because the stored bars may be
  weekly. Maximum drawdown is the worst `price / peak - 1` in
  the window. It is zero when the price never falls, and
  negative when it does. Too little history is null with the
  reason `insufficient_history`. No usable close is
  `no_prices`. A zero or negative close is skipped. Each metric
  carries the price series source and the as-of date.
- The shared label is `demo`. There is no `demo-v2` source.
  `fixtures/demo-v2.json` now has an `attributes` object on each
  fund. `source` in that object is `demo`, and `as_of` is the
  fixture date. `DEMO_ETF_GPW` leaves TER null. Stocks have
  `attributes` null. The price-bar `source` on those bars stays
  `[IAC-DEMO-V2]`. That string names the series. It is not the
  attribute column. The fake collector's provenance source stays
  `fake`, with `synthetic` true and an as-of date. Changing it
  to `demo` would change the price-series tie with
  `[IAC-DEMO-V2]`. The rows the seeder writes use `source=demo`
  and `is_synthetic` true.
- The detail page shows the attributes and the four metrics.
  A missing TER is "brak danych" / "no data", not zero. A manual
  row does not show the word `manual`. Edit forms are not in
  this slice.
- Verification: no `.env`. `DATABASE_URL` was not the personal
  database. SQLite 3.45.1, CI pytest command: 2181 passed, 254
  deselected, coverage 97.16%. PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`:
  254 passed, 2181 deselected. black, isort, and flake8 passed
  on the Python files this change touches. No live market-data
  calls. The detail HTML was checked through the test client.
  A desktop browser was not driven.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-10, from 09:48.
- GitHub Actions run 42799268379 on head `9892408` succeeded.
  Both jobs passed: pytest (Python 3.12, SQLite) and pytest
  (Python 3.12, PostgreSQL). Pull request #128.
- Next: Przemek reviews. Do not merge.

## 2026-11-09 - QA gaps on the demo-seed header (Refs #105)

- Scope: tests for pull request #127 after `6052f4c`. No behavior
  change except a corrected comment in `scripts/seed_demo.py` and
  `DEMO_SEED_ENABLED=false` in `.env.example`. No rebase, no
  force-push, no merge, no pull-request comment or body edit.
  Revision `0009` was not edited. The owner is Przemek.
- Added tests. A valid loopback header with the gate on does not
  keep a metric `source` of `demo` after PUT, and a fetch-company
  update leaves `is_synthetic` as it was and stores `manual`.
  A remote peer sending `X-Forwarded-For: 127.0.0.1` or
  `X-Real-IP: 127.0.0.1` stays manual. The same spoof through
  uvicorn `ProxyHeadersMiddleware` with `trusted_hosts='127.0.0.1'`
  and a remote peer stays manual. An ASGI client of `::1` with a
  valid token is demo. The token matrix covers 63 and 65
  characters, empty, whitespace around the real token, and
  `token.upper()`. One HTTP create uses the upper-cased token
  and stays manual. A metric create whose JSON names `source`
  and `is_synthetic` is 201 and manual. `hmac.compare_digest` is
  called for a valid token and not for the upper-cased one.
  `seed_demo` with `--base-url` runs through the real client
  into the ASGI app, with no socket, and the six companies and
  twenty metrics are synthetic `demo`.
- Mutants, each reverted after the test failed. Metric update
  forced `source='demo'`: the PUT test got `demo` instead of
  `manual`. Fetch-company cleared `is_synthetic`: the test got
  false instead of true. Reading `X-Forwarded-For` as the peer
  failed both the spoof test and the proxy-middleware test.
  Reading `X-Real-IP` failed the spoof test at the `REAL1` row.
  Dropping `::1` from the loopback set failed the IPv6 test.
- The sqlite comment that said `--base-url` stays manual now
  matches `main()`: that path is demo when the server flag and
  the HMAC match.
- Verification: no `.env`. SQLite 3.45.1, CI pytest command:
  2141 passed, 253 deselected, coverage 97.00%. PostgreSQL
  16.15, `REQUIRE_POSTGRES=1`, `-m integration`: 253 passed,
  2141 deselected. black, isort, and flake8 passed on the Python
  files this commit changes. No live market-data calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-09, from 20:47.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-09 - Demo-seed header nits from the security review (Refs #105)

- Scope: the nits on pull request #127 at `0a76960`. No rebase,
  no force-push, and no merge. No pull-request comment, review,
  or body edit. Revision `0009` was not edited. The owner is
  Przemek.
- Docstring. `app/demo_seed_auth.py` no longer says the check
  ignores `X-Forwarded-For`. This helper does not read that
  header. Uvicorn's default `proxy_headers=True` and
  `forwarded_allow_ips=127.0.0.1` rewrite `request.client` from
  it when the TCP peer is `127.0.0.1`. `::1` is not in that
  default list.
- A header that is not 64 lowercase hex characters is invalid.
  The create stays manual and does not return 500. A raw ASGI
  request with 64 Latin-1 `é` characters failed with 500 before
  the check and is 201 manual after it.
- `DEMO_SEED_ENABLED` defaults to false. While it is false the
  header is ignored. The tests that need the header turn it on.
  `docs/ide-startup.md` sets it for the disposable API that
  `seed_demo --base-url` writes to. `docs/demo-data.md` says the
  same. The sqlite `--database-url` path does not need the flag.
  `scripts/run_demo.py` still seeds in process and does not turn
  the flag on.
- Deploy note in `docs/demo-data.md` and
  `docs/research/hosting-options.md`. A reverse proxy must
  overwrite `X-Forwarded-For` with `$remote_addr`, not append.
  Otherwise run uvicorn with `--no-proxy-headers` and keep the
  flag off in production. Once login exists, prefer a separate
  `DEMO_SEED_KEY`. A test through uvicorn's
  `ProxyHeadersMiddleware` shows a loopback TCP peer plus a
  remote `X-Forwarded-For` stays manual.
- RED before the behavior change: the disabled-flag test stored
  `is_synthetic` true, and the raw ASGI non-ASCII header returned
  500. After the check, `tests/test_demo_seed_http.py` passed.
- Verification: no `.env`. SQLite 3.45.1, CI pytest command:
  2127 passed, 253 deselected, coverage 97.00%. PostgreSQL
  16.15, `REQUIRE_POSTGRES=1`, `-m integration`: 253 passed,
  2127 deselected. black, isort, and flake8 passed on the Python
  files this commit changes. No live market-data calls.
- AI model: Grok 4.7. This session did not read the usage meter.
- Time tracking (UTC): 2026-11-09, from 20:20.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-09 - seed_demo --base-url marks demo rows (Refs #105)

- Scope: the HTTP mode of `seed_demo` now stores `source=demo`
  and `is_synthetic=true`, same as the sqlite mode. The page
  label stays the one word `demo`. Revision
  `alembic/versions/0009_company_provenance.py` was not edited.
  No merge, no pull-request comment, and no body edit. The
  owner is Przemek. Usage at the start of this session was
  reported as 0.1% after a reset he noticed. This session did
  not read a meter and did not redeem a reset.
- Design. The public create models still have no `source` and
  no `is_synthetic`. A JSON body that sends those names is
  ignored. `seed_demo --base-url` adds one header,
  `X-IAC-Demo-Seed`. The value is HMAC-SHA256 of the process
  `SECRET_KEY` with the fixed message `iac-seed-demo-v1`. It
  is not a source the caller picks. The server uses it only on
  company create and metric create, and only when the
  connection peer is `127.0.0.1` or `::1`. `Host` and
  `X-Forwarded-For` are not read. Updates ignore the header, so
  it cannot flip an existing company. A wrong token or a remote
  peer stores `manual` and leaves the flag false. The sqlite
  seeder still sets the columns in process and does not need
  the header. `--base-url` and the server must share
  `SECRET_KEY`, which the demo docs already require.
- Why this and not a body field. A body field would let any
  API client choose the provenance. A header without the HMAC
  would let any local client do it. The HMAC limits it to a
  process that knows the server secret. Loopback limits a
  stolen header to a machine that can already open the local
  port. The header is a fixed "this create is the seeder"
  switch, not a free-form source.
- Verification: no `.env`. SQLite 3.45.1, CI pytest command:
  2120 passed, 253 deselected, coverage 97.00%. PostgreSQL
  16.15, `REQUIRE_POSTGRES=1`, `-m integration`: 253 passed,
  2120 deselected. black, isort, and flake8 passed on the
  Python files this commit changes. No live market-data calls.
  The migration file is not in the diff. The browser was not
  driven.
- AI model: Grok 4.7.
- Time tracking (UTC): 2026-11-09, from 18:06.
- Live master at the time of that note was `ce77aa2`. Przemek
  later approved a rebase onto that commit, on 2026-11-09 at
  21:02 Europe/Warsaw, including `git push --force-with-lease`.
  The only conflicts were this journal and `docs/work-state.md`.
  Both top sections stayed. No application file conflicted.
- Next: GitHub Actions on this head. Do not merge.

## 2026-11-08 - Provenance columns for companies and metrics (Refs #105)

- Scope: slice A of #105 only. Alembic `0009` on `0008`.
  `companies.is_synthetic`, `companies.source`, and
  `financial_metrics.source`. Backfill, repository writes, the
  sqlite seeder, and the runtime badge. Does not close #34.
  Does not start #28 or revision `0010`. Price bars were not
  edited. Templates were not edited. Pull request #126 was not
  edited. No issue comment.
- Live issue checked on 2026-11-08. No comments. The field names,
  the server defaults, the allow-list, and the backfill rule
  match the issue. `origin/master` was `e71c098`. No other #105
  branch or pull request. The newest other cloud runs were
  finished. This run is the #105 implementation.
- Owner decision, verified in the task from the PM transcript
  of 2026-11-08 17:56, and not written on the GitHub issue: one
  label `demo` replaces `demo-v1` and `demo-v2`. No version
  field. The page no longer parses `[IAC-DEMO-`. `docs/demo-data.md`
  now says that. A person who types the prefix into a
  description does not get the badge. The sqlite seeder sets
  the flag. `seed_demo --base-url` uses the public API, which
  always stores `manual` and leaves the flag false.
- Decisions: the allow-list is `require_record_source` beside
  the models. Missing, blank, wrong case, and unknown values
  raise `ValueError`. There is no CHECK, so a raw `yahoo`
  insert is stored and can be loaded. UI and API updates set
  `source` to `manual` and do not assign `is_synthetic`.
  `fetch-company` uses that update. The migration adds a column
  only when it is missing, so a `create_all` database stamped
  behind head still upgrades, and the backfill still runs.
  `LIKE` is not used for the prefix: SQLite's `LIKE` is
  case-insensitive for ASCII, and the old badge was not.
  `substr(description, 1, 10) = '[IAC-DEMO-'` is the check on
  both engines. Downgrade uses `DROP COLUMN` in place. A batch
  copy of `companies` would drop that table while metrics,
  prices, notes, theses, and the watchlist point at it.
- Verification: no `.env`. Personal `DATABASE_URL` was not used.
  SQLite 3.45.1, CI pytest command: 2107 passed, 253 deselected,
  coverage 97.01%. PostgreSQL 16.15 local,
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  `REQUIRE_POSTGRES=1`, `-m integration`: 253 passed, 2107
  deselected. That includes upgrade, backfill, downgrade, and
  upgrade again on both engines, and a raw `source` of `yahoo`.
  black, isort, and flake8 passed on the Python files this
  branch changes. No live market-data calls. The browser was
  not driven.
- AI model: Grok 4.7. This session cannot read the usage meter.
  The coordinator reported 68.4% at dispatch. Stop threshold
  80%. No reset was redeemed. No full security audit was started.
- Time tracking (UTC): 2026-11-08, from 16:56.
- Pull request #127. Refs #105. Not a merge.
- Next at that commit: both GitHub Actions jobs. Przemek
  reviews the migration. Do not merge. QA, security review, and
  code review are still required. This entry is not approval.

## 2026-11-08 - Current owner is Przemek

- Scope: documentation only. The current owner is Przemek (also
  called Przemo). Living docs that still described that owner as
  Raul now say Przemek. No application code, tests, migrations,
  lock files, skill files, or `skills-lock.json` changed. The
  security-audit section in `AGENTS.md` and the `REVIEW.md` line
  in Quality Gates stayed. No merge. No comments or body edits on
  existing issues or pull requests. The Snyk draft was not posted.
- Why some Raul lines stayed: there is no permission to rewrite
  dated journal history, quoted statements, or dated decision
  attributions. Those lines still say Raul on purpose. They are
  the same owner under the name the docs used at the time, not a
  second person.
- Updated for the current owner: `AGENTS.md` (the about line, and
  the holdings rule), `docs/HANDOFF.md` (who the owner is, and who
  approves a merge), `REVIEW.md` (the holdings leak, the paths
  that need the owner's review, and approval), `docs/product-requirements.md`
  (owner, primary user, user stories, and the current rules),
  `docs/research/hosting-options.md` (decisions still pending in
  #56, and the Poland VAT assumption), the watchlist spec intent
  and its merge line, and the notes spec intent plus two current
  sentences. `docs/HANDOFF.md` section 2 stays the 2026-10-30
  snapshot. That file already says to trust `docs/work-state.md`
  when master has moved.
- Preserved on purpose:
  - Every older entry in this journal, including each "Raul"
    sentence already in those entries.
  - `AGENTS.md`: "Raul decided on 2026-10-10".
  - Product requirements: "v0.4 records Raul's decisions of
    2026-10-10", "confirmed by Raul", both later "Raul decided on
    2026-10-10" sentences, and the translated quote that begins
    "Raul, 2026-10-08".
  - Watchlist spec: "Raul picked the table", "decided with Raul",
    and "Raul decided to count from today".
  - Notes spec: "Raul picked icons", "Decided with Raul
    (2026-10-28)", and "Raul can overrule".
- Work-state refresh used live GitHub after `git fetch origin
  master`. `origin/master` is
  `e71c098cbc965822db23b50aa565ee095b0bf671`. Merged pull
  requests: #124 at that SHA (2026-11-08T13:05:32Z; both Actions
  jobs succeeded), #125 at `0ce9703` (2026-11-07T21:02:44Z), #104
  at `c051ced` (2026-11-07T07:30:50Z), #107 at `25af8c2`
  (2026-11-07T07:16:56Z), #106 at `da6579d` (2026-10-30T14:17:21Z),
  #108 at `67974c5` (2026-10-30T10:19:46Z). Issue #86 is closed
  since 2026-10-30T14:17:23Z. GitHub's closing reference is pull
  request #106. Issues #33, #95, #102, #28, #34, and #105 are
  open. No open pull request, and no other branch for this rename.
- Issue #105 was read and not implemented. Nothing in this change
  adds a requirement to it. The next implementation step is in
  `docs/work-state.md`. One point the issue text leaves open: the
  badge helper must stop reading the `[IAC-DEMO-` prefix and use
  `is_synthetic` and `source`, and the current badges must still
  render the same. The allowed `source` values named in the issue
  are `manual`, `demo`, and `fixture`. The issue does not say how
  the `demo-v1` / `demo-v2` label, which today comes from that
  prefix, stays the same.
- Verification: the diff against `e71c098` is documentation only,
  so pytest was not run. No live market-data calls. The only
  GitHub Actions workflow is `.github/workflows/tests.yml`. It
  runs pytest on SQLite and PostgreSQL. It does not lint docs.
  Fresh Actions on this head follow the push.
- AI model: Grok 4.7. The owner reported account usage at 61.8%
  before this change. Stop threshold 80%. This session did not
  read the usage meter, so no second percentage is recorded.
- Time tracking (UTC): 2026-11-08, from 15:51.
- Next: do not merge. After this note is on master, issue #105
  starts with Alembic revision `0009` revising `0008`. That work
  is not in this change. QA, code review, and the security check
  for that later change are still ahead of it.

## 2026-11-08 - Rebase REVIEW.md onto master 0ce9703 (#124)

- Scope: rebase `docs/review-md` onto `origin/master`
  `0ce9703`. The owner approved this rewrite on 2026-11-08 at
  12:08 Europe/Warsaw after the 12:01 note that #124 needed
  another rebase once #125 had merged. No merge. No new pull
  request. Refs #102. #102 stays open.
- Before: remote tip `f010cfb`. Live `origin/master` was
  `0ce9703`. Pull request #125 is merged, and that SHA is the
  merge commit. This branch was not rebased onto the #125
  branch.
- Conflicts: the first commit conflicted in
  `docs/development-journal.md`. The review-fix commit and the
  earlier rebase note conflicted in `docs/work-state.md`.
  `AGENTS.md` kept the security-audit section and the one
  `REVIEW.md` line. Both journal sides stayed. The #125 entries
  sit above the earlier REVIEW.md entries. Work-state keeps the
  #125 section. Skill files, `skills-lock.json`, and the
  `.claude/skills/security-audit` symlink are the same blobs as
  `0ce9703`. `computedHash` was not recomputed.
- Issue #86 is closed (completed) since 2026-10-30T14:17:23Z.
  GitHub records pull request #106 as its closing reference.
  The work-state lines that said #86 stays open now say that.
- `REVIEW.md` is unchanged by this rebase. A path without
  JavaScript is required. A create POST must not repeat itself.
  A missing `data-plain-fallback` is not that failure. Severity
  stays Critical, Important, and Minor. Pre-existing stays a
  mark.
- Verification: the diff against `0ce9703` is docs only, so
  pytest was not run locally. A script checked that every
  concrete path named in `REVIEW.md` exists and that
  `app/ui/router.py` sets the CSP. No live market-data calls.
  GitHub Actions on this head follows the push.
- AI model: Grok 4.7. The owner reported account usage at 55.1%
  before this rebase. Stop threshold 80%. This session did not
  read the meter.
- Time tracking (UTC): 2026-11-08, from 11:08.
- Next: both GitHub Actions jobs on this head. Do not merge.

## 2026-11-07 - Rebase #125 onto master c051ced

- Scope: rebase `chore/security-audit-skill` onto `origin/master`
  `c051ced1d909278cb2c0aee897e9c72e1e909ef1`. The owner approved
  this rewrite on 2026-11-07 at 21:40 Europe/Warsaw, and approved
  `git push --force-with-lease`. No merge. The Snyk draft was not
  posted. The pull-request body was not edited. #124 was not
  touched. The published tip before the rebase was
  `46ca45e5e62fbe0027ea12082b42804bbc27a8c8`. Code review of that
  commit approved the docs delta only. That is not integration
  approval.
- Conflicts: the skill commit conflicted in
  `docs/development-journal.md`. The Snyk-note commit conflicted
  in `docs/work-state.md`. The two later docs commits replayed
  cleanly. Both sides stayed. The journal is newest first: this
  entry, then the #125 entries from 2026-11-07 and 2026-11-05,
  then master's #104 entry, the #33 entry, the price-bar
  entries, and the older #106 entry. Master's work-state
  sections stay under the #125 section. The branch's old
  `da6579d` work-state snapshot was not laid over those
  sections, because it still said #106 was in review and master
  already records #106 as merged. Skill files,
  `skills-lock.json`, and the `.claude` symlink are the same
  blobs as before the rebase. `computedHash` was not recomputed
  and is not claimed to match the tree.
- Verification: no `.env`. `DATABASE_URL` and `SECRET_KEY` unset.
  Dependencies installed from `requirements-dev.lock` with
  `pip --require-hashes` into a local `.venv`. CI pytest command
  on local SQLite 3.45.1: 2060 passed, 252 deselected, coverage
  97.00%. Personal-path `git grep` exited 1 with no matches.
  Validator self-tests, both files in one Node run: 65 pass, 0
  fail. No local PostgreSQL, so the integration tests were not
  run on this machine. No live market-data calls. No Python
  files changed, so black, isort, and flake8 were not run.
- AI model: Grok 4.7. The owner reported usage at 45.5%, under
  the 80% gate. This session did not read the usage meter, so
  no second percentage is recorded.
- Time tracking (UTC): 2026-11-07, after 20:40.
- Next: GitHub Actions on this rebased head, SQLite and
  PostgreSQL. Do not merge. Do not post the Snyk draft. #124
  is a later rebase, not this one.

## 2026-11-07 - Correct the W011 boundary wording

- Scope: code review of the unpublished W011 draft, not a new
  audit. The review's five notes are applied to that draft,
  which stays outside the repository and is not posted. The
  same inaccurate claims were in tracked docs, so this commit
  corrects those sentences. No application code. Skill
  files and `skills-lock.json` were not edited. `computedHash`
  was not recomputed, and this entry does not claim that the
  hash matches the tree. No rebase, amend, force-push, or merge.
  The commits `42d8dd7` and `8127763` stay as pushed.
- What was wrong. The draft called the boundary "content the
  model did not write" and listed repository files and tool
  results as that boundary. W011 is exposure to untrusted
  public or user-generated content. Repository files, tool
  results, and text derived from the model remain data, including
  on an owner-controlled checkout. The draft also treated the
  skill's prohibitions as something that narrows an injected
  action. Those lines are behavioral instructions, not an
  enforced sandbox, and they do not constrain the agent's other
  tools. `AGENTS.md` said a file edit would differ from the
  recorded hash. The hash was not recomputed, so the docs now
  say the files and the lock were left unchanged and make no
  match claim. The Windows note now states the three facts
  separately: `core.symlinks=false` writes a text file, Git
  probes symlink support, and Windows needs that support enabled
  plus Developer Mode or `SeCreateSymbolicLinkPrivilege`.
- The byte comparison, static scan, validator self-tests, and
  the "no secret was read" line in the earlier entry are the
  implementation session's checks. Code review of the public
  Snyk page is a separate check. This commit does not call the
  draft a review approval or a merge approval.
- Verification: personal-path `git grep` on this tree exited 1
  with no matches. pytest is still not installed. The full suite
  was not run. No live market-data call.
- AI model: Grok 4.7. The usage meter is still not readable
  here. No new percentage is recorded.
- Time tracking (UTC): 2026-11-07, follow-up from 08:44.
- Next: the owner decides whether to post the revised draft
  and whether to approve a rebase onto `c051ced`. Do not merge.

## 2026-11-07 - Wording on the #125 work-state

- Scope: code review of the docs delta at `42d8dd7` on pull
  request #125. That review approved the delta only, not
  integration and not merge. The work-state personal-path
  note and the draft-location note are corrected, and the
  blocker line records that delta-only approval. No application
  code. The skill
  files and `skills-lock.json` were not edited. No rebase,
  amend, force-push, or merge. The Snyk draft was not posted
  and the pull-request body was not edited. #124 was not touched.
- The personal-path sentence still said the `git grep` result
  would be recorded after the command was run. The Snyk journal
  entry below already records that command: exit 1, no matches.
  The work-state now uses that past result.
- The work-state named a machine-local draft path. That path is
  removed. The draft stays outside the repository until the
  owner decides whether to post it.
- Verification: the same personal-path `git grep` exited 1
  with no matches. `python3 -m pytest` is still unavailable, so
  the full suite was not run. No live market-data call.
- AI model: Grok 4.7. The usage meter is still not readable
  here. No new percentage is recorded.
- Time tracking (UTC): 2026-11-07, follow-up from 08:43 to 08:44.
- Next: the owner decides on the draft comment and on a rebase
  onto `c051ced`. Do not merge.

## 2026-11-07 - Snyk W011 check for the security-audit skill

- Scope: pull request #125 only, on `chore/security-audit-skill`.
  Started from the published head `ee12345`. No application code.
  The twenty upstream skill files and `skills-lock.json` were not
  edited. The owner has not approved a rewrite of published
  history, so this branch was not rebased onto `origin/master`,
  not merged with master, and not force-pushed. No pull-request
  comment, review, or body edit was posted. Pull request #124
  was not touched.
- Live master, read from GitHub on 2026-11-07: `origin/master`
  is `c051ced1d909278cb2c0aee897e9c72e1e909ef1`. #107 is merged
  (merge commit `25af8c20786724caf2dc86503496b15e792584ce`).
  #104 is merged (merge commit `c051ced`). Before this entry,
  `git merge-tree` of this branch with that master conflicted
  only in `docs/development-journal.md`. Master has also
  rewritten `docs/work-state.md` since `da6579d`, and this
  commit edits that file, so a later rebase has to resolve both
  documents. `AGENTS.md` was not changed on master.
- Snyk label, fetched from the skills.sh detail page
  (https://www.skills.sh/cloudflare/security-audit-skill/security-audit/security/snyk):
  UI label Warn, risk level MEDIUM, one issue, code W011, title
  "Third-party content exposure detected (indirect prompt
  injection risk)." Evidence text: "Third-party content exposure
  detected (medium risk: 0.30). The security audit skill monitors
  and ingests external codebases, issue bodies, tool responses,
  and retrieved documents via AI/LLM hunting agents and RAG
  pipelines." The page says audited Sep 15, 2026, 07:23 AM.
- What W011 is: Snyk Agent Scan v0.5.x `docs/issue-codes.md`
  lists W011 under Vulnerable Skills, not under Compromised
  Skills. The heading is "Exposure to untrusted third-party
  content", severity medium, and the text is indirect prompt
  injection from public or user-generated content. The v0.6
  name for that class is `third_party_content_exposure`. The
  v0.6 risk doc uses scores 0–1000 and shows Medium as 300.
  That band is not the `0.30` figure in the skills.sh evidence
  sentence. This entry does not treat them as one measurement.
  W011 is not, by itself, a malware or CVE label. The same-day
  catalog page showed Gen (Agent Trust Hub) Pass, Socket Pass,
  and Snyk Warn. The Socket detail page says Pass and does not
  show an alert count. `.../security/gen` returned HTTP 404.
  The 2026-11-05 installer words "Safe", "0 alerts", and
  "Med Risk" were not reproduced; `npx skills` was not re-run.
- Installed tree: all 20 files under
  `.agents/skills/security-audit/` are byte-identical to
  `cloudflare/security-audit-skill` commit
  `c1c8a8c1471069fb0e188eeaff69b8e8db6564a8` ("Clarify guidance
  and full audit modes"), path `skills/security-audit/`.
  `skills-lock.json` still records `computedHash`
  `98b97aad2873b3b9a8e064007c25e7827b493ba27fda8bfbdb41dab586767973`.
  That hash was not recomputed with the skills CLI.
- Validators: `validate-findings.cjs` requires `fs`, `path`, and
  `util`. `validate-coverage-ledger.cjs` requires `node:fs`,
  `node:path`, and `node:util`. Each opens its input with
  `O_RDONLY | O_NOFOLLOW | O_NONBLOCK` and uses `process.exit`
  for the CLI status. A static scan of those two files found no
  `child_process`, no network client, and no file-write call.
  The `*.test.cjs` files do spawn Node and write temporary
  fixtures. Self-tests on Node v22.23.4: `validate-findings.test.cjs`
  34 pass, 0 fail; `validate-coverage-ledger.test.cjs` 31 pass,
  0 fail. No live market-data call and no secret was read.
- Decision: document W011. Do not patch the skill to clear the
  label. W011 names exposure to untrusted public or
  user-generated content. Repository files, tool results, and
  text derived from the model remain data. An owner-controlled
  checkout does not make that data a trust boundary. Guidance
  mode and the skill's execution wording are instructions to
  the agent. They are not an enforced sandbox. They do not
  prevent an injected action, and they do not constrain the
  agent's other tools. `AGENTS.md`
  now says the six-phase audit and its artifacts wait for an
  explicit owner request, that usage is checked first, and that
  an unavailable meter is not a made-up number. It also records
  that `core.symlinks=false` checks the Claude Code path out as
  a text file, that Git probes symlink support, and that Windows
  needs that support enabled plus Developer Mode or
  `SeCreateSymbolicLinkPrivilege`.
- The draft pull-request comment was written for the owner and
  was not posted. It is not part of this commit.
- Verification: `python3 -m pytest` could not collect
  `tests/test_secure_config.py` because this environment has no
  pytest module, and that test imports the application. The check
  inside `test_tracked_files_have_no_personal_machine_paths` was
  run directly: `git grep -n -E` for the same personal-path
  pattern, exit 1, no matching lines. No `.env`. `DATABASE_URL`
  and `SECRET_KEY` were unset. The full pytest suite was not run.
  No Python behaviour changed. No live market-data call.
- AI model: Grok 4.7. The account usage meter was not readable
  in this session. The owner reported 36.3% at the start, with
  a stop gate of 80%. No later meter reading was taken, so no
  second percentage is recorded.
- Time tracking (UTC): 2026-11-07, one session, started 08:35.
- Next: the owner approves or rejects a rebase onto `c051ced`
  before this branch can merge cleanly. The owner also approves
  the draft comment before anyone posts it. Do not merge. This
  note is not a code-review approval.


## 2026-11-07 - Rebase REVIEW.md onto master c051ced (#124)

- Scope: rebase `docs/review-md` onto `origin/master` `c051ced`.
  The owner approved this rewrite in Developer chat on 2026-11-07
  at 21:40 Europe/Warsaw. No merge. No new pull request. Refs
  #102. #102 stays open. Pull request #125 was not merged in and
  is not the base.
- Before: remote tip `0995fe2`. `origin/master` was `c051ced`
  (#104 merged there). #107 is already `25af8c2` on that master.
- Conflicts: `docs/development-journal.md` on the first commit,
  and `docs/work-state.md` on the review-fix commit. Both sides
  stayed. The 2026-11-05 and 2026-11-04 entries stay above
  master's #104 and #107 entries. Work-state keeps master's
  notes, price-bar, and company-name record. The older
  company-name snapshot from this branch was not restored over
  that record.
- `REVIEW.md` is unchanged by the rebase. A path without
  JavaScript is required. A create POST must not repeat itself.
  A missing `data-plain-fallback` is not that failure. Severity
  stays Critical, Important, and Minor. Pre-existing stays a
  mark, not a fourth label.
- Verification: the diff against `c051ced` is docs only, so
  pytest was not run locally. A script checked that every
  concrete path named in `REVIEW.md` exists and that
  `app/ui/router.py` sets the CSP. No live market-data calls.
  GitHub Actions on this head follows the push.
- AI model: Grok 4.7. The owner reported account usage at 45.5%
  before this rebase. Stop threshold for this session is 80%.
- Time tracking (UTC): 2026-11-07, from 20:51.
- Next: both GitHub Actions jobs on this head. Do not merge.

## 2026-11-05 - REVIEW.md review fixes on pull request #124

- Scope: docs only, on branch `docs/review-md` from `origin/master`
  `da6579d`. The open review on pull request #124 asked for these
  doc fixes. Refs #102. #102 stays open. No new pull request.
- What changed:
  - `REVIEW.md` no longer calls a missing plain-form fallback a
    failure. An action needs a path that works without JavaScript.
    A create POST must not repeat itself. `data-plain-fallback`
    posts the form again after an HTMX error, so a create must not
    carry it. That matches the #104 M1 fix: note and thesis creates
    dropped the attribute so a 500 after the commit cannot store
    the row twice.
  - Severity is Critical, Important, and Minor, the labels in #102.
    Critical is the failure list and blocks. Important is another
    bug a user or the stored data would hit, or a behaviour change
    with no test, and it blocks. A minor never blocks, however many
    there are; the reviewer reports the three most useful. The
    article's Nit is Minor. Pre-existing stays a mark on a finding
    this pull request did not cause. It is not a fourth severity,
    and it does not block this pull request.
  - The 2026-11-04 entry below no longer says a pull request is not
    open. Pull request #124 is open.
  - `docs/work-state.md` now describes this pull request. The #106
    section records that #106 merged at `da6579d`.
- Verification: no Python changed, so pytest was not run. A script
  checked that every concrete path named in `REVIEW.md` exists.
  `app/ui/router.py` still sets the CSP. No live market-data calls.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-11-05, from 20:02.
- Next: GitHub Actions on this head, SQLite and PostgreSQL. Do not
  merge. When Raul merges, the order is #107, then #104, then #125,
  then #124.

## 2026-11-04 - REVIEW.md for pull request reviews

- Scope: a new `REVIEW.md` at the repository root, on branch
  `docs/review-md` from `origin/master` `da6579d`. Docs only. Refs
  #102: the Code Reviewer agent planned there can point at this file
  instead of repeating the rules. `AGENTS.md` Quality Gates now has
  a line that tells agents to read `REVIEW.md` before they review a
  pull request or ask for a review. Cursor, Codex, and Grok read
  `AGENTS.md`, so the line is how they find the file.
- Source: "How the Claude Code team does code review" (Anthropic,
  2026-10-15,
  https://claude.dev/blog/solving-code-review-at-anthropic/). Raul
  asked for a REVIEW.md based on it.
- Decisions:
  - Kept short, as the article advises: what failure looks like in
    this repo (seven cases from AGENTS.md, issue #102, and earlier
    reviews), severity, evidence, paths, rounds, and the summary
    format.
  - The severity labels are the article's: Important, Nit, and
    Pre-existing. A nit never blocks, however many there are; the
    reviewer reports the three most useful and drops the rest. #102 proposes Critical,
    Important, and Minor. #102 should pick one set.
  - From the article: every finding is answered, re-review covers
    only the new diff, and after three rounds the reviewer asks the
    author to rethink the approach. The summary starts with a count
    and says "Nothing to fix." plainly.
  - Paths that always need Raul: migrations, CI workflows, the
    origin check and security headers, config and lock files, the
    collector guard and call budget, and code that sends data to an
    AI model.
  - Also corrected the PR #107 body. It said "does not close #95",
    which GitHub reads as a closing keyword, so merging would have
    closed #95. GitHub's `closingIssuesReferences` for #107 is now
    empty.
- Verification: no Python changed, so pytest was not run. A script
  checked that all 19 paths named in `REVIEW.md` exist and that
  `app/ui/router.py` sets the CSP.
- AI model: Claude Opus 5.5. Account usage was not available in
  this session.
- Time tracking (UTC): 2026-11-04, branch created at 08:06, committed
  at about 08:10. Reading the article and the #107 fix just before
  were not timed.
- Pull request #124 is open on `docs/review-md`. Refs #102. #102
  stays open.

## 2026-11-05 - Cloudflare security-audit skill

- Scope: the `security-audit` agent skill from
  https://github.com/cloudflare/security-audit-skill, on branch
  `chore/security-audit-skill` from `origin/master` `da6579d`. No
  application code changed. Raul ran
  `npx skills add https://github.com/cloudflare/security-audit-skill --skill security-audit`
  and chose to commit it so every agent and checkout gets it.
- What is in the repository:
  - `.agents/skills/security-audit/`: the 20 upstream files,
    unchanged (upstream commit `c1c8a8c14710`, MIT). Codex, Cursor,
    GitHub Copilot, and the other agents that read `.agents/skills`
    find it there.
  - `.claude/skills/security-audit`: a relative symlink to that
    directory, for Claude Code.
  - `skills-lock.json`: source and hash, so
    `npx skills experimental_install` can restore the skill and
    `npx skills update security-audit` can update it.
  - `.agents/THIRD_PARTY_NOTICES.md`: the MIT notice the license
    asks for. It sits outside the skill directory so the recorded
    hash still matches.
- Decisions:
  - Project scope, not global, as in the command Raul ran.
  - Reviewed before install: `SKILL.md` is a defensive audit
    workflow, and loading it gives guidance only. A full audit and
    report files need an explicit request. The two validators
    (`validate-findings.cjs`, `validate-coverage-ledger.cjs`) only
    require `fs`, `path`, and `util`. They make no network calls,
    start no processes, and write nothing. The installed copies are
    byte-identical to the reviewed ones.
  - The installer's risk table said Gen "Safe", Socket "0 alerts",
    and Snyk "Med Risk". The Snyk reason was not looked up
    (details: https://skills.sh/cloudflare/security-audit-skill).
- Verification: the skill files contain no personal paths, so the
  repository-wide `git grep` test in `tests/test_secure_config.py`
  still holds. No `.env`, `DATABASE_URL` and `SECRET_KEY` unset:
  `tests/test_secure_config.py` 52 passed; `pytest --collect-only`
  1921 of 2146 collected, 225 deselected, the same count as on
  2026-10-30. Git stores `.claude/skills/security-audit` as a
  symlink (mode `120000`). No Python changed, so the full suite was
  not run locally.
- AI model: Claude Opus 5.5. Account usage was not available in
  this session.
- Time tracking (UTC): 2026-11-05, install at 08:44, branch and
  pull request after it, about 15 minutes in all.
- Next: Raul reviews the pull request. The REVIEW.md pull request
  (#124) also adds a journal entry at the top. Whichever merges
  second needs a rebase that keeps both entries.

## 2026-10-30 - Review fixes on notes and theses (#104)

- Scope: the Code Reviewer's findings on pull request #104, fixed
  on `feat/notes-theses-33` (rebased onto `origin/master`
  `da6579d`). No new pull request. Frontend only: templates,
  `static/ui.js`, the panel's form helpers, and the catalog.
  Models, schema, migrations, collectors, scoring, and AI adapters
  were not touched. Thesis labels "Dlaczego kupiłem" and "Kiedy
  sprzedam / co złamie tezę" were not changed.
- M1: the note add and the new-thesis post no longer carry
  `data-plain-fallback`. A 500 after the row was stored used to
  post the form again, store a second row, and discard the
  server-rendered 500 panel. Edit and delete stay marked, because
  repeating them does not insert a row. `ui.js` swaps a 500 into
  `#research` only. Other 500s stay unswapped.
- L4: `research_error_key` maps `blank` to `error.required`,
  `too_long` to `error.too_long`, and `control_char`, `bidi`, and
  `surrogate` to their own Polish and English catalog keys. The
  company name still uses `error.invalid` for those three. A form
  POST cannot carry a lone surrogate: UTF-8 refuses U+D800 before
  the request is sent.
- Nits: `dir="auto"` on a thesis title and on note and thesis
  bodies. `load_company`, `not_found`, `see_other`,
  `instrument_id`, and `with_ui_headers` are public. The
  `responseHandling` list in `base.html` ends with the catch-all
  `{"code":"...", "swap":false}`. A 422 from any `/ui` form is
  swapped in by that same list (the `422` rule sits before
  `[45]..`).
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI pytest command on local SQLite 3.45.1: 2036 passed, 238
  deselected, coverage 96.95%. black, isort, and flake8 passed on
  the changed Python files. No live market-data calls. No local
  PostgreSQL. GitHub Actions on this head follows the push.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, one session.
- Next: both GitHub Actions jobs on this head. #104 stays in
  review. Do not merge.
- Delta, 2026-11-05: a 500 swaps into `#research` only when the
  answer carries `HX-Research-Panel: 1`, set on the
  `ResearchStorageError` panel. An unmarked 500 is not swapped.
  `repeatWithoutHtmx` returns when the element is detached, so a
  swapped edit or link is not repeated. The shared panel helpers
  live in `tests/ui_html.py`. CI command on local SQLite 3.45.1:
  2037 passed, 238 deselected, coverage 96.95%.
- Rebase, 2026-11-07: onto `origin/master` `25af8c2` (#107).
  Conflicts were only in `docs/work-state.md` and
  `docs/development-journal.md`. Both sides stayed. No code
  conflict. Thesis labels and the N1/N2 fixes stayed. CI command
  on local SQLite 3.45.1: 2060 passed, 252 deselected, coverage
  97.00%. black, isort, and flake8 passed on this branch's Python
  files. No live market-data calls. Do not merge.

## 2026-10-29 - Notes and theses on the company page (#33)

- Scope: N1, the HTTP API and the `/ui` part of #33 (the tables and
  repositories merged in #91). Design
  `docs/superpowers/specs/2026-10-28-notes-theses-design.md`, decided
  with Raul on 2026-10-28; plan
  `docs/superpowers/plans/2026-10-28-notes-theses.md`. Ten tasks, run
  with subagent-driven development, each reviewed by a fresh reviewer:
  1. revision `0008` adds `theses.closed_at` (closed rows get their
     `updated_at`);
  2. startup refuses a `theses` table without `closed_at` and names
     the Alembic commands;
  3. a failed note or thesis insert is `ResearchStorageError`;
  4. the JSON API under `/api/v1/instruments/{instrument_id}/notes`
     and `/theses`;
  5. note and thesis times in Polish time (`Europe/Warsaw`, 24-hour
     clock) in both languages;
  6. HTMX swaps a 422, marked links fall back to a plain request, and
     a stale `autofocus` is cleared;
  7. the sticky-note button beside the heart and the read-only panel;
  8. note forms: add, edit, delete, and the "Nowa notatka" draft kept
     across panel actions;
  9. thesis forms: add, edit, close, reopen, and delete;
  10. the company delete warning names notes and theses, persistence
      tests, docs, and the Chrome check.
- Decisions with Raul (2026-10-28): a sticky-note icon with a count,
  as in DEGIRO; a panel under the company name without a reload;
  plain text with line breaks; theses above notes, closed theses
  folded; the fields "Tytuł", "Dlaczego kupiłem", and "Kiedy sprzedam
  / co złamie tezę"; one-click close with a closing date, and reopen;
  a +20% target is plain text (reminders are #58, trade comments
  #103).
- Decisions by Claude (in the spec; Raul can overrule): every panel
  action re-renders the panel and has a GET URL for the same state; a
  validation error is a 422 with HTMX and without; every panel form
  and link repeats a failed request without HTMX; delete asks inline
  and is a hard delete; notes sort by creation; one focus table; item
  buttons name their item; a "too long" error names the limit and
  there is no `maxlength`; an unchanged edit stores nothing.
- Controller rulings (all of them are in the task ledger). These
  changed the plan:
  - P1: an HTMX panel answer carries three out-of-band elements, the
    button form and both language inputs. The plan named one.
  - P2: "Anuluj" on the new-thesis form takes the id of "+ Nowa teza",
    so the focus returns there. Task 10 added `#research` to its href
    only. Every panel link's `hx-get` is its href without the
    fragment, because HTMX scrolls to a fragment in `hx-get`.
  - P3: every storage failure is a 500 with "Nie udało się zapisać.
    Spróbuj ponownie." in that form's focused error summary. A failed
    close or reopen got its own form kind.
  - P7: `static/ui.js` loads a same-page fallback without its
    fragment, because a fragment-only navigation sends no request.
  - Task 2: the plan's date for `alembic stamp 0007` was wrong. The
    docs map a file to `0005`, `0006`, or `0007` by when each revision
    reached master. Four old E501 lines in `init_db.py` were fixed.
  - Task 7: a closed card shows "zamknięta {date}" as its status
    badge. One builder makes every panel state URL (done in Task 8).
  - Task 8: `build_panel` lost the plan's `state_path` parameter.
    `errors_from_validation` gained `key_for` instead of a second
    copy. The panel error summaries have no `role="alert"`. One helper
    re-renders every 422 and 500 (done in Task 9).
  - Task 9: one `static/ui.css` rule spaces the thesis action row like
    the note row. The EN label became `Close thesis "{title}"` (WCAG
    2.5.3), applied in Task 10.
  - Task 10: the final whole-branch review runs after this task, as a
    multi-reviewer workflow. HANDOFF records 2026-10-29.

  Rulings that kept the plan: P4 (a thesis created closed takes
  `closed_at` from the Python clock), both API routers in
  `app/api/research.py`, and the closed list unfolded when the focus
  names a closed thesis. P5 and P6 set the process: the git-ignored
  `demo/` directory stays, and the models follow the owner's model
  rule.
- Accepted costs:
  - an unsent "Nowa notatka" draft is lost when any panel action falls
    back to a full page;
  - a duplicate note is possible after a lost answer, including when
    only the refresh after a commit fails;
  - SQLite reuses a deleted top id, so a stale form can reach a newer
    note. This is pre-existing and app-wide, and deferred to a
    follow-up;
  - without JavaScript, or after a fallback, an action on a closed
    thesis ends on the spec's fixed 303 target with the closed list
    folded;
  - after a mouse close or reopen in Safari or Firefox on macOS, the
    focus is expected to fall to the page, because the id restore
    needs a focused button (expected from those browsers' click-focus
    behaviour; not driven, only Chrome was). Deferred to an app-wide
    follow-up (FU2 in `docs/work-state.md`);
  - after a language switch, or a link that fell back to a plain
    request, the address bar keeps the inline form's URL, and later
    HTMX panel actions do not change it. A reload can then open the
    edit form again, or show the research 404 when that item has been
    deleted since. Its back link returns to the panel in one click.
    `HX-Replace-Url` would fix the address bar, but it would also need
    HTMX's history cache turned off, so that note text is not
    snapshotted into `localStorage`.
- Task 10 tests: the warning test and the changed label and href
  assertions failed first. The two persistence tests
  (`test_notes_survive_data_and_price_refresh`,
  `test_notes_survive_a_new_engine_on_the_same_file`) passed at once,
  because they pin behaviour that already held. Four throwaway mutants
  (a refresh that deletes or rewrites research, an insert that is
  never committed) each made them fail.
- Final whole-branch review (2026-10-30, a workflow of four lenses:
  spec and rulings; data, migration and API; UI, HTMX, accessibility
  and security; tests and docs): "With fixes", no Critical or
  Important finding. Five Minor fixes came before the pull request:
  - F1: "Anuluj" on an edit form or a delete question whose item
    another tab had deleted left no `autofocus`, so the focus fell to
    `<body>`. The panel heading now takes it. The new test cases
    failed first (no `autofocus` in the answer). Three throwaway
    mutants (closed theses left out, the guard for a missing `focus`
    dropped, the old behaviour) each made the UI suite fail;
  - F2: a thesis update with the stored texts still moves
    `updated_at`, pinned like its note twin. The test passed at once,
    and a throwaway mutant that skips unchanged texts in
    `ThesisRepository.update` made it fail, and only it;
  - F3: docstrings and `docs/api-demo.md` that contradicted the code:
    a thesis the API creates closed, the company delete cascade, and
    the one `ResearchStorageError` case that is not rolled back;
  - F4: the follow-up issues FU1 to FU7, listed in
    `docs/work-state.md` but not filed (filing waits for the owner's
    approval), and corrections to work-state and this entry;
  - F5: a no-break space in "Najwyżej 10 000 znaków.", as the app
    writes Polish thousands. The five assertions failed first.
- Verification: no `.env`, local SQLite 3.54. CI pytest command at the
  final head: 1984 passed, 3 failed (the two `0006` float boundary
  tests, and `test_run_demo` because a local `demo/` directory
  exists), 234 deselected, the 2 known `SAWarning`s, coverage 96.88%.
  Nothing was skipped, so `tests/test_ui_js.py` ran (node 22 on the
  local `PATH`). black, isort, and flake8 passed on the changed Python
  files. The new `docs/api-demo.md` curl block ran as written against
  the demo on a scratch file in Task 10: every request answered as
  documented. Not run locally: the PostgreSQL job (no server).
  GitHub Actions on pull request #104 later succeeded for SQLite
  and PostgreSQL, on the head before the review fixes.
- Chrome check (claude-in-chrome; the real demo on a scratch SQLite
  file; mouse and keyboard; Polish, then English): open and close the
  panel; add, edit, and delete notes; add, close, reopen, edit, and
  delete theses; 422s on the note add, the thesis add, and a thesis
  edit; a draft and its 422 error kept together while an edit form
  opened; the stale-tab 404 (a note deleted in a second tab, then
  "Zapisz"); a network error with the server stopped; the data after
  a restart with `--keep`; PL/EN with the panel open; the delete
  warning in both languages. `document.activeElement` matched the
  focus table after every step. The console showed nothing for the
  422s, HTMX's one "Response Status Error Code 404" line for the 404,
  two HTMX lines for the network error, and no CSP violation or
  uncaught error. One observation for the final review: opening
  "+ Nowa teza" puts the focus on "Anuluj" for about 25 ms before the
  title field takes it. The check also found that a `#research` in
  the new-thesis "Anuluj" `hx-get` made HTMX scroll the panel to the
  top of the window. After the fix, which keeps the fragment out of
  `hx-get`, Chrome showed the scroll position kept and the focus back
  on "+ Nowa teza".
- Chrome check of F1 (the demo on a scratch SQLite file, two tabs): in
  tab A, note 2's edit form was open; tab B deleted note 2 through the
  panel; in tab A, "Anuluj" by keyboard left `document.activeElement`
  on the panel heading (`h2#research-title`), without a page load.
  The same held for a thesis delete question, with a mouse click on
  "Anuluj" after tab B deleted that thesis, and for a plain load of
  `/ui/companies/1/research?focus=note-2`. No CSP violation, uncaught
  error, or console message.
- AI model: Claude Opus 5.5 for the controller, the implementers, and
  the fix wave; the task reviewers ran on Opus at effort xhigh, and
  the final whole-branch review ran on Claude Opus 5.5 (Ruling P6).
  Account usage was not available in this session.
- Time tracking (Europe/Warsaw): design and plan on 2026-10-28, 13:16
  to 14:39. Execution from 2026-10-29 09:02 to the Task 10 commit on
  2026-10-30 (see `git log`). At about 12:10 the controlling session
  lost its terminal view in IntelliJ; a new session took over from the
  ledger at about 12:20, while Task 7 was being implemented. From
  about 16:05, Task 10's tool calls came back hours apart (19:55,
  00:12, 05:29), for a cause the session could not see. pytest timed
  the last CI run at 129 s while it spanned over an hour on the wall
  clock, which suggests the machine was asleep. The restart, PL/EN,
  and warning checks, the work-state and journal edits, the last CI
  run, and the commit came after that. Per-task commit times are in
  `git log`. On 2026-10-30 the final review ran after the Task 10 fix
  (07:43), and its synthesis was written at 08:21. The fix wave ran
  from about 08:23 to its last commit (see `git log`).
- Next: pull request #104 is open and in review. The review fixes
  are the entry above. Follow-up issues are still not filed.

## 2026-10-30 - Review lows on the price-bar follow-ups (#95)

- Scope: Code Reviewer lows on PR #107, on top of the rebase
  onto `origin/master` `da6579d`. No new rebase in this commit.
  Refs #95.
- What changed: `remember_skip` (renamed from `_remember_skip`)
  holds a module-level `threading.Lock` around the check, the
  insert, and the eviction. The cap stays 1024 and the oldest
  id is still the one dropped. Sixteen threads inserting 200
  new ids each finish with no exception and at most 1024 keys.
  The test sets a 1e-9 thread switch interval. Removing the lock
  made that same test fail with `RuntimeError` and `KeyError`.
  The lock was put back. Ten runs at the default interval, also
  without the lock, stayed green, so the short interval is what
  makes the race show up. Currency samples now include `ſSD`,
  `ÜSD`, and `USD\n` on SQLite and PostgreSQL. `normalize_currency`
  already rejected them (`isascii` and the three-letter pattern),
  so the rule was not changed. A refresh whose `upsert_many`
  raises `ValueError` is HTTP 400.
- For a Java developer: the lock is a private `synchronized`
  block around the whole update. `dict` is not a concurrent
  map. Two threads can both read the oldest key and then both
  call `pop`, and the second `pop` is `KeyError`.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 14:25 to 14:45.
- Next: both GitHub Actions jobs on this head. Do not merge.

## 2026-10-30 - Rebase #106 and two review lows

- Scope: rebase `cursor/ui-company-name-clean-text-86` onto
  `origin/master` `67974c5` (PR #108 merged). Conflicts were only
  in `docs/work-state.md` and `docs/development-journal.md`. Both
  sides stay. The journal is newest first: the #108 entries, then
  this feature's entry, then 2026-10-27. Work-state says #108
  merged and #106 is in review. No production code changed in
  this round. Refs #86.
- Review lows, tests only. A company stored earlier with RLM
  (U+200F) still renders on the detail page and the edit form.
  Posting that name back is 422 `error.invalid`, because LRM,
  RLM, ALM, U+206A–U+206F, and tag characters are `bidi` and the
  edit form re-sends the name. A 422 for
  `<script>x</script>` plus U+202E contains `&lt;script&gt;` and
  does not contain `<script>x`.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI pytest command on local SQLite 3.45.1: 1921 passed, 225
  deselected, coverage 96.47%. The two new tests passed. black,
  isort, and flake8 passed on `tests/test_ui_forms.py`. No live
  market-data calls. No local PostgreSQL.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 30 minutes, from 14:05.
- Next: GitHub Actions, SQLite and PostgreSQL, on the rebased
  head. Do not merge.

## 2026-10-30 - Lock the batch default source against SQL order

- Scope: QA Low and nit on PR #107 at `0975776`. Tests and one
  dead branch. No rebase. No Alembic revision. Refs #95.
- What changed: `recent_closes_for` is given grouped rows whose
  SQL order would pick `[IAC-DEMO-V2]`. The page path still
  returns `fake` and that source's close. The `if source is not
  None` branch in `_default_sources_for` is gone. Each group
  already has a row, and `_pick_default` returns None only for
  an empty list.
- Mutation, reverted: `ORDER BY source DESC` and keep the first
  row per instrument. The new test failed with
  `{1: '[IAC-DEMO-V2]'}` instead of `{1: 'fake'}`.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 14:05 to 14:25.
- Next: both GitHub Actions jobs on this head. Do not merge.

## 2026-10-30 - One default-source helper after rebasing onto #108

- Scope: rebase `cursor/price-bar-followups-95-ce0a` onto
  `origin/master` `67974c5` (PR #108). No merge commit. Then one
  helper, `_pick_default`, so the default-source rule is not
  written twice. No Alembic revision. `app/ui` was not edited.
  Refs #95. The issue stays open.
- Conflicts: `price_bar_repository.py` auto-merged, keeping
  `recent_closes_for` / `_default_sources_for` and the #95
  write path. `docs/work-state.md` now says #108 is merged and
  #107 is in review. The journal keeps the #108 entries and the
  #95 entries, newest first.
- Decisions: `_pick_default(pairs)` takes `(source, retrieved_at)`.
  Empty is `None`. The newest instant wins. A tie is Python
  `max`, so `fake` beats `[IAC-DEMO-V2]`. `_default_source` and
  `_default_sources_for` both call it. The queries stay as they
  were.
- For a Java developer: this is one package-private method
  instead of two copies of the same `if`. A later time wins
  before the name is compared, the same as sorting a
  `Comparator` on time and then using `String.compareTo` only
  for the rows that share that time.
- Verification: no `.env`. `DATABASE_URL` and `SECRET_KEY` unset.
  No live market-data calls. SQLite 3.45.1 CI command: 1899
  passed, 233 deselected, coverage 96.46%. Local PostgreSQL
  16.15 integration suite: 233 passed, 1899 deselected.
  `test_pick_default_tie_is_fake_and_empty_is_none` passed,
  and the existing tie and `recent_closes_for` tests passed.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 10:20 to 10:40.
- Next: both GitHub Actions jobs on this head. Do not merge.

## 2026-10-30 - Test locks for the price-bar follow-ups (#95)

- Scope: QA on PR #107 at `f4bf55b` did not approve. The behaviour
  stays. This commit only locks it. Same branch
  `cursor/price-bar-followups-95-ce0a`. No Alembic revision.
  `app/ui`, `templates/`, and `static/` were not edited. The pull
  request still says Refs #95.
- Decisions: the skip-log cap test no longer patches the limit.
  It asserts `_MAX_LOGGED_SKIP_IDS == 1024`, fills 1024 ids, and
  checks that the 1025th drops only id 1, which then logs again.
  Refresh `bar_count` is locked with an HTTP test: a stub
  collector returns the same day twice, the response is 200,
  `bar_count` is 1, and GET has that many rows with the later
  price. The tie test feeds `_default_source` pairs whose SQL
  order (brackets ignored, case folded) picks `[IAC-DEMO-V2]`.
  Python `max` still returns `fake`. C.UTF-8 cannot show that
  split, so the test does not use a database collation. A bad
  currency on a discarded earlier duplicate stays accepted when
  the last copy is valid. That sentence is in `docs/demo-data.md`
  and `docs/api-demo.md`, with the `bar_count` rule. `ZAc` is
  stored unchanged, next to `GBp`. Each bad currency is its own
  pytest case (`ids=`).
- For a Java developer: `@pytest.mark.parametrize` is JUnit's
  `@ParameterizedTest`. `ids=` is the name in the report, so
  `None` and `usd ` are not one loop failure. The tie stand-in
  is a fake query object. Production code calls `.all()` and
  then `max`. A version that `ORDER BY`s and takes the first row
  hits the fake's other order and gets the demo marker.
- Verification: no `.env`. `DATABASE_URL` and `SECRET_KEY` unset.
  No live market data. SQLite 3.45.1. CI command: 1893 passed,
  232 deselected, coverage 96.42%. Local PostgreSQL 16.15
  integration suite: 232 passed, 1893 deselected. Mutations,
  then reverted:
  cap 1025 failed (`1025 == 1024`); cap 1023 failed
  (`1023 == 1024`); `bar_count=len(payload)` failed (`2 == 1`);
  `_default_source` without Python `max` returned
  `[IAC-DEMO-V2]` instead of `fake`. black, isort, and flake8
  passed on the changed Python files.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 10:03 to 10:20.
- Next: both GitHub Actions jobs on the new head. Agents do not
  merge. #95 stays open.

## 2026-10-30 - QA Lows on the watchlist batch read

- Scope: QA approved pull request #108 at `35847c5` with Lows.
  Tests and docs only. No production behaviour change. No rebase:
  `origin/master` was still `3c40413`.
- What changed: an equivalence test with six closes per instrument,
  inserted out of date order, interleaved across two instruments,
  a newest close that does not parse, and a newer bar on source
  `stale` in EUR. Empty page and a barless row have fixed
  statement counts. PostgreSQL asserts 5 statements, not `<= 8`.
  The company id is in the batch-versus-per-row failure message.
  The warning is described as a scoped ignore.
- Mutations, each reverted, against
  `test_recent_closes_for_matches_a_long_series_inserted_out_of_order`.
  `limit=5` failed: company 1 kept a previous close of 2026-08-31;
  `recent_closes` has no previous, because it only reads two bars
  and drops the unreadable newest one. `order_by` id ascending
  failed: the rank SQL no longer orders by `bar_date DESC`, and
  the lowest ids are the June and August bars, so the latest close
  became 2026-08-03 instead of 2026-09-14. Partition by
  `instrument_id` only failed the statement check. The closes
  still matched, because the WHERE already keeps one source per
  instrument. That is why the test also requires `PARTITION BY`
  to name `price_bars.source`.
- For a Java developer: `row_number() OVER (PARTITION BY ...)` is
  an analytic function. `PARTITION BY instrument_id, source` is
  the grouping key, like numbering rows inside each pair rather
  than inside the instrument alone. `ORDER BY bar_date DESC` with
  a cutoff of 2 is `LIMIT 2` after that order. Sorting the same
  rows by the surrogate id instead follows insert order, which
  this fixture deliberately does not match the session date.
  `warnings.catch_warnings` is still only a scoped ignore.
- Verification: the three mutations failed as above and the file
  was restored. The new tests then passed. black and flake8
  passed on the changed test files. No live market-data calls.
  GitHub Actions run 41038673557 on test commit `6a85f86`:
  SQLite and PostgreSQL both success. The PostgreSQL job accepted
  the exact count of 5.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 40 minutes, from 10:04.
- Next: GitHub Actions on this docs commit. Do not merge.

## 2026-10-30 - Watchlist query batch and ticker-index warning

- Scope: two follow-ups from the watchlist page review, on
  `origin/master` `3c40413`. No issue, so the pull request says
  Refs and does not close anything. (1) `GET /ui/watchlist` loaded
  each company and each price series on its own. (2) CI printed an
  `SAWarning` from the SQLite notes and watchlist autogenerate
  tests. Templates, static files, and Alembic revisions were not
  changed. PR #104, PR #106, and the functions PR #107 edits
  (`upsert_many`, `_default_source`) were left alone.
- What changed: `WatchlistRepository.list_items(with_company=True)`
  and new `PriceBarRepository.recent_closes_for`. The page calls
  those. `upgrade_head_over_create_all` in `tests/company_migration.py`
  wraps the two autogenerate upgrades.
- Decisions: the batch method is additive. It repeats the default
  source rule (latest `retrieved_at`, then the source name that
  sorts last in Python) instead of calling `_default_source`, so a
  rebase onto PR #107 does not have to merge that function. The
  API list does not pass `with_company`, so its SELECT stays a
  single table. The warning is a scoped ignore in the test helper,
  not a fix and not a weaker `-W error::DeprecationWarning`.
  `upgrade_head` on a `create_all` database still emits it. Any
  other `SAWarning` during the wrapped upgrade is an error.
- For a Java developer: a lazy `item.company` is the ORM default,
  the same idea as a JPA association that is not `JOIN FETCH`.
  Touching it in a loop is the N+1. `joinedload` is that JOIN
  FETCH. The company is many-to-one, so the join does not duplicate
  watchlist rows. `recent_closes_for` replaces the per-row queries
  with three statements. The second uses `row_number() OVER
  (PARTITION BY instrument_id, source ORDER BY bar_date DESC)`, a
  window function: the database numbers rows inside each group and
  we keep numbers 1 and 2. That is one round-trip for every
  instrument, not a loop of `LIMIT 2` queries. The sparkline dates
  are computed in Python (`latest - 92 days`) so SQLite and
  PostgreSQL do not need different date SQL. `warnings.catch_warnings`
  is a try-with-resources for the warning filter list: the ignore
  rule exists only inside the `with` block. `filterwarnings` matches
  the start of the message as a regular expression.
- The warning, exact text: `SAWarning: Skipped unsupported reflection
  of expression-based index uq_companies_ticker`. CI on `3c40413`
  (run 40675846004) grouped it under
  `test_autogenerate_against_sqlite_notes_is_empty` and
  `test_autogenerate_against_sqlite_watchlist_is_empty`, and the
  stack line was `contextlib.py:144` `next(self.gen)`.
  Those tests build the schema with `create_all`, which already
  created `uq_companies_ticker` on `upper(ticker)`, then stamp an
  older revision and upgrade through 0006. 0006's
  `op.batch_alter_table("price_bars")` is a context manager. On the
  way out it reflects `price_bars` and, through the foreign key,
  `companies`. SQLAlchemy 2.0.23 cannot reflect an expression index,
  warns, and skips it. A legacy upgrade does not warn: 0007 creates
  that index after 0006. The price-bar copy does not need the
  index. The helper's scoped ignore hides that message only.
  `upgrade_head` itself does not.
- Query counts, SQLite, each row two closes, listener
  `before_cursor_execute` around `GET /ui/watchlist`. Before: 6
  statements for 1 row, 51 for 10 (`5N+1`: the list, then per row
  `max(retrieved_at)`, distinct source, two newest closes, the
  window, and the company). After: 4 statements for both (list
  joined to companies, one grouped source query, one window query
  for the two newest closes, one query for the sparkline window).
- Verification: no `.env`, `DATABASE_URL` unset. CI pytest command
  on local SQLite 3.45.1: 1880 passed, 222 deselected, coverage
  96.40%. The two autogenerate tests also passed with
  `-W error::sqlalchemy.exc.SAWarning`. No local PostgreSQL.
  black, isort, and flake8 passed on the changed Python files.
  No live market-data calls.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 25 minutes, from 09:28.
- Next: GitHub Actions on pull request #108, both jobs, on the
  head commit. Do not merge.

## 2026-10-30 - `/ui` company name uses `clean_text` (#86 remainder)

- Scope: move `normalized_company_name` in `app/ui/form_fields.py`
  onto `app.validation.text.clean_text` (`COMPANY_NAME_MAX` is 255).
  The form maps `exc.code` to catalog keys that already exist:
  `blank` → `error.required`, `too_long` → `error.too_long`,
  `control_char` / `bidi` / `surrogate` → `error.invalid`. No new
  Polish or English string. No template or CSS change. The HTTP
  API still reports a too-long name as Pydantic `string_too_long`,
  because `normalize_name` returns that stripped text and the
  field's `max_length` reports it. Refs #86. The issue stays open.
- Decision: a name made only of combining marks is blank. Mn
  (U+0301), Mc (U+093E), and Me (U+20DD) joined the blank step in
  `clean_text`, which already treated whitespace, Cf, Co, and Cn
  that way. The step stays after surrogate, bidi, and control, and
  before the length check, so a long run of marks is `blank`, not
  `too_long`, and a control before a mark is still `control_char`.
  A letter keeps its mark (`e` + U+0301, `A` + U+093E + U+20DD).
  The form used to reject marks-only names and the API used to
  store them. Both reject them now. Watchlist labels and notes
  share the checker, so a marks-only label becomes null and a
  marks-only note or thesis field is blank.
- Form copy that changed: a control or a bidi mark in the company
  name used to show "this field is required". It now shows "this
  value is not valid". A blank or whitespace-only name still shows
  required. 256 characters still shows too long. `"\n\t"` is a
  control (checked before strip), so the form shows invalid, not
  required.
- Behaviour change for a name already stored: LRM, RLM, ALM,
  U+206A–U+206F, and tag characters are `bidi`. The edit form
  sends the stored name back, so saving that company is now
  422 `error.invalid`. The detail page and the edit form still
  show the name. The API rejects a new name with those characters
  the same way. A test inserts `Saved` plus U+200F past the form,
  checks both pages, and checks the edit POST.
- Left alone: `instrument_type_for_payload` still rejects ASCII
  controls itself (code points under 32, and DEL) so `strip` cannot
  hide a trailing newline and store ETF. Exchange, country, sector,
  industry, website, and description are not on `clean_text`.
- For a Java developer learning Python: `clean_text` takes
  `field` and `max_len` as keyword-only arguments (the `*` in the
  signature). The caller must name them, the way a Java builder
  forces named setters instead of a long positional list.
  `TextValidationError` extends `ValueError`. That is a subclass,
  like a custom exception extending `IllegalArgumentException`.
  `except ValueError` on the API still catches it. The form catches
  the subclass and reads `.code` instead of parsing the English
  sentence. The code-to-catalog map is a dict, the same idea as
  `Map<String, String>`. `unicodedata.category` returns a two-letter
  general category (`"Mn"`, `"Cf"`). Membership in a frozenset is
  an `EnumSet` check. `str.strip` removes Unicode whitespace only.
  It does not remove a zero-width character or a combining mark,
  which is why blank is a separate walk after strip. The old helper
  returned `None` for every failure and threw the reason away.
  Raising keeps the code, the way a typed exception is more useful
  than a null.
- Verification: no `.env`. `DATABASE_URL` and `SECRET_KEY` unset.
  CI pytest command, local SQLite 3.45.1: 1896 passed, 224
  deselected, coverage 96.42%. Two existing SQLAlchemy warnings
  about reflecting `uq_companies_ticker`. The known `0006` float
  boundary failures belong to SQLite 3.54; this machine is 3.45.1,
  so they passed. No local PostgreSQL. black, isort, and flake8
  passed on the changed Python files. No live market-data calls.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 1 hour, plus the QA fix
  round below.
- QA fix round (same day, Grok 4.7, about 40 minutes): the length
  tests followed `COMPANY_NAME_MAX`, so changing that constant
  would not fail them. For a Java developer: that is like writing
  `assertEquals(MAX, input.length())` in a test that also builds
  the input as `MAX + 1`. Both sides move together. The new tests
  write `'a' * 255` and `'a' * 256` and assert `255` in
  `ctx.max_length`. Temporarily setting the constant to 254 failed
  both new tests (255 was rejected: API 422 instead of 201, form
  showed "too long" instead of redirecting). Setting it to 256
  failed both again (256 was stored: API 201 instead of 422, form
  303 instead of 422). The constant was put back to 255 and that
  edit was not committed. `ids=` name the unprintable blank cases.
  The model assertion for marks-only also checks `.field == "name"`.
  Control and bidi names rerender in Polish and English. A lone
  surrogate still cannot be a form POST or an HTML body: encoding
  U+D800 raises `UnicodeEncodeError`, so that case checks
  `error.invalid` and the catalog sentence. `docs/api-demo.md` now
  says a marks-only watchlist label is JSON null, and a marks-only
  note body, thesis title, or thesis body is 422 blank. The same
  CI command after these fixes: 1914 passed, 224 deselected,
  coverage 96.42%. black, isort, and flake8 passed on the changed
  Python files.
- Next: GitHub Actions, SQLite and PostgreSQL, on the fix commit.
  Do not merge.

## 2026-10-30 - Price-bar repository follow-ups (#95)

- Scope: issue #95 items 2, 3, 4, and 5. Item 1 is deferred.
  Branch `cursor/price-bar-followups-95-ce0a` from `origin/master`
  `3c40413`. No Alembic revision (head stays `0007`). `app/ui`,
  `templates/`, and `static/` were not edited. PR #104 and PR
  #106 were not touched. The pull request says Refs #95, so the
  issue stays open.
- Decisions: a repeated `(date, source)` inside one `upsert_many`
  is last-wins. The later bar is stored, whether or not the
  prices match. The list returned has one row per key, in the
  order the key first appeared, so refresh `bar_count` counts
  stored keys. The round-trip check compares that winning bar.
  Before this change the row already held the last price while
  the check still saw the first bar, so unequal duplicates
  failed the batch. A later failure still rolls the whole batch
  back, including the last-wins update. Currency uses
  `normalize_currency` (three ASCII letters, uppercased, except
  `GBp` and `ZAc`). The check runs on the winning bars before
  any row is added. A bad code raises `ValueError` with
  `currency must be exactly three letters` and leaves the table
  as it was. The raise sits outside the `except`, so
  `__context__` does not keep the checker error. A discarded
  earlier copy with a bad currency is not an error when the
  last copy is valid. `_default_source` is one `GROUP BY source`
  with `max(retrieved_at)`. Python then keeps the newest instant
  and `max` of those source names. That `max` compares code
  points, so PostgreSQL's collation cannot let `[IAC-DEMO-V2]`
  beat `fake`. The old second query, which read every bar
  stamped with the winning timestamp, is gone. Skip warnings
  use an insertion-ordered dict capped at 1024. The oldest id
  is dropped and may log once more. The cap bounds memory. It
  is not a promise that each id logs only once for the life of
  the process. The repository and the price route share
  `_remember_skip`.
- Item 1 stays deferred. An unreadable bar is still skipped, the
  GET stays 200, and the body stays a list of bars. No count and
  no header. That visibility belongs to the server phase (#93).
- #98 review nits (a)–(d) stay open. They are not in
  `app/validation/text.py`. (a) and (b) are
  `app/core/validation.py`. (c) is `docs/api-demo.md` plus the
  watchlist repository gate. (d) is an HTTP test. They are listed
  in `docs/work-state.md`.
- For a Java developer: `_last_wins` is a `LinkedHashMap`. The
  key is the date and the source. Python's `dict` keeps
  insertion order, so the first time a key appears we remember
  its slot, and a later copy overwrites that slot. We never
  insert two rows, so the unique constraint does not see the
  duplicate. The round-trip check walks the flushed rows and
  the bars in lockstep (`zip`). Deduping first is what makes
  those two lists the same length. `_default_source` used to
  be two queries, like a `MAX` followed by a second `SELECT`
  of every row at that timestamp. `GROUP BY source` is one
  query and returns one row per source. The winner is still
  chosen with Python `max`, which is `String.compareTo` (code
  points), not SQL `ORDER BY`. The skip log is a
  `LinkedHashMap` used as a set: the value is always `None`.
  `pop` of the first key drops the oldest entry once the map
  passes 1024. A `HashSet` would not know which id is oldest.
  `model_copy(update=...)` builds a new model with one field
  changed and does not mutate the caller's object. Assigning
  `bar.currency` after the model was built does not re-run
  validators (`validate_assignment` is off). That is why the
  repository checks again. Raising inside an `except` chains
  the previous exception onto `__context__`. This repository
  sets a flag and raises after the `except`, which is how the
  other price errors avoid carrying the driver exception.
- Verification: no `.env`. `DATABASE_URL` and `SECRET_KEY` were
  unset. No live market-data calls. SQLite here is 3.45.1, so
  the two `0006` float-boundary failures that show up on SQLite
  3.54 did not appear. CI command from `docs/HANDOFF.md`:
  1885 passed, 227 deselected, coverage 96.42%
  (4620 statements, 136 miss, 1302 branches, 60 partial).
  Two SAWarnings, both pre-existing, from autogenerate tests
  reflecting `uq_companies_ticker`. Local PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`, DSN
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  integration suite: 227 passed, 1885 deselected. black,
  isort, and flake8 passed on the changed Python files.
  `price_bar_repository.py` is covered on every statement
  and branch in that run.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-30, about 09:07 to 09:40.
- Next: both GitHub Actions jobs on the pull request. The run
  id is recorded on the pull request, not in a later commit.
  Agents do not merge. #95 stays open for item 1.

## 2026-10-27 - Watchlist `/ui` page (#96)

- Scope: the UI part of #32. `/ui/watchlist` table and the heart
  toggle on the instrument detail page, with PL/EN strings. Design
  `docs/superpowers/specs/2026-10-27-watchlist-ui-design.md` (approved
  by Raul), plan `docs/superpowers/plans/2026-10-27-watchlist-ui.md`.
  New: `format_price`, `format_change`, `format_day` in
  `app/ui/formatting.py`; `PriceBarRepository.recent_closes` and
  `RecentCloses`; `app/ui/watchlist_view.py` (`WatchlistEntryView`,
  `Sparkline`, `list_entries`); `GET /ui/watchlist`,
  `POST /ui/watchlist/{id}` and `POST /ui/watchlist/{id}/remove`.
- Decisions with Raul: one list now, named lists in #99; table layout;
  a heart icon instead of a text button; change and a trend line per
  row; the AI summary per row is #100 (on request, to save tokens);
  "stale" counts from today, so demo-v2 rows are all stale.
- Decisions by Claude: change is against the previous bar ("Zmiana" /
  "Change"), because demo bars are weekly; the trend covers 92 days
  ending on the latest bar; bars without a close are ignored; the
  price shows 2 to 4 decimals from `Decimal`, and 4 significant
  digits (up to 8 places) below 0.1;
  the row shows the price source and the synthetic badge; a missing
  value is an em dash titled "no data"; colours are CSS classes
  because the CSP blocks `style` attributes; the hidden `from` field
  only chooses between two fixed /ui paths.
- Final review (fresh reviewer, Claude Opus): no Critical. Fixed: the
  heart form sat inside a `<p>`, so browsers put it under the name
  (now a `div`); a change that rounds to 0.00% showed a red arrow (the
  direction now follows the rounded value); a price such as 0.00006
  showed as 0.0001 (prices below 0.1 now keep 4 significant digits).
  Deferred minors are listed on the pull request.
- Code Reviewer pass (fresh reviewer, Claude Opus): ready to merge,
  no Critical or Important. Raul asked to fix three minors in this
  pull request, each with a test that failed first:
  a failed HTMX add or remove (404, 500, no network) did nothing on
  screen, so `static/ui.js` posts a form marked `data-plain-fallback`
  again without HTMX and the browser shows the server's answer (both
  actions are safe to repeat); keyboard focus fell back to the page
  start after a swap, so the heart button has a stable id and the row
  that takes a removed row's place gets `autofocus` (the empty state
  link when the list is empty); every ✕ had the same label, so it now
  names the company ("Usuń {name} z watchlisty"). The remaining two
  minors (trend direction only in colour, duplicated hidden-text CSS)
  stay deferred. `ui.js` was checked in node with a fake `document`;
  no real browser run.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset. CI
  pytest command on local SQLite 3.54.1: 1871 passed, 2 failed (the
  known `0006` float boundary tests), 221 deselected, coverage
  96.39%. Demo-v2 seeded into a throwaway SQLite file and exercised
  through `TestClient`: four hearts, four rows with prices, trend
  lines, stale badges, and sources. black, isort, and flake8 passed
  on the changed Python files. No live market-data calls.
- AI model: Claude Opus 5.5. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-27, about 2 hours including the design
  conversation.
- Verification after the review fixes: same CI command, 1875 passed,
  2 failed (the same `0006` tests), 221 deselected, coverage 96.39%.
- Next: GitHub Actions and QA on the pull request.

## 2026-10-23 - Rebase and merge #98 after #97

- Scope: rebased `cursor/shared-text-validator-222f` (PR #98, Refs
  #86) onto `master` after #88 and #97 merged. The only code
  conflict was the import block in `app/models/database_models.py`:
  both `COMPANY_NAME_MAX` (#98) and `PriceAmount, price_compare`
  (#94) stay. The journal keeps both sides with the newest entries
  on top. `docs/work-state.md` keeps master's version through the
  rebase and is rewritten here. `docs/HANDOFF.md` section 2 now
  lists #97 and #98 as merged, the head as `0007`, and the local
  SQLite 3.54 test issue.
- Decisions: the owner asked to merge #88, #97, and #98. #86 stays
  open for the `/ui` part.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI pytest command, local SQLite 3.54.1: 1823 passed, 2 failed,
  221 deselected, coverage 96.30%. The two failures are the `0006`
  float boundary tests that also fail on a clean `master` with this
  SQLite. Both GitHub Actions jobs run before the merge. No live
  market-data calls.
- AI model: Claude Opus 5.5. Account usage was not available in
  this session.
- Time tracking (UTC): 2026-10-23, about 15 minutes.
- Next: the `docs/HANDOFF.md` queue, starting with #96.

## 2026-10-23 - Rebase #97 onto master and re-chain 0007 onto 0006

- Scope: rebased `cursor/ticker-uniqueness-followups-08b9` (PR
  #97, Closes #92) onto `master` `1d684c6` (after #88 and #94).
  Conflicts: README and `docs/api-demo.md` keep master's
  "run `alembic heads`" wording and add the `0007` paragraph; the
  head-check tests expect the chain `0005` -> `0006` -> `0007`;
  the journal keeps both sides; `docs/work-state.md` was rewritten
  for the merge and keeps both "Open work elsewhere" lists. The
  six commits were kept; squashing them first was not allowed in
  this session.
- Decisions: `0007` revises `0006`. In the `0007` tests every
  `0005` that meant "the revision before `0007`" is now `0006`.
  `test_revision_0006_stores_sqlite_prices_as_text` upgrades to
  `0006` instead of `head`: with `0007` on top, `head` rebuilds
  `companies` on SQLite, and the downgrade to `0005` is refused
  while the test connection holds an open transaction.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI pytest command on local SQLite 3.54.1: 2 failed, the rest
  passed. The two failures are `0006` float boundary tests that
  also fail on a clean `master` with this SQLite (more digits in
  its float-to-text cast). No local PostgreSQL; both GitHub
  Actions jobs run before the merge. No live market-data calls.
  The local `.venv` was synced with `requirements-dev.lock`
  (`python-multipart` was missing).
- AI model: Claude Opus 5.5. Account usage was not available in
  this session.
- Time tracking (UTC): 2026-10-23, about 30 minutes.
- Next: merge #97 when CI is green, then rebase and merge #98.

## 2026-10-23 - Rebase and refresh of the handoff guide (PR #88)

- Scope: rebased `docs/handoff-external-agent` onto `master`
  `5d1eac6` (after #94). The only conflict was the top of this
  journal; both sides were kept. `docs/HANDOFF.md` sections 2 and
  3 were rewritten: #83, #87, #89, #90, #91, and #94 are merged,
  the migration chain is `0001` to `0006`, and the open pull
  requests are #97 and #98. The queue now starts with #96, then
  #33 UI and API, the #86 `/ui` remainder, #95, and #34.
- Decisions: the owner asked to merge #88, #97, and #98 in that
  order and to resolve the conflicts. Docs only.
- Verification: documentation only; tests not run locally. Both
  GitHub Actions jobs run on the pushed head before the merge.
- AI model: Claude Opus 5.5. Account usage was not available in
  this session.
- Time tracking (UTC): 2026-10-23, about 10 minutes.
- Next: rebase and merge #97, then #98.

## 2026-10-22 - Review fixes for the shared text checker (#86)

- Scope: code-review and QA follow-up on the same branch.
  `templates/`, `static/`, and `app/ui/` were not edited.
- Decisions: the 422 handler escapes surrogate characters in
  dict keys as well as values, including a key nested inside
  the body. A missing ticker puts that body in `input`, and a
  raw U+DC00 key used to become a 500. The handler now writes
  `ctx.error` itself: `{code, field}` for `TextValidationError`,
  and `{}` for any other exception, before encoding. A new
  attribute on the exception cannot leak into the contract.
  `clean_text` has overloads: `allow_blank=False` returns
  `str`, and `allow_blank=True` returns `str | None`.
  `WatchlistRepository.add` rejects a label longer than 80
  with `too_long`. The HTTP model still reports
  `string_too_long` first. SQLite would otherwise store the
  long label. Provider fetch strips edge whitespace
  (spaces, tab, CR, LF) from a company name before
  validation, which is what the old name rule did. A LRM or
  other bidi or tag character in a provider name is still a
  502. NEL (U+0085) stays `control_char` even when newlines
  are allowed. `str.splitlines` treats it as a line break, so
  accepting it would let a note forge a log line. Master
  stripped a NEL at the edge. A company name that is only
  U+202E was already 422. A surrogate beside a letter used to
  surface as 500 (`UnicodeEncodeError`), not as a stored name.
  The `/ui` form shows `error.required` for the new name
  rejections because it catches `ValueError`. Mapping
  `exc.code` to a catalog key is the Frontend Developer's
  follow-up. Note and thesis bodies and thesis-breakers now
  reject bidi marks and tag characters. On master only the
  title did. A thesis title's bidi sentence changed from
  `bidi controls` to `hidden or bidi controls`. The England,
  Scotland, and Wales flags use tag characters, so they are
  `bidi` too.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1770 passed, 209 deselected, coverage 96.49% (4191
  statements, 123 miss, 1158 branches, 49 partial).
  Scoped black, isort, and flake8 passed on the Python this
  change owns. Two pre-existing long lines in
  `tests/test_provider_data_hygiene.py` were left as they
  were. No live market-data calls. PostgreSQL is the GitHub
  Actions job. It is recorded on the pull request, not in a
  later commit.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-22 about 09:16 to 09:50.
- Next: both CI jobs, then the owner reviews the pull request.
  Agents do not merge.

## 2026-10-22 - Lock the text 422 contract (#86)

- Scope: QA follow-up on the shared text checker, same branch.
  A too-long watchlist label and a too-long note or thesis
  field are Pydantic `string_too_long` again. The blank company
  name keeps the sentence `name must contain a visible
  character`. HTTP tests lock `type`, `msg`, and `ctx` for
  company create and update, and for the watchlist. `app/ui/`
  was not edited.
- Decisions: the helper still raises `too_long`. The company,
  watchlist, and research adapters catch that one code and
  return the stripped text. `Field(max_length=...)` then
  reports `string_too_long`, which is what master did. The
  other codes stay `value_error`. `ctx.error` is `{code,
  field}`. It used to be `{}`. That extra object stays,
  because the Frontend Developer wants the code. A blank
  watchlist label is still HTTP 201 with `label: null`,
  including a private-use-only label. It is not a 422, so it
  has no error code. Co-only and Cn-only text was stored on
  master for the watchlist and for notes and theses. Treating
  it as blank is a behaviour change. The other differences
  from master are listed in `docs/api-demo.md`: a trailing
  newline is `control_char` instead of being stripped, bidi
  and surrogates in a company name are 422, the watchlist bidi
  sentence changed, and a thesis title keeps edge format
  characters and treats U+2028 as whitespace.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1763 passed, 209 deselected, coverage 96.54% (4167
  statements, 121 miss, 1146 branches, 47 partial).
  Scoped black, isort, and flake8 passed on the Python this
  change owns. No live market-data calls. PostgreSQL is the
  GitHub Actions job. It is recorded on the pull request, not
  in a later commit.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-22 about 08:52 to 09:30.
- Next: wait for both CI jobs, then the owner reviews the
  pull request. Agents do not merge.

## 2026-10-22 - Shared free-text validator (#86)

- Scope: one checker for company names, watchlist labels, and
  note and thesis text. Import it from `app.validation.text`.
  `templates/`, `static/`, and `app/ui/` were not edited. The
  `/ui` forms still have their own name checks. That wiring is
  the Frontend Developer's follow-up, so this pull request says
  Refs #86. The issue text says moving the form helper needs
  that sign-off, so the issue stays open. No migration: the
  company name column is still `String(255)`.
- Decisions: `clean_text(value, *, field, max_len,
  allow_newlines=False, allow_blank=False)` returns the
  stripped string, or `None` when a blank is allowed. `None`
  is the empty convention. A watchlist label stores that
  `None`. Thesis-breakers turn it into `""` because the column
  is not null. `TextValidationError` is a `ValueError` with
  `.code` and `.field`. The codes are `blank`, `too_long`,
  `control_char`, `bidi`, and `surrogate`. The message does
  not repeat the text. Checks run on the raw text first
  (surrogate, then bidi, then category Cc), then `strip`, then
  blank, then length. `allow_newlines=True` allows `\n`, `\r`,
  and `\t`. `"ETF\n"` with newlines off is `control_char`, not
  the word ETF.   A blank value is only whitespace, or whitespace
  plus categories Cf, Co, and Cn. A Cf-only value was already
  blank for a company name, a watchlist label, and a note.
  Co-only and Cn-only are a behaviour change. On master the
  watchlist stored them, and notes and theses stored them,
  because those rules treated only whitespace and Cf as blank.
  A company name made only of Co or Cn was already rejected.
  A Cf, Co, or Cn character next to a letter is kept,
  including at an edge.
  The `bidi` code also covers U+206A–U+206F and
  U+E0000–U+E007F, because issue #86 says those hidden format
  characters must be rejected and the code list has no sixth
  value. Notes and theses still fold `\r\n` and `\r` to `\n`
  before calling the helper, so a Windows newline still counts
  as one character. The helper itself does not rewrite
  characters. A title no longer peels Cf off the edges, and it
  no longer has a separate ban on line and paragraph
  separators. Those separators are whitespace, so `strip`
  removes one at an edge. A company name longer than
  `COMPANY_NAME_MAX` (255) is still Pydantic's
  `string_too_long`, so the live form keeps the "too long"
  sentence. A lone surrogate in the 422 `input` is written as
  the ASCII `\u` escape. Otherwise the JSON encoder raises and
  the client sees 500. Combining marks with no base letter stay
  a form rule. The helper does not reject them.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1748 passed, 209 deselected, coverage 96.52% (4153
  statements, 121 miss, 1138 branches, 47 partial).
  Scoped black, isort, and flake8 passed on the Python this
  change owns. No live market-data calls. PostgreSQL is the
  GitHub Actions job. It is recorded on the pull request, not
  in a later commit.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-22 about 08:15 to 08:45.
- Next: the owner reviews the pull request. The Frontend
  Developer wires the forms to `clean_text` and the length
  constants. Agents do not merge.

## 2026-10-22 - Ticker uniqueness follow-ups (#92)

- Scope: GitHub issue #92, the follow-ups from PR #87. All five
  items are in this change. `scripts/check_duplicate_tickers`
  catches `ImportError` and `ValueError` (a missing driver, a
  port that is not an integer) and prints the fixed URL line.
  A SQLite path that is not on disk is refused before
  `create_engine`, so a mistyped path does not create an empty
  file. Revision `0003` no longer imports `scripts`. The SQL
  and `DuplicateTickersError` are copied into the migration as
  literals. `uq_company_name_ticker` is dropped. The ticker
  unique index is now `upper(ticker)`. `app/ui/forms.py`,
  `templates/`, `static/`, and `app/ui/` were not edited.
  Issue #86 still owns the form rules.
- Decisions: revision `0007` in
  `0007_companies_ticker_upper.py` revises `0005`. Revision
  `0006` is the unmerged price-bar migration from PR #94, so
  this branch skips it and keeps one Alembic head. The
  preflight compares `upper(ticker)` with no trim, which is
  the index expression. `AAPL` and `AAPL ` are not a collision
  there. The command still trims spaces, tabs, CR, and LF.
  Rows are not rewritten. On SQLite the pair constraint is
  inside `CREATE TABLE`, so dropping or restoring it copies
  only `companies`. Foreign keys are turned off for that copy.
  `PRAGMA foreign_keys` does nothing inside a transaction.
  The copy uses Alembic's documented
  `with op.get_context().autocommit_block():`. That commits
  the migration transaction Alembic started and sets the
  driver to `AUTOCOMMIT`, so the pragma takes effect. Inside
  the block the copy is an explicit `BEGIN`, then `COMMIT`,
  or `ROLLBACK` when the copy fails. The block then opens a
  new transaction, which is where the version row is written.
  The migration does not read or assign `context._transaction`.
  A caller that already had a transaction open is refused
  before the copy. Committing it would make that caller's
  uncommitted inserts durable, and `engine.begin()` would then
  raise `InvalidRequestError` because its transaction was
  already closed. `env.py` stores `connection.in_transaction()`
  on `config.attributes["caller_transaction_open"]` before
  Alembic calls `begin_transaction`. The migration reads that
  flag through the public `MigrationContext.config`. The
  message says "This migration did not change the database"
  and tells the caller to commit or roll back, then run `0007`
  on a connection with no open transaction. Downgrade needs the
  same check before it drops ``ix_companies_ticker``. On SQLite
  the companies copy runs only when the pair constraint is
  absent, and that copy is not the first statement. The refusal
  is at the top of ``downgrade`` in that case, so no index is
  dropped either. A unique ``ix_companies_ticker`` left from an
  older schema is not kept. SQLite reports ``unique`` as ``1``.
  The upgrade drops that index and creates the non-unique one,
  which is what the model declares. The normal
  path, where Alembic starts the transaction itself, is
  unchanged. A test that already ran SQL on that connection
  commits before the copy. A `SELECT` starts a transaction,
  and that is the same open transaction the copy refuses.
  The command line opens its own connection, so it does not
  hit this check. Downgrade restores
  the column index and, when it is missing,
  `uq_company_name_ticker`. A
  migration-path database never had that pair constraint.
  Putting it back matches the model from before `0007`, and
  it cannot fail while `ticker` is unique. SQLite `upper`
  folds ASCII letters. Tickers stored by the application are
  ASCII. PostgreSQL reflects `upper(ticker::text)`.
  QA on this pull request: SQLite cannot reflect the expression
  index, so reflection emits `SAWarning` "Skipped unsupported
  reflection of expression-based index uq_companies_ticker" and
  Alembic emits `UserWarning` "autogenerate skipping
  metadata-specified expression-based index
  'uq_companies_ticker'". `warnings.filterwarnings` matches those
  messages only, inside the reflection calls in
  `tests/company_migration.py`, `0003`, and `0007`. There is no
  pytest-wide filter. An empty autogenerate diff does not see
  the index, so those checks also read `sqlite_master` or
  `pg_indexes` and require the unique `upper(ticker)` index.
  A connection whose foreign-key pragma is 0 stays 0 after the
  copy. A failure after the copy starts rolls the schema back
  to revision `0005` with the company row and the child tables
  intact.
  Code review on this pull request: after the rename,
  `PRAGMA foreign_key_check` runs on every child of
  `companies` (`financial_metrics`, `price_bars`,
  `watchlist_items`, `notes`, `theses`, and any other).
  Only a violation that was not already present stops the
  upgrade, and that failure rolls the copy back. An orphan
  that was already stored does not. Lookups compare
  `CompanyDB.ticker` to a value
  (`company_repository`, `init_db`). Switching each of those
  to `func.upper(CompanyDB.ticker) == value.upper()` would
  also match a raw-SQL row such as `AAPL ` when the caller
  asked for `AAPL`, and it would touch every call site.
  A non-unique `ix_companies_ticker` on the column keeps the
  comparison exact and gives the lookup an index. The unique
  index stays `uq_companies_ticker` on `upper(ticker)`.
  Downgrade drops the plain index so revision `0003` can
  reuse that name. `trim()` is not the index expression:
  SQLite and PostgreSQL spell a multi-character trim
  differently (`TRIM` with two arguments, and `BTRIM`), and
  one-argument `trim` removes spaces only. The index is one
  expression, so it is `upper(ticker)`. `docs/api-demo.md`
  says raw SQL can store `AAPL` and `AAPL ` together, and
  that the command's preflight still trims.
  `check_duplicate_tickers` strips a SQLite ``file:`` prefix
  and any query string, percent-decodes the path (``%20`` is
  a space), and treats ``file://localhost/tmp/x.db`` as
  ``/tmp/x.db``. ``localhost`` is the authority, not a
  directory. The path is then checked the same way as a plain
  SQLite file. ``mode=rwc`` would create a missing file on
  connect, so that URI is refused before connect and the file
  is not created.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY`
  unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1711 passed, 212 deselected, coverage 96.45% (4156
  statements, 123 miss, 1134 branches, 49 partial). The
  SQLite run prints no reflection warning for
  ``uq_companies_ticker``.
  PostgreSQL, local 16, database `investment_test`,
  `REQUIRE_POSTGRES=1` and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 212 passed, 1711 deselected. Upgrade and downgrade of
  `0007` ran on both, including child rows (`price_bars`,
  `financial_metrics`, watchlist, notes, theses). Scoped
  black, isort, and flake8 passed on the Python this change
  owns. No live market-data calls. GitHub Actions is recorded
  in the pull request, not in a later commit.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-22 about 07:06 to 09:11.
- Next: the owner reviews the pull request. It says Closes
  #92. Agents do not merge. After PR #94 merges, re-chain
  `0007` so `down_revision` is `0006`.

## 2026-10-21 - Review delta on price bars (PR #94)

- Scope: code review on #94 at `82e0b20` requested small changes.
  Same branch, one commit. `0006` still revises `0005`. The pull
  request stays ready. `templates/`, `static/`, and `app/ui/`
  were not edited.
- Decisions: `docs/work-state.md` stays a short snapshot and
  adds "Open work elsewhere". The trim had dropped other teams'
  open items. Restored, one bullet each: #33 (`/ui` forms and
  HTTP API; backend merged in #91), #32 (watchlist page,
  stale-price marker, and PL/EN strings; backend merged in
  #90), #8/#10 (the `0001_baseline.py` plan; prices, the
  watchlist, and notes now have later revisions; `init_db`
  still uses `create_all`), and the rest of #86 (one text
  validator for names, labels, notes, and theses: Tag,
  U+206A–U+206F, U+061C, the Cs gap, Co/Cn treated as blank;
  the `/ui` part is to be agreed with the Frontend Developer).
  Also still open, and not superseded by this pull request:
  #28 fund attributes and forms, #54 (`hide_exceptions` and
  the balance-sheet ratio), the #26 remainder (no Instrument
  rename, no unique `(ticker, exchange)`, no company-list
  filters, metrics not limited to stocks), #34 (`source=manual`
  and a synthetic marker that survives a description edit),
  and the fake collector still serving demo-v1 profiles.
  `StatementError` includes `DBAPIError`. `IntegrityError` is
  still caught first, so a duplicate keeps the duplicate
  sentence. A lost connection, a locked database, or
  `DataError` is rolled back and re-raised unchanged. The
  price routes map `ValueError` to HTTP 400, so swallowing
  the driver error was turning a 500 into a 400. Only a bind
  `ValueError` on `error.orig` becomes "Price bar could not
  be stored", and that raise sits outside the handler so
  `__context__` does not keep the SQL. SQLite text `NaN`
  survives `quantize`, and `abs(NaN)` then raises
  `InvalidOperation` outside the old try, which aborted the
  upgrade with a traceback. `is_finite` inside the try names
  the id. Text `Infinity` already fails inside `quantize`.
  The default source is one `max(retrieved_at)`, then the
  distinct source names at that instant, then Python `max`.
  A tie does not load the full rows. `render_item` says
  autogenerate would render `NUMERIC` on SQLite for a future
  table. The live SQLite column is TEXT, so a new migration
  still has to say so, the way `0006` does.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY`
  unset. No live market-data calls. Scoped black, isort, and
  flake8 passed on the Python this change touches. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1718 passed, 216 deselected, coverage 96.35%
  (4318 statements, 131 miss, 1188 branches, 54 partial).
  Local PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 216 passed, 1718 deselected. The Actions run id is
  recorded on the pull request after both jobs are green. This
  commit is the review delta, not a CI note.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-21 about 19:13 to 19:26.
- Next: both GitHub Actions jobs on this head. The pull request
  stays ready for review. Agents do not merge.

## 2026-10-21 - QA delta on the price preflight (PR #94)

- Scope: one medium and two nits on #94 at `310c960`. Same
  branch. `0006` still revises `0005`. The pull request stays
  ready. `templates/`, `static/`, and `app/ui/` were not edited.
- Decisions: the preflight judges the price after the conversion
  the upgrade applies. PostgreSQL names NaN and infinity first,
  then checks `abs(ROUND(column::numeric, 8))`. That `ROUND`
  expression is the same constant the `ALTER` uses. SQLite casts
  each real to text and runs `_quantized_legacy`, which
  `_canonical_text` also calls. `999999999999.9994` stays inside
  the limit and becomes `999999999999.99900000`.
  `upsert_many` loads existing rows with one query on
  `(bar_date, source)`, then updates or inserts in memory. A
  repeated key in the same batch updates the pending row.
  `docs/work-state.md` now keeps only the current master, the
  open pull requests, the queue, and the key decisions. The
  older sections were already in this journal, including the
  note that editable profiles and source-aware AI analysis
  remain unimplemented, so they were not copied again. That
  queue line stays in the work-state file because
  `docs/research/llm-comparison.md` cites it.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY`
  unset. No live market-data calls. Scoped black, isort, and
  flake8 passed on the Python this change touches. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1715 passed, 216 deselected, coverage 96.35%
  (4316 statements, 131 miss, 1186 branches, 54 partial).
  Local PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 216 passed, 1715 deselected. The Actions run id is
  recorded on the pull request after both jobs are green. This
  commit is the QA delta, not a CI note.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-21 about 18:34 to 18:43.
- Next: both GitHub Actions jobs on this head. The pull request
  stays ready for review. Agents do not merge.

## 2026-10-21 - Review fixes on price bars (PR #94)

- Scope: code review on #94 at `dc7d9b8` requested changes. The
  fixes stay on `cursor/price-bar-followups-85-5c38`. Revision
  `0006` still revises `0005`. The pull request stays ready.
  `templates/`, `static/`, and `app/ui/` were not edited.
- Decisions: `upgrade()` checks `price_bars` before it changes a
  column. Any OHLC value with `abs >= 1e12`, or a value that is
  not finite, raises `OversizedPricesError` and names the ids.
  Nothing is rewritten. SQLite's driver stores NaN as NULL, so
  that engine's test uses `1e12`, `1e20`, and infinity.
  PostgreSQL also inserts NaN and negative infinity. The default
  source still uses the latest `retrieved_at`. Sources that share
  that instant are ordered with Python `max`, which compares
  code points, so `fake` beats `[IAC-DEMO-V2]` on every collation.
  A `ValueError` from the price column arrives as
  `StatementError`. `IntegrityError` is still handled first.
  The other statement errors roll back and raise
  `Price bar could not be stored` outside the handler, so the
  message has no SQL and no parameters. `upsert_many` reloads
  the flushed rows with one `SELECT ... WHERE id IN (...)`.
  The rollback tests patch that reload. A skip warning is logged
  once per bar id per process, in the repository and in the API.
  Putting skipped bars in the response stays a follow-up.
  Autogenerate renders `PriceAmount` as `sa.Numeric(20, 8)`.
  README and `docs/api-demo.md` say to run `alembic heads`
  instead of naming `0003` as the head. The API demo says to
  parse price strings with `Decimal`, not float math. The
  migration docstring notes that PostgreSQL `ROUND` is half away
  from zero while the app uses half-even (at most `1e-8` on a
  legacy row), and that a float keeps about 15 significant
  digits. `docs/work-state.md` still held the older sections
  under the new one at this commit. The trim is the next entry.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY`
  unset. No live market-data calls. Scoped black, isort, and
  flake8 passed on the Python this change touches. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1712 passed, 214 deselected, coverage 96.34%
  (4306 statements, 131 miss, 1184 branches, 54 partial).
  Local PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 214 passed, 1712 deselected. The Actions run id is
  recorded on the pull request after both jobs are green. This
  commit is the review fix, not a CI note.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-21 about 18:06 to 18:22.
- Next: both GitHub Actions jobs on this head. The pull request
  stays ready for review. Agents do not merge.

## 2026-10-21 - Re-chain price bars onto revision 0005

- Scope: #91 has merged. `origin/master` is `1223be6`, whose
  single head was `0005` (`0003` ticker unique, `0004`
  watchlist, `0005` notes and theses). This rebases
  `cursor/price-bar-followups-85-5c38` onto that master and
  points the price migration at `0005`. No price behavior
  change. `templates/`, `static/`, and `app/ui/` were not
  edited.
- Decisions: `0006_price_bar_numeric.py` keeps revision id
  `0006`. `down_revision` is `0005`, and the header says
  `Revises: 0005`. The docstring no longer says the parent is
  temporarily `0003`. One Alembic head. The price round-trip
  downgrades to `0005`, which undoes only this revision.
  Legacy and stamp tests that build the model with
  `create_all` and then upgrade still drop `notes`, `theses`,
  and `watchlist_items` where `0004` or `0005` would create
  those tables again. `database_models.py` keeps the price,
  research, and watchlist imports.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY`
  unset. No live market-data calls. Scoped black, isort, and
  flake8 passed on the Python this change touches. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1708 passed, 212 deselected, coverage 96.28%
  (4285 statements, 132 miss, 1174 branches, 55 partial).
  Local PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 212 passed, 1708 deselected. Upgrade, downgrade to
  `0005`, and upgrade again passed on both engines. The
  Actions run id is recorded on the pull request after both
  jobs are green. This commit is the re-chain, not a CI note.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC): 2026-10-21 about 17:41 to 17:49.
- Next: both GitHub Actions jobs on this head. The pull
  request is ready for review. Agents do not merge.

## 2026-10-21 - Negative zero, price rollback, SQLite check pin

- Scope: QA approved PR #94 at `36d171b` on content. Three small
  items on the same branch, one commit. Revision `0006` revised
  `0003` at this commit. The re-chain entry above points it at
  `0005`.
  `templates/`, `static/`, and `app/ui/` were not edited.
- Decisions: `Decimal('-0')` compares equal to zero and still has a
  sign. `quantize` keeps that sign. SQLite then stores
  `-0.00000000`. PostgreSQL stores `0`, the read-back does not
  match, and the POST is 400. The price model sets the value to
  `Decimal(0)` before rounding when it is already zero, and again
  after rounding. The second step matters for a value such as
  `-0.000000001`, which is not zero yet and still rounds to
  negative zero. A forced read-back (a different decimal,
  `UnreadablePrice`, null, or `1e400`) raises, rolls the write
  back, leaves no new row, and leaves the earlier row unchanged.
  `upsert_many` is one transaction: the lie is on the last bar, so
  an earlier insert in that batch has already passed the check, and
  rollback removes that insert and the update of the stored row.
  The SQLite `CAST AS REAL` check accepts `'not-a-price'` (the cast
  is 0) and the float-equal pair `1000000000000.00000000` /
  `999999999999.99999999`. The API returns 422 for both. One
  sentence in `docs/demo-data.md` says the Pydantic validators are
  the authoritative rule on SQLite.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  No live market-data calls. Scoped black, isort, and flake8 passed.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1594 passed, 143 deselected, coverage 95.88%
  (3842 statements, 132 miss, 1080 branches, 55 partial).
  `app/repositories/price_bar_repository.py` is fully covered on
  that run, including the mismatch rollback. Local PostgreSQL
  16.15, `REQUIRE_POSTGRES=1`, and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 143 passed, 1594 deselected. The Actions run id is recorded
  on the pull request after both jobs are green. This commit is
  the behavior change, not a CI note.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 17:31 to 17:40.
- Next: the re-chain entry above. Agents do not merge.

## 2026-10-21 - Rebase price bars onto master as revision 0006

- Scope: rebase `cursor/price-bar-followups-85-5c38` onto
  `origin/master` `ad44969` (#89, after #87). The price migration
  is `0006_price_bar_numeric.py`, revision `0006`,
  `down_revision` `0003`. #90 is `0004` and #91 is `0005`. They
  merge before this file. The final re-chain sets `down_revision`
  to `0005`. `templates/`, `static/`, and `app/ui/` were not
  edited.
- Decisions: master already owns revision `0003` (unique ticker
  index). A second file also numbered `0003` would be a second
  Alembic head, and pull-request CI does not start on a conflict.
  `0006` revises `0003` for now, so `get_heads()` is `['0006']`.
  Upgrade, downgrade to `0002`, and upgrade again still pass on
  SQLite and PostgreSQL. The SQLite rebuild is still only
  `price_bars`. The migration still uses frozen literals and does
  not import the application.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  No live market-data calls. Scoped black, isort, and flake8 passed
  on the Python this change touches. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1587 passed, 142 deselected, coverage 95.69%
  (3838 statements, 139 miss, 1076 branches, 57 partial).
  Local PostgreSQL 16.15, `REQUIRE_POSTGRES=1`, and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 142 passed, 1587 deselected. The Actions run id is recorded
  on the pull request after both jobs are green. This commit is
  the rebase and the renumber, not a CI note.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 17:13 to 17:20.
- Next: the owner reviews PR #94. Agents do not merge. After #90
  and #91 merge, set `down_revision` to `0005`.

## 2026-10-21 - QA round 1 on price bars (PR #94)

- Scope: QA round 1 on PR #94, head `8360ef8`, was not approved.
  Same branch `cursor/price-bar-followups-85-5c38`. The contract on
  both engines: the API never returns a price string different from
  the one it stored, and no read returns HTTP 500.
  `templates/`, `static/`, and `app/ui/` were not edited. The price
  migration is revision `0006` with `down_revision` `0003`. #90
  (`0004`) and #91 (`0005`) merge first. The final re-chain sets
  `down_revision` to `0005`.
- Decisions: `PriceAmount` is a SQLAlchemy `TypeDecorator`.
  `load_dialect_impl` uses `Numeric(20, 8)` on PostgreSQL and
  `TEXT` on SQLite. `process_bind_param` writes the canonical
  8-place string on SQLite and a `Decimal` on PostgreSQL.
  `process_result_value` parses that string back with `Decimal`.
  A cell that is not a decimal becomes `UnreadablePrice` instead
  of raising, because a raise during load aborts the whole SELECT.
  The repository logs the bar id and skips that row. The API also
  skips a row the response model rejects, so one bad bar cannot
  500 the series. `create` and `upsert_many` flush, read the row
  back, and compare the fixed-point strings before commit. A
  mismatch rolls the transaction back, so a failed write leaves
  no row. OHLC checks stay in the Pydantic model, which is the
  exact check. On SQLite the database check uses
  `CAST(column AS REAL)`, because a text comparison treats
  `'10' >= '9'` as false and would reject a valid candle. PostgreSQL
  compares the numeric columns. Revision 0002 had created those
  checks on FLOAT, and PostgreSQL kept `::double precision` after
  a type change, so upgrade drops the five OHLC checks and creates
  them again after the columns are numeric. The SQLite rebuild is
  `batch_alter_table` on `price_bars` only. `companies` is not
  rebuilt. The migration uses frozen literals and does not import
  the application. `Decimal('1e400')` makes `quantize` raise
  `InvalidOperation`, which is not a `ValueError`. That is caught
  and re-raised as `ValueError`, so the API returns 422. FastAPI's
  OpenAPI model types `maximum` as float, which turns
  `9223372036854775807` into `9.223372036854776e+18`. After FastAPI
  builds the document, the volume maximum is put back as that
  integer. After a fake refresh the default series is the 252
  `fake` bars. The demo-v2 fixture is returned only for
  `source=[IAC-DEMO-V2]`. `docs/demo-data.md` no longer says SQLite
  keeps a binary float.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  No live market-data calls. Scoped black, isort, and flake8 passed.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1542 passed, 137 deselected, coverage 95.88%
  (3728 statements, 130 miss, 1034 branches, 50 partial).
  Local PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`,
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 137 passed, 1542 deselected. The Actions run id is recorded
  on the pull request after both jobs are green. This commit does
  not exist only to note CI.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 16:38 to 17:00.
- Next: the owner reviews PR #94 again and merges with
  "Rebase and merge". Agents do not merge. After #90 and #91
  merge, set this migration's `down_revision` to `0005`.

## 2026-10-21 - Price bar follow-ups (#85)

Superseded for SQLite storage by the QA round 1 entry above.
The decimal note in this entry described numeric affinity before
that fix.

- Scope: follow-ups from PR #83, issue
  [#85](https://github.com/Waber/Investment-AI-Companion/issues/85).
  All five items. `templates/`, `static/`, and `app/ui/` were not
  edited.
- Base: `origin/master` `192c521`.
- Decisions: when `source` is omitted, the series is chosen from
  every bar of the instrument. The bar with the latest
  `retrieved_at` wins. A tie keeps the source name that sorts
  last. `from` and `to` run after that choice, so a date window
  cannot switch between the demo marker and a later `fake`
  refresh. A window that only contains the other source is `[]`.
  After a refresh the default source is `fake`. Pass
  `source=[IAC-DEMO-V2]` to read the demo series.
  `volume` is `StrictInt`. The integer `100` is stored. The
  string `"100"` is a validation error. An unknown `source`
  filter is HTTP 200 and `[]`.
  OHLC prices are `Decimal`. The columns are `Numeric(20, 8)`:
  12 digits before the decimal point and 8 after. A collector
  float becomes `Decimal(str(value))` (so `0.1` stays `0.1`),
  then half-even rounding to 8 places. FastAPI asks Pydantic for
  JSON mode, and Pydantic encodes `Decimal` as a string. The
  response uses fixed-point, so `0.00000001` is not `1E-8`. A
  JSON number or a numeric string is accepted on input. The price
  migration is `0006` and revises `0003` (the ticker index from
  #87). #90 is `0004` and #91 is `0005`. They merge first, and the
  final re-chain sets `down_revision` to `0005`. SQLite declares
  the same numeric type; its numeric affinity stores a real.
  PostgreSQL stores an
  exact numeric.
  `docs/demo-data.md` no longer says the `/ui` badge matches
  `[IAC-DEMO-V1]` only. The badge matches a description that
  starts with `[IAC-DEMO-`.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1537 passed, 135 deselected, coverage 96.31%
  (3611 statements, 113 miss, 996 branches, 41 partial).
  Local PostgreSQL 16.15,
  `REQUIRE_POSTGRES=1`,
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 135 passed, 1537 deselected. Scoped black, isort, and
  flake8 passed on the Python this change owns. No live
  market-data calls.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 16:05 to 16:28.
- Next: the owner reviews the pull request and merges with
  "Rebase and merge". Agents do not merge. After #90 and #91
  merge, set this migration's `down_revision` to `0005`.

## 2026-10-21 - Re-chain notes and theses to revision 0005

- Scope: Raul approved
  [PR #91](https://github.com/Waber/Investment-AI-Companion/pull/91).
  #87, #89, and #90 have merged. This rebases
  `cursor/notes-theses-backend-b69b` onto `origin/master`
  `cb9e47c` and renames the notes migration. No HTTP API.
  `templates/`, `static/`, and `app/ui/` were not edited.
- Decisions: `0005_notes_and_theses.py` revises `0004`
  (watchlist). The file used to be `0033`. Lengths, the status
  CHECK, and `DateTime(timezone=True)` are literals. The file
  does not import application or script code.
  `CompanyNotFoundError` is the class already on master.
  `ResearchStorageError` subclasses `RuntimeError`, so an
  `except ValueError` does not swallow it. Notes tests
  downgrade to `0004` and upgrade again. `price_bars` and
  `watchlist_items` stay. Databases that stamp `0002` or
  `0003` and upgrade drop `notes` and `theses` first, the same
  way `0004` drops `watchlist_items`. The notes feature entry
  keeps a blank line before the next heading.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1687 passed, 208 deselected, coverage 96.49% (4128
  statements, 121 miss, 1118 branches, 47 partial).
  PostgreSQL, local 16, database `investment_test`,
  `REQUIRE_POSTGRES=1` and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 208 passed, 1687 deselected. Scoped black, isort, and
  flake8 passed on the Python this change owns. No live
  market-data calls. GitHub Actions is recorded in the pull
  request, not in a later commit.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 17:21 to 17:35.
- Next: the owner reviews the re-chained pull request. It still
  says Refs #33. Agents do not merge.

## 2026-10-21 - Code review on notes and theses (#33)

- Scope: code review of
  [PR #91](https://github.com/Waber/Investment-AI-Companion/pull/91)
  at `7b9fb07`. Same branch. No HTTP API. `templates/`,
  `static/`, and `app/ui/` were not edited. The branch was
  rebased onto `origin/master` `192c521` (price bars, revision
  `0002`).
- Decisions: `Note` and `Thesis` are output models. They do not
  strip text or apply `max_length`, so one stored NUL or a
  201-character title does not fail `list_for_company`. Write
  models still validate. The migration copies the lengths and
  the status CHECK as literals (`String(10000)`, `String(200)`,
  `String(5000)`, `String(6)`, `status IN ('active', 'closed')`).
  It does not import `app.models.research`. At this review the
  file was still `0033` with `down_revision` `0002`, because
  leaving it on `0001` made two Alembic heads. The re-chain
  entry above moved that file to `0005`.
  A title strips format characters at the edges and rejects bidi
  controls (U+202A–E, U+2066–9, U+200E, U+200F, U+061C) and
  categories Zl and Zp. A multi-line field turns `\\r\\n` and
  `\\r` into `\\n` before the length check. `created_at` and
  `updated_at` are NOT NULL. Inserts use the server default.
  Updates set `updated_at` in the repository in UTC. The columns
  have no `onupdate`. `update`, `delete`, and `set_status` roll
  back on `SQLAlchemyError` and raise `ResearchStorageError`
  after the handler, with no driver text. There is no shared
  storage error on this branch. `ThesisStatus` is a `StrEnum`,
  so `str(ThesisStatus.ACTIVE)` is `active`. Create and update
  models use `extra='forbid'`.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1586 passed, 189 deselected, coverage 96.59%.
  PostgreSQL, local 16, database `investment_test`,
  `REQUIRE_POSTGRES=1` and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 189 passed, 1586 deselected. Scoped black, isort, and
  flake8 passed on the Python this change owns. No live
  market-data calls.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 16:08 to 16:20.
- Next: the owner sends PR #91 back to code review. Agents do
  not merge.

## 2026-10-21 - QA on notes and theses, blank format characters (#33)

- Scope: QA on
  [PR #91](https://github.com/Waber/Investment-AI-Companion/pull/91),
  two items, before code review. Same branch
  `cursor/notes-theses-backend-b69b`. The revision file was
  still `0033` at this QA pass. The re-chain entry above
  renamed it. No HTTP API.
  `templates/`, `static/`, and `app/ui/` were not edited.
- Decisions: a title, body, or thesis-breakers value is blank
  when every character is whitespace or Unicode category Cf
  (U+200B, U+FEFF, and the joiners). `str.strip` only removes
  whitespace at the ends, so a space between two format
  characters would otherwise be stored. That value now raises
  `ValidationError` for a title or a body, and thesis-breakers
  become `""`. A letter with a format character beside it is
  kept, same as `normalize_name`. The migration tests call
  Alembic `compare_metadata` after `create_all`, a drop of
  `notes` and `theses`, stamp `0001`, and upgrade, and assert
  the diff is empty. That is the watchlist autogenerate check.
  A legacy companies table would still diff, so the legacy
  upgrade test does not use the full compare. No second
  revision file is rendered. PostgreSQL uses the scratch schema
  `notes_autogen`.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1535 passed, 174 deselected, coverage 96.38%.
  PostgreSQL, local 16, database `investment_test`,
  `REQUIRE_POSTGRES=1` and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 174 passed, 1535 deselected. Scoped black, isort, and
  flake8 passed on the Python this change owns. No live
  market-data calls.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 15:55 to 16:02.
- Next: the owner sends PR #91 to code review. Agents do not
  merge. The re-chain entry above is the later link onto
  master.

## 2026-10-21 - Notes and investment theses, backend (#33)

- Scope: the backend of
  [#33](https://github.com/Waber/Investment-AI-Companion/issues/33).
  Notes and investment theses for one company: SQLAlchemy tables,
  Pydantic models, repositories, and Alembic revision `0033`.
  No HTTP API. `templates/`, `static/`, and `app/ui/` were not
  edited. The UI stays with the Frontend Developer. The pull
  request says Refs #33.
- Decisions: constants, `ThesisStatus`, and the Pydantic models
  live in `app.models.research`. Tables `notes` and `theses` are
  in `app.models.database_models`. Both foreign keys are
  `ON DELETE CASCADE` and indexed on `company_id`. Every
  repository read and write includes `company_id`, so another
  company's id looks missing. `create` checks that the company
  exists and raises `CompanyNotFoundError` (`LookupError`, not
  `ValueError`) instead of `IntegrityError`, including when
  SQLite foreign keys are off. Text is stripped before the
  length check. A title rejects every Unicode Cc character. A
  body and thesis-breakers allow newline, carriage return, and
  tab only. Thesis-breakers may be empty. Status is `active` or
  `closed`, with a CHECK constraint. `updated_at` moves when a
  field changes. An empty update, or `set_status` to the status
  already stored, leaves `updated_at` alone. The revision file
  was `0033` and followed master's head `0001` at that time. It
  was not named `0002`, because open PRs #83 and #87 each added
  a revision with that id, and the #32 watchlist migration
  added one too. The re-chain entry above is the later link.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1529 passed, 168 deselected, coverage 96.37%.
  PostgreSQL, local 16, database `investment_test`,
  `REQUIRE_POSTGRES=1` and
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  -> 168 passed, 1529 deselected. Scoped black, isort, and
  flake8 passed on the Python this change owns. No live
  market-data calls.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 15:27 to 15:48.
- Next: the owner reviews the pull request. The Frontend
  Developer can build the `/ui` forms on the interface in the
  pull request body. Agents do not merge. The re-chain entry
  above links the notes revision after those merges.

## 2026-10-21 - Rebase the watchlist branch onto ad44969

- Scope: pull request #89 merged, so `origin/master` is
  `ad44969`. The watchlist branch is rebased onto that commit.
  Revision `0004` still revises `0003`. No watchlist behavior
  changed. `app/ui/` was not edited by this rebase.
- Decisions: the rebase had no conflicts. #89's journal and
  work-state entries stay below the watchlist entries. The
  migration file is still `0004_watchlist_items.py`, with the
  literals `0004` and `0003`.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1629 passed, 153 deselected, coverage 96.22% (3824
  statements, 121 miss, 1050 branches, 47 partial).
  `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  with `-m integration` -> 153 passed, 1629 deselected.
  No live market-data calls. GitHub Actions is recorded in the
  pull request, not in a later commit.
- AI model: Grok 4.7. Account usage was not available as a
  number in this session.
- Time tracking (UTC): 2026-10-21 about 17:13 to 17:20.
- Next: the owner reviews the updated pull request. It still
  says Refs #32. Agents do not merge.

## 2026-10-21 - Re-chain the watchlist migration to 0004

- Scope: pull request #87 merged, so `origin/master` is
  `cb6ba64`. The watchlist revision moves from `0003` to
  `0004` and revises `0003` (the companies ticker unique
  revision). No other behavior changed. `app/ui/` was not
  edited.
- Decisions: the file is `0004_watchlist_items.py`. `revision`
  and `down_revision` are the literals `0004` and `0003`.
  The migration does not import application or script code.
  `ScriptDirectory.get_heads()` has length 1. Watchlist
  upgrade tests downgrade to `0003`. The ticker tests that
  stamp `0002` and upgrade to head drop `watchlist_items`
  first, because `create_all` already built that table and
  revision `0004` creates it.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1612 passed, 153 deselected, coverage 96.23% (3796
  statements, 120 miss, 1032 branches, 46 partial).
  `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  with `-m integration` -> 153 passed, 1612 deselected.
  Upgrade, downgrade to `0003`, and upgrade again passed on
  SQLite and PostgreSQL. No live market-data calls. GitHub
  Actions is recorded in the pull request, not in a later
  commit.
- AI model: Grok 4.7. Account usage was not available as a
  number in this session.
- Time tracking (UTC): 2026-10-21 about 16:53 to 17:00.
- Next: the owner reviews the updated pull request. It still
  says Refs #32. Agents do not merge.

## 2026-10-21 - Code review on the watchlist (PR #90)

- Scope: the Code Reviewer's changes on `059d28a`, on the same
  branch. Rebased onto `origin/master` `192c521` after pull
  request #83 merged the price bars revision. `app/ui/` was not
  edited. `company.normalize_name` was not changed.
- Decisions: Alembic revision `0003` (`0003_watchlist_items.py`)
  revises `0002`. `ScriptDirectory.get_heads()` has length 1.
  The integration `TRUNCATE` lists `watchlist_items` and
  `price_bars`. `WatchlistRepository.add` inserts inside
  `begin_nested`, a SAVEPOINT, so a unique-constraint failure
  undoes only that insert. Earlier flushed work in the session
  stays. A successful insert still commits. The POST docstring
  and the OpenAPI 200 response say a repeat keeps the original
  label. `Settings.WATCHLIST_STALE_PRICE_DAYS` is `Field(7, ge=1)`.
  The field name is the environment variable, same as the other
  settings. Labels also reject U+061C, U+206A–U+206F, and the tag
  characters U+E0000–U+E007F. That set stays in
  `app/models/watchlist.py`. `app/ui/form_fields.py` keeps its
  smaller bidi set, so company-name checks stay as they are.
  One shared constant would either reject more names on the form
  or require an `app/ui/` edit for the smaller set. `POST
  /api/v1/watchlist` without a slash is 307. The HTTP errors in
  `app/api/watchlist.py` are raised with nothing chained, so they
  no longer use `from None`. The repository still raises after
  its handler. Open pull request #87 has its own unmerged
  revision `0003`. Whichever of #90 and #87 merges second has to
  re-chain.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1584 passed, 148 deselected, coverage 96.44% (3714
  statements, 112 miss, 1008 branches, 40 partial).
  `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  with `-m integration` -> 148 passed, 1584 deselected.
  Scoped black, isort, and flake8 passed on the Python this
  change owns. No live market-data calls. GitHub Actions is
  recorded in the pull request, not in a later commit.
- AI model: Grok 4.7. Account usage was not available as a
  number in this session.
- Time tracking (UTC): 2026-10-21 about 16:08 to 16:20.
- Next: the owner reviews the updated pull request. It still
  says Refs #32. Agents do not merge.

## 2026-10-21 - Watchlist review nits (PR #90)

- Scope: Security Engineer nits and QA lows on the watchlist
  backend, same branch as issue #32. `app/ui/` was not edited.
  `company.normalize_name` was not changed. The page, the stale
  marker, and the PL/EN strings stay with the Frontend Developer.
- Decisions: after `strip`, a watchlist label with a Unicode Cc
  character (NUL included, so `A\x00B` too) or a bidi control
  (U+202A–U+202E, U+2066–U+2069, U+200E, U+200F) is a
  `ValidationError`, which the API returns as 422. A label made
  only of whitespace or Cf characters (U+200B, U+FEFF, and the
  like) is null. A Cf character next to a letter is kept. U+200E
  and U+200F are Cf, and they are rejected rather than stored as
  null. The rule lives on `clean_watchlist_label` in
  `app/models/watchlist.py`. `WatchlistRepository.add` returns
  `(row, created)`. The request that loses the unique constraint
  is HTTP 200. A company deleted between the existence check and
  the insert is `CompanyNotFoundError` (a `LookupError` with
  `company_id`, the same shape as pull request #91). The API
  returns 404 `Company not found`. Any other integrity failure
  stays `WatchlistStorageError` and HTTP 500. Both errors are
  raised after the handler, so `__context__` is `None` and the
  driver text is not chained. `watchlist_stale_price_days` is
  `Field(7, ge=1)`, so 0 and -1 are rejected. `DELETE` takes
  `company_id: int = Path(gt=0)`, so 0 and -1 are 422. `POST`
  sets `responses=` for 201, 200, and 404. A `text/plain` body,
  a form body, and a body with no `Content-Type` are 422.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1529 passed, 137 deselected, coverage 96.23% (3228
  statements, 104 miss, 858 branches, 36 partial).
  `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  with `-m integration` -> 137 passed, 1529 deselected.
  Scoped black, isort, and flake8 passed on the Python this
  change owns. No live market-data calls. GitHub Actions is
  recorded in the pull request, not in a later commit.
- AI model: Grok 4.7. Account usage was not available as a
  number in this session.
- Time tracking (UTC): 2026-10-21 about 15:56 to 16:05.
- Next: the owner reviews the updated pull request. It still
  says Refs #32. After #83 or #87 merges, rebase this branch
  and point the migration at the new head. Agents do not merge.

## 2026-10-21 - Watchlist backend (issue #32)

- Scope: the backend of
  [#32](https://github.com/Waber/Investment-AI-Companion/issues/32).
  `WatchlistItemDB` stores one row per company. The read model is
  `WatchlistItem` and the write model is `WatchlistItemCreate`.
  `WatchlistRepository` adds, removes, and lists those rows.
  `Settings.watchlist_stale_price_days` defaults to 7. The HTTP
  routes are `GET` and `POST /api/v1/watchlist/` and
  `DELETE /api/v1/watchlist/{company_id}`. The page, the stale
  marker, and the PL/EN strings stay with the Frontend Developer.
  `templates/`, `static/`, and `app/ui/` were not edited.
- Decisions: `company_id` references `companies.id` with
  `ON DELETE CASCADE`. `CompanyDB.watchlist_item` sets
  `passive_deletes` and `uselist=False`, because the unique
  constraint allows one row. `added_at` uses `UTCDateTime`.
  `label` is a nullable string of at most 80 characters; a blank
  label is stored as null. Adding a company that is already
  listed returns that row and does not change the label. If two
  adds pass the first lookup together, the unique constraint
  fires, the loser rolls back, and the stored row is returned.
  Any other constraint failure is `WatchlistStorageError`, raised
  after the handler so `__context__` is `None`. An unknown
  company is HTTP 404. The first add is 201 and a repeat is 200.
  Revision `0002` revises `0001`, which is master's head. Pull
  requests #83 and #87 also add a revision `0002`. This one must
  be rebased and re-chained after whichever of those merges
  first. The filename slug stays `watchlist_items`.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1500 passed, 134 deselected, coverage 96.19% (3201
  statements, 104 miss, 846 branches, 36 partial).
  `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  with `-m integration` -> 134 passed, 1500 deselected.
  Scoped black, isort, and flake8 passed on the Python this
  change owns. No live market-data calls. GitHub Actions is
  recorded in the pull request, not in a later commit.
- AI model: Grok 4.7. Account usage was not available as a
  number in this session. The user resumed after a reset.
- Time tracking (UTC): 2026-10-21 about 15:27 to 15:45.
- Next: the owner reviews the pull request. It says Refs #32
  and stays open, because the watchlist page is still the
  Frontend Developer's work. After #83 or #87 merges, rebase
  this branch and point the migration at the new head. Agents
  do not merge.

## 2026-10-21 - Code review on the ticker check, rebased onto price bars

- Scope: Code Reviewer on pull request #87 at `1ba6616`.
  Same branch `cursor/ticker-unique-and-alembic-0e9d`, rebased
  onto `origin/master` `192c521` after #83. The ticker revision
  is `0003` with `down_revision` `0002` (`price_bars`). Pull
  request #90 may merge first and take `0003`. This branch keeps
  `0003` until then so it has one Alembic head, and it is
  re-chained to the next free number after whatever merges ahead.
  `app/ui/forms.py` was not edited.
- Decisions: `main` builds the engine inside the `try`.
  `ArgumentError` and any other `SQLAlchemyError` each print one
  fixed line and exit 1. The return is after the handler, and the
  line does not include the URL or the driver text. `DATABASE_URL`
  is accepted when no argument is passed. An argument wins. The
  README recommends the environment variable because an argument
  can appear in `ps` and in shell history. After `strip`,
  `normalize_name` rejects Unicode category `Cc` anywhere, including
  a leading, trailing, or middle NUL and DEL. A format character
  beside a letter is kept. A provider name with a newline is 502
  and is not stored. The duplicate check trims spaces, tabs,
  carriage returns, and line feeds on both SQLite (`TRIM` with a
  character set) and PostgreSQL (`BTRIM`) before `UPPER`. The
  stored text is quoted and the rows are not rewritten. Revision
  `0003` adds `uq_companies_ticker` with `op.create_index`, not a
  `batch_alter_table` rebuild. With foreign keys on, a rebuild
  would drop `companies` and cascade-delete `price_bars`.
  `CompanyDB` keeps the `price_bars` relationship and the ticker
  index.
- Verification: no `.env`. `SECRET_KEY` comes from
  `tests/conftest.py`. SQLite CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  : 1556 passed, 139 deselected, coverage 96.10%. PostgreSQL
  `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  with `-m integration`: 139 passed, 1556 deselected. Scoped
  black and flake8 passed on the Python this change touches.
  PostgreSQL 16.15. GitHub Actions for this head is recorded on
  the pull request, not in a later docs-only commit.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 16:01 to 16:16.
- Next: push with `--force-with-lease`. The owner reviews pull
  request #87. If #90 merges first, re-chain this revision.
  Agents do not merge.

## 2026-10-21 - QA follow-up: ticker collisions ignore case and surrounding spaces

- Scope: QA on pull request #87 at `d50ce1c`, pass with findings.
  Same branch `cursor/ticker-unique-and-alembic-0e9d`. Rebased
  onto `origin/master` `192c521` after #83 merged.
  The ticker revision is `0003`, with `down_revision` `0002`
  (the `price_bars` migration from #83). Pull request #90 may
  merge first and take `0003`; this branch is re-chained after
  that.
  `templates/`, `static/`, and `app/ui/` were not edited.
- Decisions: the migration and
  `scripts.check_duplicate_tickers` group by
  `UPPER(TRIM(ticker))`, which is the application's `strip` and
  `upper`. `aapl` and `AAPL ` are one collision. The message quotes
  the stored text, including the trailing space. The rows are not
  rewritten. An `OperationalError` (database unreachable, or the
  read failing) prints one line to stderr and exits 1, with no
  traceback. A missing `companies` table found by the inspector is
  still exit 2. `alembic.script.ScriptDirectory.get_heads()` is
  asserted to have length 1, so this branch stays a single head
  until the later renumber.
- Verification: no `.env`. `SECRET_KEY` comes from
  `tests/conftest.py`. SQLite CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  : 1503 passed, 128 deselected, coverage 95.96%. PostgreSQL
  `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  with `-m integration`: 128 passed, 1503 deselected. Scoped
  black, isort, and flake8 passed on the Python this change
  touches. PostgreSQL 16.15. GitHub Actions for this commit is
  recorded on the pull request when it finishes, not in a later
  docs-only commit.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 15:27 to 15:32.
- Next: push this commit. Do not renumber until #83 is on master.
  The owner reviews pull request #87. Agents do not merge.

## 2026-10-21 - Ticker uniqueness, shared name rule, and Alembic follow-ups

- Scope: issues #79 and #8 together, with the `normalize_name`
  hardening from #86 and two Code Reviewer notes from #75.
  Branch `cursor/ticker-unique-and-alembic-0e9d` from
  `origin/master` `6d45f01`. `templates/`, `static/`, and
  `app/ui/` were not edited.
- Decisions: after `strip`, a company name must contain one
  character that is not whitespace and not Unicode category C*
  (`Cc`, `Cf`, `Co`, `Cn`, `Cs`). `'\u200b \u200b'`, a lone NUL,
  and U+E000 are rejected. A letter with a format character
  beside it is kept. Create and update share one duplicate rule:
  ticker and a present ISIN are unique, and the same name may be
  stored on another ticker (`BRK.A` / `BRK.B`).
  `DuplicateTickerError` and `DuplicateIsinError` are unchanged
  and are still raised after the integrity handler so
  `__context__` is `None`. Revision `0003` runs
  `scripts.check_duplicate_tickers` first. Repeated tickers are
  named and the rows are not changed. It then creates the unique
  index `uq_companies_ticker`. That is an index, not a
  `UNIQUE CONSTRAINT`, because SQLite cannot add a constraint
  while `financial_metrics` points at `companies`. The model uses
  the same index, and autogenerate is empty on SQLite and
  PostgreSQL. Money columns stay `Float`. Demo and seed tickers
  already match the write pattern, so there is no ticker-cleanup
  migration. `0001_baseline.py` for instruments, prices, and
  ETF/ETC attributes is not written: those tables are not on
  master. README and `docs/api-demo.md` no longer say to add the
  columns by hand. That would skip the CHECK, `uq_companies_isin`,
  and `alembic stamp head`. Migration tests call
  `require_company_instrument_columns` after `upgrade_head`.
- UI impact, not edited here: `/ui` create and edit call the
  repository, so saving a shared name with a different ticker now
  succeeds. The form still has a name-duplicate branch for an
  error raised while another row has that name.
- Verification: no `.env`, `DATABASE_URL` unset except the test
  harness. `SECRET_KEY` comes from `tests/conftest.py`. SQLite CI
  command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  on this commit's code: 1481 passed, 127 deselected, coverage
  95.96%. PostgreSQL `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  with `-m integration`: 127 passed, 1481 deselected. The name
  commit was 1465 passed / 124 deselected / 96.06% and 124
  PostgreSQL passed. The name-rule commit was 1467 passed / 124
  deselected / 95.97% and 124 PostgreSQL passed. Scoped black,
  isort, and flake8 passed on the Python this change adds.
  PostgreSQL 16.15. GitHub Actions is recorded on the pull
  request, not in a later docs-only commit.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 08:06 to 08:30.
- Next: the owner reviews the pull request. It says Closes #79,
  Refs #8, and Refs #86. Agents do not merge.

## 2026-10-21 - Code review round 1 on price bars (PR #83)

- Scope: the review on `e346725`. Volume is BIGINT so a session
  above 2,147,483,647 is stored on PostgreSQL. The price list
  defaults to one source. A failed insert that leaves no row is a
  generic constraint error, not "already exists". A collector
  `ValidationError` is HTTP 502 before the `ValueError` handler.
  Deleting a company cascades to its bars. The redundant indexes
  on `id` and `instrument_id` are gone. The fixture test pins
  1777 bars. `templates/`, `static/`, and `app/ui/` were not
  edited. Float prices stay. The `/ui` badge stays with the
  Frontend Developer. This entry also records the green run for
  `e346725`, which the previous note had left on `03952d9`.
- Decisions: `volume` is `BigInteger` in the model and in Alembic
  `0002` (edited in place; the revision is unreleased). The
  Pydantic field rejects a volume above `2**63 - 1`. The default
  list keeps the source with the latest `retrieved_at` in the
  date range. A tie keeps the source name that sorts last, so
  `fake` wins a tie with `[IAC-DEMO-V2]`. Pass `source` to read
  the other series. The seeder requests `source=[IAC-DEMO-V2]`
  so a newer refresh does not hide the rows it skips. After
  rollback, `get_by_key` on the keys this call tried to insert
  decides the message: a row means the duplicate sentence, no
  row means "Price bar could not be stored". Both raises are
  outside the handler, so `__context__` is `None`. The collector
  `ValidationError` uses the fixed provider sentence and is not
  logged with the provider's values. `passive_deletes=True` and
  `ON DELETE CASCADE` let the database remove bars. The unique
  key already indexes `instrument_id`, and the primary key
  already indexes `id`.
- Verification: no `.env`. `DATABASE_URL` and `SECRET_KEY` unset.
  SQLite CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1510 passed, 134 deselected, coverage 96.30%
  (3558 statements, 112 miss, 978 branches, 40 partial).
  PostgreSQL, `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`:
  134 passed, 1510 deselected. Scoped black, isort, and flake8
  passed on the Python this change owns. No live market-data
  call.
- AI model: Grok 4.7. Account usage was not available in this
  session, so no usage percent was recorded.
- Time tracking (UTC): 2026-10-21 about 07:48 to 07:57.
- Next: one push of this commit. No follow-up commit to record
  the Actions run. PR #83 still says Refs #27 and stays
  unmerged. Agents do not merge.

## 2026-10-21 - QA round 1 on price bars (PR #83)

- Scope: the candle bounds on a stored bar. `PriceBarCreate`
  rejects a high below the open or the close, a low above the
  open or the close, a high below the low, and a negative volume,
  when those values are present. The same six checks are
  `CheckConstraint`s on `PriceBarDB` and in Alembic `0002`.
  Upgrade and downgrade are tested on SQLite and PostgreSQL.
  The duplicate-bar `ValueError` is raised after the
  `IntegrityError` handler. The earlier journal line for the
  PostgreSQL command now matches CI: no coverage flags and no
  `--cov-fail-under=80`. `docs/product-requirements.md` says the
  demo fixture is weekly (Mondays). `templates/`, `static/`, and
  `app/ui/` were not edited. Float prices stay. The `/ui` badge
  (M2) stays with the Frontend Developer.
- Decisions: a missing price is not compared. Equal prices are a
  valid flat session. Volume zero is valid. A SQL check passes
  when the expression is null, so each constraint is a single
  comparison and a null side does not hide another comparison.
  Downgrade drops `price_bars`, and the checks go with the table.
  `create` and `upsert_many` store the driver error inside the
  `except` and raise `ValueError(...) from None` after it, so
  `__context__` and `__cause__` are both `None`. The fixed
  sentence is unchanged.
- Verification: no `.env`. `DATABASE_URL` and `SECRET_KEY` unset.
  SQLite CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1503 passed, 131 deselected, coverage 96.30%
  (3522 statements, 111 miss, 962 branches, 39 partial).
  PostgreSQL, `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`:
  131 passed, 1503 deselected. Scoped black, isort, and flake8
  passed on the Python this change owns. No live market-data
  call. GitHub Actions on `03952d9` succeeded
  ([run 39563380255](https://github.com/Waber/Investment-AI-Companion/actions/runs/39563380255)):
  SQLite job 119099695642, 1503 passed, 131 deselected, coverage
  96.30%. PostgreSQL job 119099695294, 131 passed, 1503
  deselected. The docs commit `e346725` succeeded
  ([run 39563741560](https://github.com/Waber/Investment-AI-Companion/actions/runs/39563741560)):
  SQLite job 119100911310, 1503 passed, 131 deselected, coverage
  96.30%. PostgreSQL job 119100911030, 131 passed, 1503
  deselected.
- AI model: Grok 4.7. Account usage was not available in this
  session, so no usage percent was recorded.
- Time tracking (UTC): 2026-10-21 about 07:32 to 07:41.
- Next: the owner reviews
  [PR #83](https://github.com/Waber/Investment-AI-Companion/pull/83).
  It says Refs #27 and stays unmerged. Agents do not merge. The
  Frontend Developer still owns the `/ui` badge for
  `[IAC-DEMO-V2]`.


## 2026-10-21 - Price bars and the demo-v2 fixture (Refs #27)

- Scope: store daily-or-weekly session prices with provenance, query
  them by an inclusive date range, refresh them from the configured
  collector, and seed `fixtures/demo-v2.json` through the existing
  D2 command. Backend only. `templates/`, `static/`, and `app/ui/`
  were not edited. ETF and ETC attribute columns stay on #28.
  Issue #27 stays open: this pull request says Refs #27. A code
  reviewer's approval is one of the issue's acceptance checks, and
  the `/ui` synthetic badge still matches only `[IAC-DEMO-V1]`.
- Decisions: `PriceBarDB.instrument_id` points at `companies.id`.
  The companies table was not renamed. The API path is
  `/api/v1/instruments/{id}/prices`, which is the name in the
  issue. The unique key is instrument, session date, and source,
  so a seeded `[IAC-DEMO-V2]` bar and a later `fake` refresh of
  the same date both remain. A second refresh of the same source
  updates that row. OHLC and volume stay null when the provider
  omits them. They are never stored as zero. A high below the low
  is rejected. The list has no pages: one response is the whole
  range. `from` after `to` is 422. A missing instrument is 404.
  An instrument with no bars is 200 and `[]`. Refresh uses
  `get_collector()`. Provider failures are HTTP 502 with a fixed
  sentence. The log records the exception class and the ticker,
  not the provider's text. The collector's bars have no currency,
  so refresh stores the instrument's currency, or `USD` when that
  field is null. `POST` of one bar exists so the HTTP seeder can
  insert. A duplicate key is 400 with a fixed sentence. The
  seeder never updates or deletes. Alembic `0002` creates
  `price_bars` after `0001`. `create_all` databases should be
  stamped, not upgraded. The fixture is weekly Mondays from
  2022-10-03 through 2026-09-28 (about four years). `DEMO_PL_EMPTY`
  has no prices. `DEMO_JP_STABLE` ends on 2024-09-30, so it is
  stale against `as_of` 2026-09-30. Currencies include PLN, USD,
  EUR, and JPY. Every company description and every fixture price
  source is `[IAC-DEMO-V2]`. Descriptions say the series is
  synthetic and not market data. They do not say buy or sell.
  `seed_demo` still defaults to demo-v1. `scripts/run_demo.py`
  loads demo-v2. The fake collector still reads demo-v1, so a
  refresh of `DEMO_ETF_GPW` or `DEMO_ETC_SILVER` finds no series.
  `DEMO_ETF_WORLD` and `DEMO_ETC_GOLD` are in the fake profiles.
- Verification: no `.env`. `DATABASE_URL` and `SECRET_KEY` unset.
  SQLite CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1491 passed, 124 deselected, coverage 96.26%
  (3503 statements, 111 miss, 940 branches, 39 partial).
  PostgreSQL, `REQUIRE_POSTGRES=1` and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`:
  124 passed, 1491 deselected.
  Scoped black, isort, and flake8 passed on the Python this
  change owns. Tests use the in-memory client, `FakeCollector`,
  and stubs. No live market-data call. GitHub Actions on
  `533e2bd` succeeded
  ([run 39560060518](https://github.com/Waber/Investment-AI-Companion/actions/runs/39560060518)):
  SQLite job 119088883697, 1491 passed, 124 deselected, coverage
  96.26%. PostgreSQL job 119088883999, 124 passed, 1491
  deselected.
- AI model: Grok 4.7. Account usage was not available in this
  session, so no usage percent was recorded.
- Time tracking (UTC): 2026-10-21 about 06:46 to 07:13.
- Next: the owner reviews
  [PR #83](https://github.com/Waber/Investment-AI-Companion/pull/83).
  It says Refs #27 and stays unmerged. Agents do not merge. The
  Frontend Developer still owns the `/ui` badge for
  `[IAC-DEMO-V2]`.

## 2026-10-21 - QA fixes for the instrument-type select (#34, part)

- Scope: QA on PR #89 at `ce730e8`, same branch
  `cursor/ui-instrument-type-select`. Rebased onto
  `origin/master` `a21d912`. PR #87 is still open, so
  `docs/development-journal.md` and `docs/work-state.md`
  had nothing to merge. Frontend only. Models, schema,
  migrations, repositories, services, collectors, scoring,
  and AI adapters were not changed.
- Decisions: a failed edit that omits `instrument_type`,
  or posts only spaces, copies the stored column into the
  values before the form is rendered again. The select
  then keeps ETF selected, so fixing the ticker does not
  store STOCK. A posted type, including an unknown one,
  stays as sent. `instrument_type_for_payload` returns a
  control character unchanged, before `strip`, matching
  `normalize_instrument_type`. `ETF` plus a newline is
  422 and inserts no row. `etf` and ` ETF ` still store
  ETF. Spaces are omitted: create uses STOCK, and an edit
  leaves the column. The list and the detail page no
  longer have a missing-data branch for the type. The
  CHECK constraint and the STOCK default make that cell
  unreachable, and coverage stayed above the 80% gate.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY`
  unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1500 passed, 124 deselected, coverage 96.07%. Scoped
  black, isort, and flake8 passed on the touched Python.
  PostgreSQL was not run locally. The two bug tests failed
  before the fix: the edit 422 selected STOCK, and
  `ETF\n` answered 303.
- AI model: Grok 4.7. Account usage was not readable as a
  percentage in this session.
- Time tracking (UTC): 2026-10-21 about 15:50 to 15:58.
- Next: this commit is pushed to PR #89 with
  `--force-with-lease`. Wait for both GitHub Actions jobs.
  The owner reviews. Agents do not merge.

## 2026-10-21 - Instrument type on the company forms (#34, part)

- Scope: the instrument-type control from
  [#34](https://github.com/Waber/Investment-AI-Companion/issues/34).
  Create and edit under `/ui` gain a select. The list and the
  detail page show the stored type. Models, schema, migrations,
  repositories, services, collectors, scoring, and AI adapters
  were not changed. ETF/ETC attribute columns and `source=manual`
  stay blocked on #28.
- Decisions: the option values are `InstrumentType`
  (`STOCK`, `ETF`, `ETC`). The visible words are the existing
  catalog keys `type.stock`, `type.etf`, and `type.etc`
  ("akcja" / "stock", and the abbreviations ETF and ETC). The
  label is the same `field.type` string the detail page uses,
  tied to the select with `for` and `id`. A blank post omits
  the key. Create then uses the `CompanyCreate` default
  `STOCK`. Update leaves the stored column, because
  `CompanyUpdate` rejects an explicit null. An unknown value
  is a 422 on that select (`aria-invalid`, the localized
  sentence, and the posted text kept as an extra option so a
  resubmit does not silently become STOCK). Jinja escapes that
  text. `to_instrument` maps the column to the lowercase
  catalog id the list filter already compares. A missing or
  unknown stored value is `None`, and the template shows the
  missing-data sentence instead of calling the row a stock.
  The same-origin check is the existing router dependency.
  No new disclaimer copy.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY`
  unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1494 passed, 124 deselected, coverage 96.10%. Scoped
  black, isort, and flake8 passed on the touched Python.
  PostgreSQL was not run locally. In the browser on
  `127.0.0.1:8765`: the Polish create form labeled the select
  "Typ" with "akcja" selected; saving ETF showed ETF on the
  detail page; the English edit form kept ETF selected under
  "Type"; changing it to ETC showed ETC on the list and in
  the type filter.
- AI model: Grok 4.7. Account usage was not readable as a
  percentage in this session.
- Time tracking (UTC): 2026-10-21 about 15:26 to 15:35.
- Next: open the pull request against master. It says Refs
  #34 and stays unmerged. The owner reviews it. Agents do
  not merge.

## 2026-10-21 - Handoff guide for an external coding agent

- Scope: documentation only. Added `docs/HANDOFF.md` so a coding
  agent outside Grok Bot (Claude Code, Codex, Cursor IDE) can pull
  `master` and continue. It lists the read order, setup and test
  commands, the Git workflow, the state of open pull requests, and
  a prioritized queue with done criteria. README links it next to
  the Run the demo link. No code, schema, or tests changed.
- Decisions: the Grok Bot team stopped because the Cursor usage
  limit was reached. The guide is based on `master` `a21d912`.
  Watchlist rows show the latest close from the default price-bar
  source (#27/#83); the stale rule uses that bar's date, and a dash
  is shown when there is no bar.
- Verification: documentation only; tests not run.
- AI model: Grok Bot. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 13:20 to 13:35.
- Next: the first item in the `docs/HANDOFF.md` queue (rebase
  PR #83 onto `master`).

## 2026-10-21 - Demo source comes from the marker token

- Scope: QA on PR #84, one low finding, before code review.
  `DEMO_SOURCE` was the literal `demo-v1`, so a V2 row showed
  that label. The badge check is unchanged: `to_instrument`
  still uses a case-sensitive `startswith` on
  `company.description`, with no strip. The source is now the
  token between `[IAC-DEMO-` and the next `]`, lowercased, and
  only when that token is 1 to 16 ASCII letters or digits.
  `[IAC-DEMO-V2]` shows `demo-v2`. A missing bracket, a space,
  a hyphen, or a longer token shows the neutral `demo` and
  still has the badge. Models and fixtures were not changed.
- Decisions: a person can type `[IAC-DEMO-` into a description
  and get the badge. That is a misleading label on a
  hand-written row. It does not bypass the seeder, and it is
  acceptable for the local demo. The note is in
  `docs/demo-data.md`.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1468 passed, 124 deselected, coverage 96.07%. Scoped black,
  isort, and flake8 passed on `app/ui/view_models.py`,
  `tests/test_ui_view_models.py`, and `tests/test_ui_pages.py`.
  PostgreSQL was not run locally. GitHub Actions on `c85f287`
  succeeded
  ([run 39565019024](https://github.com/Waber/Investment-AI-Companion/actions/runs/39565019024)).
  SQLite job `119105110715`: 1468 passed, 124 deselected,
  coverage 96.07%. PostgreSQL job `119105110896`: 124 passed,
  1468 deselected.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 07:48 to 07:56.
- Next: the owner sends
  [PR #84](https://github.com/Waber/Investment-AI-Companion/pull/84)
  to the Code Reviewer. Agents do not merge. PR #83 can merge
  before or after this one.

## 2026-10-21 - Synthetic badge matches any [IAC-DEMO- prefix

- Scope: the `/ui` synthetic-data badge. `to_instrument` still
  reads `company.description` and still uses a case-sensitive
  `startswith`, with no strip. The matched text is now the prefix
  `[IAC-DEMO-` instead of the exact `[IAC-DEMO-V1]` string. V1,
  V2, and a hypothetical V3 show the badge. An ordinary company
  does not. A lookalike that omits the bracketed prefix does not.
  A leading space and a different letter case stay unmarked. The
  source text stays `demo-v1` when the row is synthetic. Models,
  the schema, migrations, repositories, the API, and the demo
  fixtures were not changed. This is independent of PR #83 and
  can merge in either order.
- Decisions: `DEMO_MARKER` stays the name, and the check stays
  in `to_instrument`. Only the string changed. The HTML test uses
  the existing async test client and the English catalog string
  `synthetic data`. It inserts the rows in the test database. It
  does not load a fixture and it does not call a market-data
  provider. The older edit test still uses a V1 description. Its
  comment now names the shared prefix.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1466 passed, 124 deselected, coverage 96.05%. Scoped black,
  isort, and flake8 passed on `app/ui/view_models.py`,
  `tests/test_ui_pages.py`, and `tests/test_ui_forms.py`.
  PostgreSQL was not run locally (no `TEST_POSTGRES_DSN`).
  GitHub Actions on `d6cd957` succeeded
  ([run 39563358213](https://github.com/Waber/Investment-AI-Companion/actions/runs/39563358213)).
  SQLite job `119099622496`: 1466 passed, 124 deselected,
  coverage 96.05%. PostgreSQL job `119099622586`: 124 passed,
  1466 deselected.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 07:32 to 07:41.
- Next: the owner reviews
  [PR #84](https://github.com/Waber/Investment-AI-Companion/pull/84)
  and merges with "Rebase and merge". Agents do not merge.
  PR #83 can merge before or after this one.

## 2026-10-21 - Map duplicate codes and align the company name (#80)

- Scope: the remainder of
  [#80](https://github.com/Waber/Investment-AI-Companion/issues/80)
  on the server-rendered `/ui` forms. Models, schema, migrations,
  repositories, and services were not changed.
- Base: master `6d45f01` is the merge of
  [PR #81](https://github.com/Waber/Investment-AI-Companion/pull/81).
  [PR #75](https://github.com/Waber/Investment-AI-Companion/pull/75)
  is merged as `f7e90bf` and
  [PR #78](https://github.com/Waber/Investment-AI-Companion/pull/78)
  is merged as `d772409`. The work-state #81 committed on master
  still says PR #81 is not merged. That line is stale. This
  entry records the three merges, then the state of PR #82.
- Decisions: a failed company save reads `DuplicateTickerError` and
  `DuplicateIsinError` by class or by `.code` (`duplicate_ticker`,
  `duplicate_isin`). The exception text is not read. Those two
  codes select the existing localized field sentences and mark
  that input. The page stays HTTP 400, which is what a duplicate
  already was. The ticker row lookup is gone. A duplicate name
  still has no code (the repository raises a plain `ValueError`),
  so that case still looks for another row with `==` on the name.
  A plain `ValueError` or a raw `IntegrityError` is the generic
  constraint sentence, even when a ticker row is already stored.
  The real repository turns a unique-index failure into one of
  the two classes before the form sees it. `normalized_company_name`
  calls `normalize_name`. A name the form accepts is stored as
  that function would store it, including a format character
  beside a letter (Persian ZWNJ, U+200C). The form still answers
  422 when a bidi control appears anywhere, a control character
  remains in the middle, or the name is only invisible characters
  or marks. The create and edit forms now have an ISIN field so
  the ISIN error has an input. A blank ISIN is stored as null.
  QA on PR #82: the detail page, where a save redirects, shows
  that ISIN after the ticker. The label is the localized field
  name. A null ISIN is a dash.
  Code review on PR #82: any Cc character left after
  ``normalize_name`` (NUL or DEL at either end, or a control in
  the middle) is 422 on create and on edit, so PostgreSQL never
  sees that name. A save that repeats both the ticker and the
  ISIN marks only the ticker. An empty ISIN on the detail page
  uses the same missing-data sentence as the other fields.
  Invisible Cf characters at the edges stay for a follow-up.
  Instrument type is still not on the form; create keeps the
  model's STOCK default. `Secure` on the language cookie stays
  deferred until HTTPS (#56).
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1480 passed, 124 deselected, coverage 96.06%. Scoped black,
  isort, and flake8 passed on the Python this change owns.
  PostgreSQL was not run locally (no `TEST_POSTGRES_DSN`).
  Browser on `127.0.0.1:8000` with the fake collector and a
  throwaway SQLite file: a Hindi name was stored and shown; a
  second ticker showed the Polish ticker sentence on that field;
  the same ISIN showed the Polish ISIN sentence; English showed
  the ISIN sentence and, on edit, the ticker sentence; a Persian
  name with ZWNJ (U+200C) was stored between the letters. After
  the detail-page fix, a save with US0378331005 landed on the
  detail page and showed that ISIN in EN and PL. A blank ISIN
  showed a dash in both languages. The list still showed both
  tickers. After the code-review fix, a blank ISIN showed
  "brak danych" and "no data", and an edit whose name had NUL
  and DEL stayed on the form with the required-field sentence.
  The stored name did not change.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 06:46 to 07:05.
- Pull request: [PR #82](https://github.com/Waber/Investment-AI-Companion/pull/82)
  (Refs #80), opened on 2026-10-21. Not merged. This docs commit
  marks it ready for review. GitHub Actions on this head is not
  recorded yet.
- Next: both GitHub Actions jobs on this docs head. The owner
  reviews and merges with "Rebase and merge". Agents do not
  merge. #80 stays open until QA, Security, and Code Review
  approve, and until the HTTPS cookie in #56.

## 2026-10-21 - Rebase the UI follow-up onto master after #75 and #78

- Scope: rebase `cursor/ui-issue-80-forms-origin-5105` onto
  `origin/master` `f7e90bf` (PR #75 and PR #78 merged). No new
  form behavior. The duplicate-code mapping and aligning
  `normalized_company_name` with `normalize_name` stay out of
  this pull request.
- Decisions: the only conflicts were the tops of
  `docs/development-journal.md` and `docs/work-state.md` on the
  first docs commit. Both histories stay. This branch's notes
  stay first. `DuplicateTickerError`, `DuplicateIsinError`,
  `normalize_name`, `instrument_type`, and ISIN come from master
  and were not edited. The form still finds a duplicate by a
  row lookup. `CompanyCreate.instrument_type` defaults to
  STOCK, so the existing form, which does not send a type,
  still validates.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  on the tip: 1465 passed, 124 deselected, coverage 96.05%.
  The same command passed on each rebased code commit (1459
  through 1465 passed, coverage 95.96% to 96.05%). Scoped black,
  isort, and flake8 passed on the Python this branch owns.
  Whole-tree isort and flake8 still report the pre-existing
  findings on master. PostgreSQL was not run locally.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-21 about 06:33 to 06:42.
- Next: push with `--force-with-lease` and wait for GitHub
  Actions. The owner reviews PR #81. It still says Refs #80 and
  stays unmerged. The duplicate `error.code` mapping and the
  name-helper alignment are a separate pull request.

## 2026-10-20 - QA on the language return path (PR #81)

- Scope: two medium UX findings on
  [PR #81](https://github.com/Waber/Investment-AI-Companion/pull/81)
  at `d5f5d2b`. The filter left `next` on the old query, and a
  POST error page sent the language switch to a POST-only URL.
  Models, the schema, migrations, repositories, and the API were
  not changed.
- Decisions: the list fragment includes two hidden inputs with
  `hx-swap-oob="outerHTML"`. They replace `#language-next-pl` and
  `#language-next-en` with the URL HTMX just pushed. There is no
  inline script, because the page CSP is `'self'`. A full page
  does not include those inputs. `language_next_path` uses the
  request URL only for GET. `POST /ui/companies` returns to
  `GET /ui/companies/new`. `POST /ui/companies/{id}/metrics`
  returns to `GET .../metrics/new`. Edit and delete already have
  a GET at the same path. Any other POST falls back to `/ui`.
  Switching language loads that GET page, so unsaved form input
  is dropped. The 422 page still shows what was typed; the page
  after PL/EN does not.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  after the filter commit: 1368 passed, 121 deselected, coverage
  95.97%. After the POST mapping: 1370 passed, 121 deselected,
  coverage 96.01%. Scoped black, isort, and flake8 passed.
  In the browser, filtering from `q=Lodz` to `q=Nope` and clicking
  PL stayed on the Nope query. A blank ticker on the company form
  then EN opened `/ui/companies/new` in English with an empty
  name, not a 405. PostgreSQL was not run locally. GitHub Actions
  on `6533438` succeeded
  ([run 39495703430](https://github.com/Waber/Investment-AI-Companion/actions/runs/39495703430)):
  PostgreSQL job 118880080085 and SQLite job 118880080581.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-20 about 20:42 to 20:52.
- Next: the owner reviews PR #81 again. It still says Refs #80 and
  stays unmerged. After #75 lands, align the name helper with
  `normalize_name` and map `error.code`.

## 2026-10-20 - Code review on the language switch and the name helper (PR #81)

- Scope: the review on
  [PR #81](https://github.com/Waber/Investment-AI-Companion/pull/81).
  Dot segments in `safe_next`, the language switch as a POST, bidi
  controls in a company name, and every M* mark in the only-marks
  check. Models, the schema, migrations, repositories, and the API
  were not changed.
- Decisions: `safe_next` unquotes the path until it settles (at most
  eight times). A path that is still changing is refused. Any `.`
  or `..` segment is refused, so `/ui/./language/pl` and
  `/ui/%2e/language/pl` are not a return path. The language
  comparison also uses `posixpath.normpath` after that decode.
  The PL and EN controls are same-origin forms. Each posts a hidden
  `next` and a button that looks like the old link. Keyboard focus
  uses the existing outline. There is no `hx-post`, so HTMX history
  restore still gets the full page and a fragment still has no
  switch. `POST /ui/language/{code}` sets the cookie and is covered
  by `require_same_origin`. `GET /ui/language/{code}` does not set
  the cookie: a known code redirects to `safe_next` (an old
  bookmark is not a 403), and an unknown code stays HTML 404. A
  cross-site POST of an unknown code is 403 because the dependency
  runs first. A bidi override or isolate (U+202A–U+202E,
  U+2066–U+2069) anywhere in a name is 422, including at an end the
  strip would otherwise remove. Mn, Mc, and Me with no base letter
  are invisible. A letter with one of those marks is kept. The
  form rule stays stricter than #75 `normalize_name` at `2c64565`
  until that pull request merges. The duplicate `error.code`
  mapping still waits for #75.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  after the dot-segment commit: 1366 passed, 121 deselected,
  coverage 95.96%. After the POST switch: 1367 passed, 121
  deselected, coverage 95.96%. After the name rule: 1367 passed,
  121 deselected, coverage 95.97%. Scoped black, isort, and flake8
  passed. The language buttons were also clicked in a browser, with
  the keyboard, and on a narrow viewport. PostgreSQL was not run
  locally. GitHub Actions on `d5f5d2b` succeeded
  ([run 39492311897](https://github.com/Waber/Investment-AI-Companion/actions/runs/39492311897)):
  PostgreSQL job 118868382717 and SQLite job 118868383103.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-20 about 20:12 to 20:28.
- Next: the owner reviews PR #81 again. It still says Refs #80 and
  stays unmerged. After #75 lands, align the name helper with
  `normalize_name` and map `error.code`.

## 2026-10-20 - QA on the language switch and the name helper (PR #81)

- Scope: one medium and one low finding on
  [PR #81](https://github.com/Waber/Investment-AI-Companion/pull/81).
  Models, the schema, migrations, repositories, and the API were
  not changed.
- Decisions: `safe_next` rejects every path under `/ui/language`,
  including `/ui/language` itself, and returns `/ui`. The 403 for a
  direct visit is rendered at the switch URL, so the PL/EN links
  put that URL in `next`. Chrome then follows the 303 with a
  same-origin `Referer`. Returning to `/ui/language/pl` set `pl`
  after the click had set `en`. The test loads the 403 page, follows
  the EN link, and checks the final cookie is `en`.
  `normalized_company_name` is still the one form helper. It now
  strips whitespace, Cf (zero-width), and Cc (NUL and other
  controls) from both ends. A control that remains anywhere is
  422. A name that is only combining marks (Mn) or only invisible
  characters is 422. A letter with an accent is kept. A zero-width
  mark between two letters is kept. #75 at `2c64565` adds
  `normalize_name` on the write model: it strips whitespace and
  rejects a Cf-only name, and it keeps a format character beside a
  letter. This form rule is stricter until that pull request
  merges. Then this helper should be aligned with `normalize_name`.
  The duplicate `error.code` mapping still waits for #75.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1366 passed, 121 deselected, coverage 95.94%, after the name
  helper. The language-switch commit before it was 1365 passed,
  coverage 95.91%. Scoped black, isort, and flake8 passed.
  PostgreSQL was not run locally.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-20 about 19:52 to 20:10.
- Next: the owner reviews PR #81 again. It still says Refs #80 and
  stays unmerged. After #75 lands, align the name helper with
  `normalize_name` and map `error.code`.

## 2026-10-20 - UI forms follow-up, the part that does not need #75 (#80)

- Scope: the frontend part of
  [#80](https://github.com/Waber/Investment-AI-Companion/issues/80).
  Models, the schema, migrations, repositories, and the API were
  not changed. The `error.code` mapping waits for #75.
- Decisions: create and edit share `normalized_company_name` in
  `app/ui/form_fields.py`. It strips surrounding whitespace with
  `str.strip` (space, newline, NBSP U+00A0, ideographic space
  U+3000) and returns None when nothing visible remains. Empty,
  whitespace-only, and Cf/zero-width-only names are
  `error.required` and HTTP 422, in Polish or English. Category C
  as a whole is blank, not only Cf: a control character is not a
  visible name either. A zero-width mark beside a real letter is
  kept, because `strip` does not remove it. The old comments at
  `company_payload` and `_name_is_blank` said `strip` removed NBSP
  and U+3000 and that a Cf-only name was blank "too". The check
  never called `strip` for that, and it skipped every category C.
  Those comments are replaced by the helper's docstring.
  `GET /ui/language/{code}` calls `origin_allowed` before it sets
  the cookie. Other GETs stay unchecked. A same-origin link click
  usually has no `Origin`. `Referrer-Policy: same-origin` still
  sends `Referer`, and a missing `Origin` with that `Referer`
  passes. A cross-site `Origin` or `Referer` is the HTML 403 and
  the cookie is not set. A bad `Origin` is not rescued by a good
  `Referer`. The address bar and a bookmark send neither header.
  That is the same 403, with a link back to `/ui`, so a cross-site
  GET that strips `Referer` cannot change the language. An unknown
  code such as `de` does not set a cookie, so it stays the HTML
  404 and skips the check. `Secure` on the language cookie waits
  for HTTPS (#56). On this HTTP demo a `Secure` cookie would not
  be stored. Duplicate ticker and ISIN still use the stored-row
  lookup. A TODO in `_company_save_failed` names
  `DuplicateTickerError.code` (`duplicate_ticker`) and
  `DuplicateIsinError.code` (`duplicate_isin`) for the rebase
  after #75.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1364 passed, 121 deselected, coverage 95.90%. Scoped black,
  isort, and flake8 passed. PostgreSQL was not run locally.
  GitHub Actions
  [run 39485588275](https://github.com/Waber/Investment-AI-Companion/actions/runs/39485588275)
  on `ed0fe02` succeeded. SQLite job `118845515082` and PostgreSQL
  job `118845515315` both concluded success. The earlier run
  [39485504563](https://github.com/Waber/Investment-AI-Companion/actions/runs/39485504563)
  on `a067d61` was cancelled when the docs commit moved the head.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-20 about 19:25 to 19:45.
- Pull request: [PR #81](https://github.com/Waber/Investment-AI-Companion/pull/81)
  (Refs #80), opened on 2026-10-20. Not merged.
- Next: the owner reviews the pull request. After #75 lands, rebase
  and map `error.code`.

## 2026-10-21 - Rebase instrument type onto master after PR #78

- Scope: rebase `cursor/instrument-type-isin-1db6` onto
  `origin/master` `d772409` (PR #78 merged). No new behavior.
  Conflicts in `app/models/company.py` keep both sets:
  `name` `min_length=1` and `max_length=255`, and `ticker`
  `max_length=TICKER_MAX_LENGTH` with `pattern=TICKER_PATTERN`.
  `normalize_name`, ISIN, `instrument_type`, and the `isascii`
  currency check stay. Journal and work-state conflicts keep
  both the collector entries and the instrument-type entries.
- Verification: no `.env`, `DATABASE_URL` unset,
  `REQUIRE_POSTGRES=1`. Every rebased commit passed the SQLite
  CI command and `pytest -m integration`. The tip
  `9d4c0e9` is 1458 passed, 124 deselected, coverage 95.90%
  on SQLite, and 124 passed, 1458 deselected on PostgreSQL.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC, 2026-10-21): rebase started about 06:11.
- Next: the owner merges PR #75 with "Rebase and merge".
  Agents do not merge.

## 2026-10-20 - Code review round 1 on instrument type and ISIN

- Scope: code review on
  [PR #75](https://github.com/Waber/Investment-AI-Companion/pull/75),
  head was `5316d26`. Same branch, rebased onto current
  `origin/master` `9d26948` already. No UI files.
- Decisions: startup calls `create_all`, then refuses to serve
  when `companies` exists without `instrument_type` or `isin`.
  The error names `alembic upgrade head` and `alembic stamp head`.
  README and `docs/api-demo.md` say which command matches an
  Alembic database, an older `create_all` database, and a fresh
  `create_all` database. `DuplicateTickerError` and
  `DuplicateIsinError` are raised after the `IntegrityError`
  handler, so `__context__` and `__cause__` are empty. A name
  that is only Unicode format characters (`Cf`) after strip is
  rejected. The ISIN pattern comment says the country prefix is
  not checked. `test_duplicate_ticker_create_returns_400` was
  not in this repository (it lived on `qa/known-defects-xfail`);
  it is restored as a passing test in `tests/test_known_defects.py`.
- Verification: no `.env`, `DATABASE_URL` unset. Each commit was
  green locally on SQLite and PostgreSQL, then on both GitHub
  Actions jobs.
  `6190e85` run
  [39484912819](https://github.com/Waber/Investment-AI-Companion/actions/runs/39484912819)
  (SQLite `118842697553`: 1415 passed, 124 deselected, coverage
  96.17%; PostgreSQL `118842697008`: 124 passed).
  `bdffb76` run
  [39485111338](https://github.com/Waber/Investment-AI-Companion/actions/runs/39485111338)
  (SQLite `118843392239`, PostgreSQL `118843392660`).
  `93771eb` run
  [39485323078](https://github.com/Waber/Investment-AI-Companion/actions/runs/39485323078)
  (SQLite `118844117434`, PostgreSQL `118844117786`).
  `03d8d43` run
  [39485556256](https://github.com/Waber/Investment-AI-Companion/actions/runs/39485556256)
  (SQLite `118844913556`: 1416 passed, 124 deselected, coverage
  96.13%; PostgreSQL `118844913923`: 124 passed, 1416 deselected).
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC, 2026-10-20): review round from about 19:25.
- Next: the owner reviews PR #75. Agents do not merge.

## 2026-10-20 - Generic update error drops the SQL text

- Scope: a security nit on
  [PR #75](https://github.com/Waber/Investment-AI-Companion/pull/75).
  The generic update `ValueError` was raised inside
  `except IntegrityError`.
- Decisions: that sentence is raised after the handler ends, with
  `from None`. Written inside the handler, `from None` still
  stores the driver error on `__context__`, and that object
  includes the SQL text. `test_not_null_rollback_reuses_same_session`
  asserts `__context__` and `__cause__` are both `None`. The
  session can still update the same row afterwards.
- Verification: no `.env`, `DATABASE_URL` unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1411 passed, 123 deselected, coverage 96.15%. PostgreSQL
  (`TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  `REQUIRE_POSTGRES=1`, `pytest -m integration`) -> 123 passed,
  1411 deselected.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC, 2026-10-20): security nit from about 19:05.
- Next: the owner reviews PR #75. Agents do not merge.

## 2026-10-20 - Dotted ticker duplicate is 400

- Scope: extra QA finding on
  [PR #75](https://github.com/Waber/Investment-AI-Companion/pull/75).
  A second create of an existing name and ticker such as `BRK.B`
  returned HTTP 500 on master. The branch was rebased onto
  `origin/master` `9d26948`.
- Decisions: create still looks the ticker up before insert, and
  again after rollback when the unique index fires. Both paths
  raise `DuplicateTickerError`. The driver text is not read.
  SQLite's `IntegrityError` names the columns and does not
  contain `uq_company_name_ticker`. `CompanyCreate.name` and
  `CompanyUpdate.name` keep `min_length=1`. `max_length` on
  `CompanyUpdate.ticker` stays with PR #78. The next rebase of
  either pull request keeps both.
- Verification: no `.env`, `DATABASE_URL` unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1411 passed, 123 deselected, coverage 96.15%. PostgreSQL
  (`TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  `REQUIRE_POSTGRES=1`, `pytest -m integration`) -> 123 passed,
  1411 deselected. GitHub Actions
  [run 39478793637](https://github.com/Waber/Investment-AI-Companion/actions/runs/39478793637)
  on `0188f53` succeeded. SQLite job `118821628878`: 1411
  passed, 123 deselected, coverage 96.15%. PostgreSQL job
  `118821628158`: 123 passed, 1411 deselected.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC, 2026-10-20): extra QA finding from about
  18:45, after the rebase onto `9d26948`.
- Next: the owner reviews PR #75. Agents do not merge.

## 2026-10-20 - QA round 1 on instrument type and ISIN

- Scope: QA findings on
  [PR #75](https://github.com/Waber/Investment-AI-Companion/pull/75),
  on the same branch as security round 1. The explicit
  `instrument_type: null` update was already 422 from that round.
- Decisions: the company read model maps a stored type outside
  `STOCK`, `ETF`, and `ETC` to null and logs the value's class
  name, so one bad row does not fail the list. Create and update
  share one sentence per duplicate. The repository raises
  `app.repositories.company_errors.DuplicateTickerError` or
  `DuplicateIsinError`. Both subclass `DuplicateCompanyError`
  (`ValueError`) and carry `code` (`duplicate_ticker` or
  `duplicate_isin`). The 400 body keeps `detail` as a string and
  adds `code`. A company name is stripped, and a blank name is
  422 on create and on update when the field is sent.
  `docs/api-demo.md` now describes `instrument_type`, `isin`, and
  the error body. #16 is closed by the pull request. #26 stays a
  reference because the wider instruments model is still open.
- Verification: each commit was green locally on SQLite and
  PostgreSQL, then on both GitHub Actions jobs.
  `77d54f8` run
  [39467269111](https://github.com/Waber/Investment-AI-Companion/actions/runs/39467269111)
  (SQLite `118781804311`, PostgreSQL `118781803573`).
  `61300c9` run
  [39467492356](https://github.com/Waber/Investment-AI-Companion/actions/runs/39467492356)
  (SQLite `118782583815`, PostgreSQL `118782583650`).
  `79b6bc6` run
  [39467716661](https://github.com/Waber/Investment-AI-Companion/actions/runs/39467716661)
  (SQLite `118783362013`: 1346 passed, 122 deselected, coverage
  96.12%; PostgreSQL `118783361167`: 122 passed, 1346 deselected).
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC, 2026-10-20): QA round after security round 1,
  from about 17:24.
- Next: the owner reviews PR #75. Agents do not merge.

## 2026-10-20 - Security round 1 on instrument type and ISIN

- Scope: three low findings on
  [PR #75](https://github.com/Waber/Investment-AI-Companion/pull/75).
  A named unique constraint on ticker alone is a follow-up and is
  not in this pull request. The ticker column stays unique.
- Decisions: `update()` uses the same lookup as `create` after an
  `IntegrityError`. A stored ticker or ISIN raises the fixed
  sentence, and that error is not chained to the driver. Any other
  constraint keeps `Update failed due to constraint violation`.
  The handler does not bind the unused driver exception. ISIN
  uniqueness is `Index("uq_companies_isin", unique=True)` on the
  model and in revision `0001`. A test compares `create_all` with
  the migrated schema on SQLite and on PostgreSQL. An explicit
  `instrument_type: null` on update is HTTP 422. Omitting the
  field keeps the stored type.
- Verification: each commit was run locally on SQLite and
  PostgreSQL before it was pushed, then GitHub Actions ran on
  that commit. `add849e` run
  [39464829393](https://github.com/Waber/Investment-AI-Companion/actions/runs/39464829393)
  succeeded (SQLite job `118773372256`, PostgreSQL job
  `118773371523`). `65bd0b2` run
  [39465048567](https://github.com/Waber/Investment-AI-Companion/actions/runs/39465048567)
  succeeded (SQLite job `118774146241`, PostgreSQL job
  `118774146797`). `a81e646` run
  [39465272356](https://github.com/Waber/Investment-AI-Companion/actions/runs/39465272356)
  succeeded. SQLite job `118774915084`: 1341 passed, 122
  deselected, coverage 96.05%. PostgreSQL job `118774915673`:
  122 passed, 1341 deselected.
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC, 2026-10-20): security fixes after the first
  CI report, from about 17:05.
- Next: the owner reviews PR #75. QA findings may follow. Agents
  do not merge.

## 2026-10-20 - Instrument type, ISIN, and duplicate ticker 400

- Scope: add `instrument_type` and `isin` on the existing company
  API (issue #26, narrowed), and return HTTP 400 when a create
  repeats a ticker (issue #16) or an ISIN. `Company` is not
  renamed. `app/ui/`, `templates/`, and `static/` were not edited.
- Decisions: `instrument_type` is a Python `enum.Enum` that also
  subclasses `str`, stored as `String(8)` with a CHECK for
  `STOCK`, `ETF`, and `ETC`. A PostgreSQL ENUM would not match
  SQLite. Omitted creates and existing rows are `STOCK`.
  `EQUITY` is rejected and is not copied from a provider
  `quoteType`. `isin` is checked at the write boundary: ASCII
  only, then strip and uppercase, then ISO 6166 pattern and
  Luhn. Letters expand to two digits (A=10 … Z=35) because Luhn
  only adds 0–9. Revision `0001` uses `ALTER TABLE ADD COLUMN`,
  not Alembic batch mode, because batch rebuilds drop
  `companies` and the `financial_metrics` foreign key is on.
  Duplicate ticker and ISIN are detected by looking the row up
  after rollback. The driver message is not parsed: SQLite and
  PostgreSQL name the unique index differently, and that text
  must not reach the client. Unknown integrity errors stay a
  generic 500. Ticker stays unique on its own. Unique
  `(ticker, exchange)`, `/api/v1/instruments/`, list filters,
  and "metrics only for stocks" stay deferred. Startup still
  uses `create_all`. This is not the #8 baseline.
- Verification: `.venv` Python 3.12, no `.env`, `DATABASE_URL`
  unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1337 passed, 121 deselected, coverage 96.01%. PostgreSQL
  (`TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`,
  `pytest -m integration`) -> 121 passed, 1337 deselected, 0
  xfailed. GitHub Actions
  [run 39462037357](https://github.com/Waber/Investment-AI-Companion/actions/runs/39462037357)
  on `04aaeeb` succeeded. SQLite job `118763701814`: 1337 passed,
  121 deselected, coverage 96.01%. PostgreSQL job `118763702685`:
  121 passed, 1337 deselected. The earlier run
  [39460651955](https://github.com/Waber/Investment-AI-Companion/actions/runs/39460651955)
  covered only the checksum helper (`07f7983`).
- AI model: Grok 4.7. Account usage was not available in this
  session.
- Time tracking (UTC, 2026-10-20): implementation continued from
  about 16:33 and this entry was written after the local suites
  passed.
- Pull request:
  [PR #75](https://github.com/Waber/Investment-AI-Companion/pull/75)
  (Refs #26, Refs #16). Branch
  `cursor/instrument-type-isin-1db6`, based on `origin/master`
  `1f1678f`.
- Next: the owner reviews the pull request and merges it with
  "Rebase and merge". Agents do not merge.
## 2026-10-20 - Code review round 1 on collector hardening (#76)

- Scope: code review on the open pull request, after rebasing onto
  `origin/master` `9d26948` (PR #77 is merged). Conflicts were only
  in this journal and `docs/work-state.md`. Issue #75 is still open,
  so ISIN, instrument type, and `normalize_name` were not added.
  Templates, static files, and `app/ui/` were not edited. Tests do
  not call a live provider.
- Decisions:
  - A spent deadline still gives yfinance a 0.001 s timeout, because
    raising inside the library is swallowed. If `remaining()` is 0
    after the call and the result is `None` or empty, Yahoo raises
    `TransientProviderError`. That is HTTP 502 and the guard does
    not cache it. A real payload is kept. A fake clock that jumps
    past the deadline covers both.
  - The "cannot be cached" comment sits on the path that has no
    cache key. `GuardPolicy` says a TTL of 0 or an unhashable
    argument disables de-dup.
  - The HTTP-cap marker is on the session object. The next
    `_install_http_cap` wraps a session yfinance replaced.
    `history` is where `PriceHistory` passes `timeout`.
  - A failed leader removes its key, so the next same-ticker call
    can lead and succeed. A cache hit found inside `_coalesced` is
    returned without another provider call.
- Verification: no `.env`, `DATABASE_URL` unset, Python 3.12.3 venv
  from `requirements-dev.lock` (includes `python-multipart==0.0.32`
  from master). CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1405 passed, 121 deselected, coverage 95.62%. Scoped black,
  isort, and flake8 passed on the touched Python files. PostgreSQL
  was not run locally. GitHub Actions runs both jobs.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (2026-10-20, UTC): review notes read about 18:49.
- Next: both CI jobs, then the code-review table on the pull request.
  Agents do not merge.

## 2026-10-20 - Security round 1 on collector hardening (#76)

- Scope: security re-review of the open pull request. Same branch.
  The QA round 1 retry rule stays. Templates, static files, and
  `app/ui/` were not edited. Tests do not call a live provider.
- Decisions:
  - The in-flight permit is taken with `acquire(blocking=False)`
    before the rate-limit wait. A rejected call raises
    `ProviderError` and does not sleep or record a token. The
    timestamp is recorded only while the permit is held. `finally`
    releases the permit before a retry sleep, so a backoff does not
    keep the slot. At most `max_inflight` threads can be inside the
    rate-limit wait.
  - A second request for a key that already has a leader fails at
    once (`ProviderError`, HTTP 502). It does not wait up to the
    deadline. Waiting, even for one second, would still hold a
    worker without a permit. The leader's result is cached for a
    later request.
  - `YfData.get` and `post` are not the only HTTP entry points.
    yfinance 1.7 calls `session.get` with `timeout=30` from the
    cookie and crumb helpers. Those methods are wrapped with the
    same cap. A missing timeout is capped too, because the requests
    default `None` waits with no limit. The tests record the
    timeout and open no socket.
  - A ticker made only of dots is rejected. Pydantic's regex engine
    has no lookahead, so the pattern requires one non-dot character.
    Length stays capped at 20 in `normalize_ticker` and on the fields.
- Verification: no `.env`, `DATABASE_URL` unset, Python 3.12.3 venv
  from `requirements-dev.lock`. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1338 passed, 121 deselected, coverage 95.38%. Scoped black,
  isort, and flake8 passed on the touched Python files. PostgreSQL
  was not run locally (no `TEST_POSTGRES_DSN`). GitHub Actions runs
  both jobs.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (2026-10-20, UTC): security notes read about 18:13.
  Local suite finished after that.
- Next: both CI jobs, then the security table on the pull request.
  Agents do not merge.

## 2026-10-20 - QA round 1 on collector hardening (#76)

- Scope: review findings on the open pull request for the collector
  hardening branch. Same branch. Templates, static files, and
  `app/ui/` were not edited. Tests do not call a live provider.
- Decisions:
  - `__context__` is followed only for a `ProviderError` wrapper.
    `__cause__` is always followed. A `KeyError` raised inside
    `except TransientProviderError`, including `from None`, is not
    retried: the call fails once and becomes the fixed provider error.
  - Python sets `__suppress_context__` for every `raise New from Old`,
    not only for `from None`. The kept wrapper test uses
    `raise ProviderError from ValueError`, so the transient error is
    only on `__context__` while suppress is already true. That wrapper
    is still retried because it has an explicit cause. `from None` has
    no cause, so a `ProviderError` raised that way does not follow
    context either.
  - One fake-clock test pins that a retry does not restart the
    deadline. After a 10 s backoff, a 20 s rate-limit wait no longer
    fits in the 25 s deadline. The 30 s rate-limit cap would still
    allow it, so only the shared clock refuses the sleep.
  - The gitleaks allowlist uses `condition = "AND"`. The default OR
    would hide every secret in `tests/conftest.py` because the path
    alone matched.
- Verification: no `.env`, `DATABASE_URL` unset, Python 3.12.3 venv
  from `requirements-dev.lock`. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1331 passed, 121 deselected, coverage 95.17%. Scoped black,
  isort, and flake8 passed on the touched Python files. PostgreSQL
  was not run locally (no `TEST_POSTGRES_DSN`). GitHub Actions runs
  both jobs.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (2026-10-20, UTC): QA notes read about 17:59.
- Next: both CI jobs, then the pull request is marked ready for
  review. Agents do not merge.

## 2026-10-20 - Collector hardening (#76)

- Scope: port the unmerged collector hardening from
  `cursor/collector-resilience-currency-ed10` (`30b6f11`) onto current
  master, and cover the Security Engineer findings on #76. PR #70 was
  closed without merging. PR #72 is already on master, so this branch
  starts from `origin/master` and does not replay #72's guard.
  Templates, static files, and `app/ui/` were not edited. Tests do not
  call a live market-data provider.
- Already on master from #72, so not ported again: the 5 s rate-limit
  wait cap (`d8c9daa`), the autouse `reset_collector` fixture
  (`63e6497`), and `COLLECTOR_RETRY_MAX_RETRIES` of 0 (`d47e8be`).
- Decisions:
  - One deadline (`COLLECTOR_TOTAL_DEADLINE_SECONDS`, default 15 s,
    allowed 1 to 120) covers the rate-limit sleeps and the retry
    backoff of a single call. A sleep that would pass it is refused.
    The provider call is not killed by that clock.
  - `COLLECTOR_MAX_INFLIGHT` (default 4, allowed 1 to 16) is a
    semaphore around the provider call only. `acquire(blocking=False)`
    fails at once when every permit is taken. The permit is released
    in `finally`, including before a retry sleep. Cache hits do not
    take one.
  - The cache key strips and uppercases `ticker`. The string forwarded
    to the inner collector stays as the caller sent it. Yahoo calls
    `normalize_ticker` again before `yf.Ticker`.
  - Two misses for the same key share one provider call. The others
    wait on an `Event`.
  - A `TransientProviderError` on `__cause__` or `__context__` is
    retried. Any other unexpected error becomes `ProviderError` with
    a fixed message and `from None`, so the provider text is not
    chained. fetch-company maps that to HTTP 502 and logs the class
    name only.
  - Yahoo logs `type(e).__name__`. A filter on the `yfinance` logger
    replaces library log text. `NullHandler.handle` does not run
    filters, so the filter sits on a normal handler.
  - Each Yahoo HTTP request is capped at 10 s
    (`YFINANCE_HTTP_TIMEOUT_SECONDS`), and at the time left on the
    deadline when that is shorter. yfinance 1.7 has no timeout argument
    on `Ticker`; `history` does, and `get`/`post` are wrapped.
  - `.` and `..` are not tickers. Pydantic's regex engine has no
    lookahead, so the pattern is two alternatives instead of
    `(?!\.\.?$)`.
  - Currency checks `isascii()` before the three-letter check, so a
    long s or a ligature cannot fold into an ISO code. #72 already
    rejects a non-ASCII code with `[A-Za-z]`; the check is now explicit
    and runs first. Whitespace is still rejected, not stripped.
  - `.gitleaks.toml` allowlists the pytest placeholder on
    `tests/conftest.py` line 7 and keeps the default rules.
- Verification: no `.env`, `DATABASE_URL` unset, Python 3.12.3 venv
  from `requirements-dev.lock`. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1329 passed, 121 deselected, coverage 95.15%. Scoped black,
  isort, and flake8 passed on the touched Python files. The two
  pre-existing E501 lines in `tests/test_provider_data_hygiene.py`
  are unchanged. PostgreSQL was not run locally (no
  `TEST_POSTGRES_DSN`). GitHub Actions runs both jobs.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (2026-10-20, UTC): read the issue and the old branch
  from about 16:58. Local suite finished 17:24.
- Next: the owner reviews the pull request. Agents do not merge.
## 2026-10-20 - Drop the new disclaimer asserts (PR #77)

- Scope: the PM decision on
  [PR #77](https://github.com/Waber/Investment-AI-Companion/pull/77).
  AGENTS.md and product requirements section 12 record Raul's
  decision of 2026-10-10: the disclaimer banner is not a product
  requirement. The six banner asserts added in
  `tests/test_ui_forms.py` are removed. No new disclaimer copy.
  The shipped banner and the tests that predate this pull request
  are unchanged.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1363 passed, 121 deselected, coverage 95.83%. Scoped black
  and flake8 passed on the test file.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-20 about 18:05 to 18:15.
- Next: the owner reviews PR #77. It still says Refs #34 and stays
  unmerged.

## 2026-10-20 - Review notes on the company forms (PR #77)

- Scope: the code review on
  [PR #77](https://github.com/Waber/Investment-AI-Companion/pull/77).
  Models and the repository were not changed.
- Decisions: `python-multipart` floor is `>=0.0.32`. The comment
  cites GHSA-5rvq-cxj2-64vf / CVE-2026-53539 (quadratic urlencoded
  parse, fixed in 0.0.30) and the older CVE-2024-53981 note.
  `pip-compile` on both lock files left `python-multipart==0.0.32`
  and its hashes unchanged. A company name is stripped of
  surrounding whitespace in `company_payload` only. A name with no
  visible character is 422, including nbsp, ideographic space, and
  a name made only of format characters such as U+200B. The origin
  check still compares scheme, host, and port. The docstring says
  it relies on `TrustedHostMiddleware`, so `ALLOWED_HOSTS` must
  stay loopback-only (DNS rebinding). `localhost` is not
  `127.0.0.1`.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1363 passed, 121 deselected, coverage 95.83%. Scoped black,
  isort, and flake8 passed. `pip-audit` on both locks: no known
  vulnerabilities. PostgreSQL was not run locally.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-20 about 17:50 to 18:15.
- Next: the owner reviews PR #77 again. It still says Refs #34 and
  stays unmerged.

## 2026-10-20 - QA notes on the company forms (PR #77)

- Scope: four notes from QA on
  [PR #77](https://github.com/Waber/Investment-AI-Companion/pull/77).
  Models, the repository, the schema, and the backend sentences were
  not changed.
- Decisions: a failed company create or update no longer reads the
  exception text. The form asks whether another row already stores
  that ticker, with ``==`` on the value the write model already
  uppercased, which is how the repository compares it. Only then
  does the page show the ticker sentence, in Polish or English. The
  same lookup on the name selects the existing name sentence. Any
  other failure stays the generic constraint sentence, including
  both "Company name or ticker already exists" and the #75 sentence
  "A company with this ticker already exists" when no such row is
  stored. A blank or whitespace-only name is ``error.required`` and
  422 in the form layer; ``CompanyCreate`` still accepts ``""``.
  A wrong method on a `/ui` path is an HTML 405 with the `/ui`
  security headers. API 405 responses stay JSON. Editing a
  description drops the `[IAC-DEMO-V1]` badge; a test records that
  today's read model works that way.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1356 passed, 121 deselected, coverage 95.81%. Scoped black,
  isort, and flake8 passed. PostgreSQL was not run locally.
  GitHub Actions
  [run 39466655138](https://github.com/Waber/Investment-AI-Companion/actions/runs/39466655138)
  on `5602504` succeeded. SQLite job `118779699006` and PostgreSQL
  job `118779699318` both concluded success.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-20 about 17:25 to 17:45.
- Next: the owner reviews PR #77 again. It still says Refs #34 and
  stays unmerged.

## 2026-10-20 - Company and financial-metrics forms under /ui (#34, part)

- Scope: the part of
  [#34](https://github.com/Waber/Investment-AI-Companion/issues/34)
  that fits today's `Company` and `FinancialMetrics` models. Create,
  edit, and delete for a company, and the same three actions for one
  company's metrics, from the detail page. Validation reuses
  `CompanyCreate` / `CompanyUpdate` and `FinancialMetricsCreate` /
  `FinancialMetricsUpdate`, plus the existing repositories. Models,
  schema, migrations, services, collectors, scoring, and the API were
  not changed. `Company` was not renamed.
- Decisions: forms are ordinary POST forms. A validation error is a
  422 (or 400 for a duplicate) full page with the posted text, so it
  works with JavaScript off. HTMX still filters the list. The pinned
  `htmx-config` meta does not swap 4xx responses, and that meta stays
  as it is. Empty optional company fields become `None` before
  Pydantic, so a blank website is not an invalid URL and a blank
  currency keeps the repository default of USD. Number and period
  fields are `type="text"` so `NaN`, `inf`, and a bad date reach
  Pydantic instead of being blocked by the browser. `period_type` is
  a free string of at most 20 characters, matching
  `FinancialMetricsCreate`. The edit form shows it and does not submit
  it, because `FinancialMetricsUpdate` has no such field. A time with
  no zone is stored as UTC. Delete is a GET confirmation plus a POST
  button. The company warning says the financial metrics go with it
  (`CompanyDB` cascade). There is no CSRF token: there is no session
  to bind one to. Every unsafe `/ui` method requires `Origin`
  (or `Referer` when `Origin` is absent) to match this request's
  scheme, host, and port. Otherwise the response is an HTML 403.
  `Referrer-Policy` is `same-origin`. `no-referrer` makes Chrome send
  `Origin: null` on a normal form POST and omit `Referer`, which
  rejected every save in the browser. `same-origin` still withholds
  the address from a company website. CSP `form-action 'self'` and
  the language cookie `SameSite=lax` stay. `python-multipart` 0.0.32
  is pinned with hashes (floor 0.0.18, CVE-2024-53981).
- Deferred until #26 / #28: instrument type, ISIN, ETF/ETC attribute
  forms, a `source=manual` column, a real synthetic-marker column
  (the badge is a `[IAC-DEMO-V1]` prefix on the description, so
  editing that description can drop it), and cascades beyond
  financial metrics. Edit time shows the existing `updated_at`. No
  column was added.
- Verification: no `.env`, `DATABASE_URL` and `SECRET_KEY` unset.
  CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1349 passed, 121 deselected, coverage 95.71%. Scoped
  black, isort, and flake8 passed. `pip-audit` on both locks:
  "No known vulnerabilities found". PostgreSQL was not run locally.
  Browser (Chrome, `127.0.0.1:8000`, fake collector, SQLite file in
  `/tmp`): empty company form showed the Polish ticker error with
  focus on the summary; a `<script>` name and description were stored
  as text; ticker `tst` became `TST` and currency `pln` became `PLN`;
  metrics `NaN` and an empty period stayed on the form; a valid row
  showed `1 000 PLN` and `0 PLN`; the edit form kept period type
  read-only and showed the existing update time; English delete
  confirmation warned that the company's metrics go with it, and the
  POST left the list empty. The list filter still applied.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (UTC): 2026-10-20 about 16:35 to 17:15. Reading the
  issue and the current models, then forms, tests, the browser check,
  and this entry.
- Pull request: [PR #77](https://github.com/Waber/Investment-AI-Companion/pull/77)
  (Refs #34), opened on 2026-10-20. GitHub Actions
  [run 39462413658](https://github.com/Waber/Investment-AI-Companion/actions/runs/39462413658)
  on `76367fc` succeeded. SQLite job `118765004831` and PostgreSQL
  job `118765005870` both concluded success.
- Next: the owner reviews the pull request and merges it with
  "Rebase and merge". This pull request says Refs #34 and leaves
  the issue open.

## 2026-10-20 - Local venv, IDE interpreter guide and the Python 3.14 probe

- Scope: a persistent `.venv` for local tests, the missing `.venv/`
  ignore rule, IDE interpreter setup for PyCharm, IntelliJ IDEA and
  Cursor, and an issue for moving to Python 3.14.
- Decisions: stay on Python 3.12 locally because CI and the locks use
  it. The README names `python3.12` instead of `python`, because
  Homebrew's `python3` is 3.14 and plain `python` may not exist on
  macOS. The 3.14 move is
  [#73](https://github.com/Waber/Investment-AI-Companion/issues/73),
  not part of this branch. The existing docs test that requires the
  shared checkout path in `docs/ide-startup.md` failed once after the
  rewrite; the path was restored as the example interpreter path.
- Python 3.14 probe (throwaway venv in the session scratchpad, Homebrew
  3.14.3): the hashed install fails on `psycopg2-binary==2.9.9` (no
  3.14 wheel, source build needs `pg_config`). A PyPI check of the 70
  locked pins found no other missing wheel. `sqlalchemy==2.0.23` then
  fails at import (`TypingOnly` sees `__firstlineno__` and
  `__static_attributes__`). With `sqlalchemy` 2.0.55 and
  `psycopg2-binary` 2.9.13 the CI command gives 1300 passed and
  `-m integration` 105 passed, 16 skipped.
- Verification: in `.venv` (Python 3.12.15), no `.env`,
  `DATABASE_URL` and `SECRET_KEY` unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-fail-under=80`
  -> 1300 passed, 121 deselected, coverage 95.80%. `pytest -m
  integration` -> 105 passed, 16 skipped. `git check-ignore` confirms
  `.venv/` is ignored. The IDE menu paths were written from the IDE
  docs, not clicked through; names vary by IDE version.
- AI model: Claude Opus 5.5 (Claude Code). Account usage was not
  available in this session.
- Time tracking (+0200): 2026-10-19 about 15:10, discussion of the
  environment; 2026-10-20 13:02 Python 3.12 installed by the owner,
  13:02 to 13:20 venv, probe, issue, docs and this entry.
- Pull request: [PR #74](https://github.com/Waber/Investment-AI-Companion/pull/74)
  (Refs #73), opened on 2026-10-20.
- Local fix: at the owner's request, removed the broken
  `~/.local/bin/python3.12` link (it pointed into an old session
  scratchpad and shadowed Homebrew on `PATH`). `which -a python3.12`
  now lists only `/opt/homebrew/bin/python3.12`.
- Next: the owner reviews PR #74, then #26 together with #16.

## 2026-10-19 - Rebase of the offline demo (#25) onto PR #72

- Scope: the owner merged
  [PR #72](https://github.com/Waber/Investment-AI-Companion/pull/72)
  (#24 part 2), which left
  [PR #71](https://github.com/Waber/Investment-AI-Companion/pull/71)
  in conflict. Rebased `cursor/one-command-offline-demo-64f5` onto
  `origin/master` `922bdfe`. No code change.
- Decisions: the only conflicts were the stacked top entries of
  `docs/work-state.md` and this journal. Both entries were kept, the
  newer #25 entry first. The pre-rebase head is kept locally as
  `backup/demo-25-before-rebase-72`.
- Verification: fresh Python 3.12.15 venv installed from
  `requirements-dev.lock`, no `.env`, `DATABASE_URL` unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-fail-under=80`
  -> 1300 passed, 121 deselected, coverage 95.80% (1259 from master
  plus the demo tests). `pytest -m integration` -> 105 passed, 16
  skipped (no `TEST_POSTGRES_DSN`; CI runs PostgreSQL).
- AI model: Claude Opus 5.5 (Claude Code). Account usage was not
  available in this session.
- Time tracking (+0200, 2026-10-19): PR #72 merged 14:10; rebase,
  tests and this entry 14:20 to 15:00.
- Next: the owner reviews and merges PR #71 and closes PR #70. Then
  #26 together with #16.

## 2026-10-15 - Security and QA review of the offline demo (#25)

- Scope: review fixes on the same branch as
  [#25](https://github.com/Waber/Investment-AI-Companion/issues/25).
  Security N1 and the QA medium finding are the same hole: a `demo/`
  directory that is a symlink was followed by `Path.resolve`, so a
  reset could delete a database outside the checkout. Security N2:
  always generate a fresh `SECRET_KEY`. QA low: check the port before
  deleting the file. QA nit: one line in `docs/RUN_DEMO.md` pointing
  at `python -m scripts.run_demo`.
- Decisions: `refuse_symlink_escape` refuses a symlink at `demo/`, at
  `investment_demo.db`, at a parent that is still inside the checkout,
  and when the checkout path passed in is itself a symlink. Following
  the link must also leave `demo` as a direct child of that checkout.
  `remove_database_files` refuses again before `unlink`. The command
  binds `127.0.0.1` and the chosen port before it builds or seeds, and
  exits with a fixed message when that port is taken. `resolve_secret_key`
  no longer reads the shell. The generated key is still not printed and
  not written to disk. The absolute database path in the banner stays
  (security N3).
- Verification: no `.env`, `DATABASE_URL` unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1175 passed, 121 deselected, total coverage 95.41%. Scoped
  `black`, `isort`, and `flake8` on `scripts/run_demo.py` and
  `tests/test_run_demo.py` passed. PostgreSQL was not run locally
  (no `TEST_POSTGRES_DSN`). GitHub Actions
  [run 38705460114](https://github.com/Waber/Investment-AI-Companion/actions/runs/38705460114)
  on `4449053` completed with conclusion success: SQLite job
  `116323646312` success, PostgreSQL job `116323646645` success.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (2026-10-15, UTC): review fixes started about 08:11.
  Full SQLite suite finished 08:21.
- Next: #26 together with #16, after CI on this commit is green.

## 2026-10-15 - One-command offline demo (#25)

- Scope: [#25](https://github.com/Waber/Investment-AI-Companion/issues/25).
  `python -m scripts.run_demo` creates `demo/investment_demo.db`, seeds
  `demo-v1`, selects the fake collector, and serves the app on
  `127.0.0.1`. The printed page is `/ui` because that router is on
  master. UI templates and static files were not edited.
- Decisions: the database is fresh unless `--keep` is passed. `--reset`
  is the default written out; the two flags cannot be combined. The
  only accepted URL is the absolute SQLite file
  `demo/investment_demo.db`. `postgresql://` and any other path are
  refused, and the error does not repeat the URL. Settings are built
  with explicit arguments and `_env_file=None`. Those values are
  published in the process environment before the app is imported, and
  copied onto the shared settings object, so a personal `DATABASE_URL`
  in `.env` or in the shell is not the demo database. `SECRET_KEY` is
  taken from the process environment when it is set; otherwise the
  process generates one with `secrets.token_urlsafe(32)`. It is not
  printed and it is not written to disk. `uvicorn.run` is called with
  `host="127.0.0.1"`. `main.py` already binds `127.0.0.1` in its
  `__main__` block; the demo does not call that block.
  `app/data_collectors/` and the currency code were not edited, so this
  branch does not wrap the fake collector. PR #70 is in review and
  touches the live-collector wrapper plus those docs files.
- Verification: no `.env`, `DATABASE_URL` unset. CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 1170 passed, 121 deselected, total coverage 95.60%. Scoped
  `black`, `isort`, and `flake8` on `scripts/run_demo.py` and
  `tests/test_run_demo.py` passed. PostgreSQL was not run locally
  (no `TEST_POSTGRES_DSN`). GitHub Actions
  [run 38703046058](https://github.com/Waber/Investment-AI-Companion/actions/runs/38703046058)
  on `8cde777` completed with conclusion success: SQLite job
  `116315619295` success, PostgreSQL job `116315618716` success.
  A manual loopback run
  with `DATABASE_URL` and `SECRET_KEY` unset and no `.env` printed
  the URL, seeded 6 companies and 20 metrics, and served `/`,
  `/docs`, `/ui`, and the company list on `127.0.0.1`. A second run
  with `--keep` reported 0 created and 6 companies already present.
  The console text did not include a secret.
- AI model: Grok 4.7. Account usage was not available in this session.
- Time tracking (2026-10-15, UTC): session start 07:39. Full SQLite
  suite finished 08:00.
- Next: #26 together with #16.

## 2026-10-14 - Collector guard and currency normalization, part 2 (#24)

- Scope: the two open items of
  [#24](https://github.com/Waber/Investment-AI-Companion/issues/24).
  `app/data_collectors/guard.py` adds `guard_collector(inner, policy)`:
  a TTL cache per capability (LRU-bounded, deep copies, the original
  `retrieved_at` kept), a sliding-window rate limit, and retries of
  `TransientProviderError` with full-jitter exponential backoff.
  Twelve `COLLECTOR_*` settings with bounds are in `app/core/config.py`.
  With `DATA_COLLECTOR=yahoo`, `get_collector()` returns one shared
  guarded Yahoo collector; `fake` mode is unchanged. Currency codes are
  stored in uppercase except Yahoo's `GBp` and `ZAc`.
  [Spec](superpowers/specs/2026-10-13-collector-guard-design.md),
  [plan](superpowers/plans/2026-10-13-collector-guard.md).
- Decisions by the owner: the guard sits in front of Yahoo now, not only
  as a hook. Defaults: profiles 24 h, metrics 1 h, prices 15 min, funds
  24 h; 30 provider calls per 60 s with a 5 s max wait; 2 retries with
  a 1 to 8 s backoff.
- Decisions by the controller:
  - The guard class is built from one mixin per capability the inner
    collector has, not with `__getattr__`. In Python 3.12, `isinstance`
    against a protocol uses `inspect.getattr_static`, which does not
    see `__getattr__` (checked on 3.12.15). A guarded Yahoo collector
    is therefore not a `FundAttributes`.
  - A full rate limit raises a plain `ProviderError` (HTTP 502) and is
    not retried. The max wait is cumulative per attempt.
  - After the final review, a "no data" answer got its own cache time,
    `COLLECTOR_CACHE_TTL_NO_DATA_SECONDS` (300 s, capped by the
    capability's TTL). yfinance can report a hidden HTTP failure as no
    data, and a 24 h cache would turn one failure into a false 404 for
    a day. The spec was amended.
  - Mapping yfinance errors to `TransientProviderError` stays in R1
    (#54), so the retry path is exercised by tests only for now.
  - Stored currency rows are not rewritten, because there are no
    migrations. An old lowercase row can show as a separate `/ui`
    currency filter option.
- Verification: the CI command (`pytest -q -p no:cacheprovider
  -W error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-fail-under=80`) gives 1259 passed, 121 deselected,
  coverage 95.68% (baseline 1134 passed, 95.24%). `pytest -m
  integration` gives 105 passed, 16 skipped (no PostgreSQL here).
  Scoped black and isort are clean; flake8 shows only the two E501
  lines in `tests/test_provider_data_hygiene.py` that are on `master`.
  The thread test fails in 10 of 10 runs with a no-op lock and passes
  10 of 10 with the real lock.
- Backlog: store `retrieved_at` (for example in
  `companies.last_data_update`) so the data age is visible after a
  cache hit; typing of the guarded class for mypy (not a CI gate yet);
  two optional test nits (the max-wait test hangs instead of failing on
  a lock-held-while-sleeping regression, which CI's 15-minute timeout
  catches; log assertions on the combined text). Then #25.
- Review: every task had a task review. Task 1 needed one fix round
  (the commit trailer had no blank line before it) and Task 4 one (the
  README table needed a blank line after it). The final whole-branch
  review found one Important gap (the no-data cache time) and three
  test gaps (a thread test that could not see a missing lock, no test
  for the cumulative max wait, a log test without the method name and
  level). One fix wave closed them, and the scoped re-review said ready
  to merge. The controller's closing commit fixed one README wording
  nit from that re-review.
- Pull request: [PR #72](https://github.com/Waber/Investment-AI-Companion/pull/72),
  opened on 2026-10-15 with the owner's go-ahead. It closes #24 on
  merge. PR #70 from Cursor Agent, opened the same morning, implements
  the same part 2; the owner merges one of the two and closes the
  other.
- AI model: Claude Opus 5.5 (Claude Code) as controller (spec, plan,
  rulings, this entry). Implementers: Claude Haiku 4.5 (Tasks 1 and 5)
  and Claude Sonnet 5.5 (Tasks 2 to 4 and the final fix wave).
  Reviewers: Claude Sonnet 5.5 (Tasks 1, 2, 4 and 5), Claude Opus 5.5
  (Task 3, the final review and its re-review), and Claude Haiku 4.5
  (the two small fix re-reviews). Account usage was not available in
  this session.
- Time tracking (+0200): 2026-10-13, part 2 started at 15:00 (the
  owner's request; design questions and answers, not in git); spec
  commit 17:57; plan commit 18:15. 2026-10-14, execution started at
  11:22 (the owner chose subagent-driven). Git times by commit subject:
  "feat: add the collector guard settings and policy" 11:28; "feat: add
  the collector guard with capabilities and a TTL cache" 11:33; "feat:
  add the rate limit and retry with backoff" 11:37; "feat: put the
  collector guard in front of Yahoo" 11:44 and its README fix 11:47;
  "feat: store currency codes in uppercase" 11:50; the final review,
  then the fix wave 12:07 to 12:10; the controller's closing docs
  commit after the re-review. 2026-10-15: branch pushed and PR #72
  opened at 13:13.

## 2026-10-12 - Collector interface and offline fake, part 1 (#24)

- Scope: part 1 of
  [#24](https://github.com/Waber/Investment-AI-Companion/issues/24).
  Provider-neutral contracts (`app/data_collectors/base.py`: provenance,
  `Sourced`, `ProviderError`, capability protocols), an offline
  `FakeCollector`, the Yahoo collector moved onto the contracts, and a
  `DATA_COLLECTOR` setting (`fake` or `yahoo`) behind the new
  `get_collector()` dependency. The root `conftest.py` forces `fake` (all
  selection modes) and makes yfinance use `requests`.
- Decisions: #24 is split. Part 2 (cache, rate limit, backoff, currency
  normalization) is a later PR. `DATA_COLLECTOR` defaults to `yahoo` so a
  normal run behaves as before; tests and the demo (#25) select `fake`.
  The fake takes stock profiles from `fixtures/demo-v1.json`, so the
  `[IAC-DEMO-V1]` marker and the `/ui` synthetic badge keep working;
  fake funds carry the marker too. Fund key metrics are all `None`.
  Fake stock metrics follow the fixture's latest annual row: P/E is
  `None` for a net loss, ROE and margin have the sign of net income, and
  `debt_to_equity` is a percent like Yahoo's. `debt_to_assets` from the
  balance sheet goes to R1 (#54); the ETF/MUTUALFUND guard is added now.
  Provenance is carried by collector results but not yet stored or
  returned.
  `DEMO_PL_EMPTY` keeps its profile (fetch-company creates it); its key
  metrics and history are "no data" (`None`). fetch-company: no data is
  404 (provider-neutral text), `ProviderError` is 502
  `Data provider error`.
- Task 4 extras: yfinance 1.7 hides exceptions, so an unknown ticker gave
  a near-empty `info`. `fetch_company_info` and `fetch_key_metrics` now
  return `None` without a name (404, not 502; one shared helper).
  Provenance is built outside the `try`, so a bad clock is a
  `ValueError`, not a 502.
- Network guard (tests only, `tests/network_guard.py`): an autouse
  fixture makes any connect, `connect_ex`, `create_connection`,
  `getaddrinfo` or `gethostbyname` to a non-loopback address fail. Every
  blocked attempt is recorded and also fails the test at teardown, so a
  swallowed error is still caught. It sees Python code that uses the
  `socket` module (`requests`, `urllib3`, `httpx`). It cannot see C
  clients that open their own sockets: libpq (psycopg2) and libcurl
  (`curl_cffi`). yfinance 1.7 prefers `curl_cffi`, so the root
  `conftest.py` sets `YF_DISABLE_CURL_CFFI=1` and yfinance uses
  `requests`, which the guard sees. A test makes a real yfinance call
  with raising stand-ins under the guard (socket, curl_cffi, no proxy,
  dummy cookie cache), so it cannot reach the network even if the guard
  regresses; it asserts the guard recorded the attempt. Tests marked
  `integration` are exempt (PostgreSQL). The Windows asyncio proactor
  loop is not covered.
- Verification: full CI command (`pytest -q -p no:cacheprovider
  -W error::DeprecationWarning --cov=app --cov=main --cov=scripts
  --cov-branch --cov-fail-under=80`): 1102 passed, 121 deselected,
  coverage 95.22% (baseline 1019 passed, 94.76%). `pytest -m
  integration`: 105 passed, 16 skipped (no PostgreSQL here, so the
  PostgreSQL tests were not run). `pytest -m ''`: 1207 passed, 16
  skipped. Scoped black and isort clean; flake8 shows two E501 lines in
  `tests/test_provider_data_hygiene.py` that exist on master.
- Backlog: under yfinance `hide_exceptions`, a Yahoo HTTP failure can
  look like "no data" (404) or an empty history instead of a
  `ProviderError`; fix in R1 (#54), documented on the collector class.
  Fund key metrics (52-week range, average volume, beta, dividend yield
  from the fake bars) belong to I2 (#27) and I3 (#28). The fake P/E is
  not yet consistent with P/B divided by ROE (for example
  `DEMO_DE_INDUSTRY`); fix with the demo-v2 data in I2 (#27). Part 2 of
  #24 and #25 remain.
- Review: each task had a task review; Task 4 needed two fix rounds
  (the fake setting under integration selections, and the guard not
  seeing yfinance's `curl_cffi`). The final whole-branch review asked
  for one fix wave (Yahoo key metrics for an unknown ticker, fake
  metrics against the fixture, docs); its scoped re-review said ready
  to merge.
- AI model: Claude Opus 5.5 (Claude Code) as controller; Claude Sonnet
  5.5 implementers for Tasks 1-4 and the review fixes; reviewers Claude
  Sonnet 5.5 (Tasks 1-2, re-reviews of #19) and Claude Opus 5.5
  (Tasks 3-4, Task 4 re-reviews, the final review and its re-review).
  Account usage was not available in this session.
- Time tracking (2026-10-12, +0200): session start 14:12 (the
  controller's first command; not in git; setup, Python 3.12 venv,
  baseline run, plans). Git times, by commit subject: "docs: plan the
  collector interface" 14:34; "feat: add provider-neutral data collector
  contracts" 14:36; "feat: add deterministic offline FakeCollector"
  14:40; "feat: put the Yahoo collector on the contracts" 14:45;
  "feat: select the data collector with DATA_COLLECTOR" 14:57 (an
  import-sort fix at 14:57 was folded into it before the push);
  "docs: document DATA_COLLECTOR" 14:58; "test:
  force the fake collector in every selection mode" 15:13; "docs:
  correct the collector docs" 15:13; "test: make the guard tests unable
  to reach the network" 15:27; "docs: correct the journal after the
  second review" 15:27; "fix: return no data for unknown Yahoo key
  metrics" 15:53; final-wave docs commit 15:53; the controller's
  closing docs commit after the final re-review. Before the push, the
  controller rewrote two co-author trailers (Tasks 1 and 2 were written
  by Claude Sonnet 5.5 but carried the Opus line from the plan) and
  folded the import-sort commit; the tree did not change. Total 14:12
  to 15:58 (the closing docs commit).
- Published as
  [PR #68](https://github.com/Waber/Investment-AI-Companion/pull/68)
  (Refs #24, part 1). The owner chose to push; the pull request was
  opened at 17:17 +0200. The R1 hand-offs are posted on
  [#54](https://github.com/Waber/Investment-AI-Companion/issues/54#issuecomment-6127198668)
  at 17:19.
- Rebase (2026-10-13): the owner merged PR #67 (#19) first, at 14:38
  +0200, as merge commit `114c93a`. The branch was rebased onto it.
  Only `docs/development-journal.md` and `docs/work-state.md`
  conflicted, because both pull requests added a top entry. Both
  entries are kept (#24 above #19), and the #19 work-state section now
  says PR #67 is merged. The #67 code came in unchanged. After the
  rebase: CI command 1134 passed, 121 deselected, coverage 95.24%;
  `-m integration` 105 passed, 16 skipped; `-m ''` 1239 passed, 16
  skipped. Pushed with `--force-with-lease` (see this commit's git
  time).
- Merged (2026-10-13): the owner merged PR #68 at 14:48 +0200 as merge
  commit `107adf0`, after CI passed on SQLite and PostgreSQL. The merge
  also closed #24. The PR body said it "does not close" the issue, and
  GitHub reads "close" followed by an issue number as a closing
  keyword, even after "does not". Part 2 is still open, so #24 was
  reopened at 14:55 with a comment that lists part 2. Lesson: a
  partial delivery says only "Refs" and never puts a closing keyword
  before the issue number. The session worktrees and the merged local
  branches were removed. The merged remote branches and two backup refs
  are left for the owner.

## 2026-10-12 - Bound skip and limit on the list endpoints (#19)

- Scope: `GET /api/v1/companies/`, `GET /api/v1/financial-metrics/`
  and `GET /api/v1/financial-metrics/company/{company_id}`. `skip`
  must be at least 0 and `limit` must be 1 to 1000. Out-of-range
  values return 422 through the existing validation handler. Before
  this, `limit=-1` reached SQL and SQLite read it as no limit.
- Decision: `MAX_PAGE_LIMIT = 1000`, the value proposed in the
  issue. The default stays `limit=100`, `skip=0`. The bounds live
  in `app/api/pagination.py` as two `Annotated[int, Query(...)]`
  types, so the three endpoints share one definition. The value
  1000 awaits the owner's or the Code Reviewer's OK in the pull
  request, as the issue requires.
- Tests: the strict-xfail test named in the issue is not on the
  remote (`qa/known-defects-xfail`), so
  `tests/test_pagination_bounds.py` was written from the task
  brief. It covers 422 for `skip=-1`, `limit=-1`, `limit=0` and
  `limit=1001`, 200 for `limit=1000` and `skip=0&limit=1`, the
  default page of 100 with 101 rows (companies and both metrics
  lists), the `loc` of the error, and the OpenAPI minimum, maximum
  and default. RED: 12 cases returned 200 instead of 422.
- Found in review: `skip=9223372036854775808` returned HTTP 500 on
  SQLite (integer overflow). `skip` now has `le=2**63 - 1`
  (`MAX_SKIP`, the signed 64-bit maximum). `2**63` returns 422 and
  `2**63 - 1` returns 200.
- Verification, from the worktree root with the Python 3.12 venv:
  - `python -m pytest -q -p no:cacheprovider
    tests/test_pagination_bounds.py`: 32 passed.
  - `python -m pytest -q -p no:cacheprovider
    tests/test_delete_and_not_found_api.py tests/test_seed_demo.py`:
    72 passed.
  - `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider
    -W error::DeprecationWarning --cov=app --cov=main --cov=scripts
    --cov-branch --cov-report=term-missing --cov-fail-under=80`:
    1051 passed, 119 deselected, total coverage 94.78%.
  - `python -m black --check` on the four changed `.py` files:
    clean. `python -m isort --check-only` and `python -m flake8` on
    `app/api/pagination.py` and `tests/test_pagination_bounds.py`:
    clean.
  - isort and flake8 already failed on master for `companies.py`
    and `financial_metrics.py` (flake8: 14 findings, same count
    now). The new import lines sit in the old order in those files
    and the branch does not re-sort them.
  - `python -m pytest -q -p no:cacheprovider -m integration` with
    no `TEST_POSTGRES_DSN`: 103 passed, 16 skipped. The 16 skips
    need PostgreSQL.
- Review: the Code Reviewer agent (Claude Opus 5.5) found 2
  Important and 8 Minor issues and approved `MAX_PAGE_LIMIT = 1000`.
  All were fixed except the commit trailer, which names the model
  that wrote the commits. A scoped re-review (Claude Sonnet 5.5)
  marked every finding addressed.
- Published as
  [PR #67](https://github.com/Waber/Investment-AI-Companion/pull/67).
  Not merged. The owner's OK on 1000 is asked for in the PR.
- AI model: Claude Sonnet 5.5 implementer via Claude Code, Claude
  Opus 5.5 controller. Account usage was not available in this
  session.
- Time: session started about 14:10 +0200 (setup, baseline run,
  plans). Plan commit 14:34, implementation commit 14:37. Review
  and the fix round followed; the fix round ended at 14:47 +0200.
  The pull request was opened at 14:59 +0200.

## 2026-10-10 - Point the requirements at issues #57, #58 and #65

- Scope: after PR #64 was squash-merged to `origin/master` as
  `34f462a`, record the GitHub issues agents should pick up
  later. No application code.
- Decision: #57 and #58 stay the portfolio and signal issues.
  Their bodies now match requirements v0.4, including several
  monitored portfolios and buy/sell signals without a
  not-advice notice. The AI Portfolio is a new deferred issue,
  #65, so it is not folded into the real-portfolio work.
- Verification: issue text plus
  `tests/test_secure_config.py::test_tracked_files_have_no_personal_machine_paths`
  (1 passed). The UI suite was not run.
- Published as
  [PR #66](https://github.com/Waber/Investment-AI-Companion/pull/66).
  Not merged.
- AI model: Grok 4.7 (Cursor). Account usage was not available
  in this session.

## 2026-10-10 - Record portfolios, buy/sell signals, and the AI Portfolio

- Scope: documentation only. Raul asked to check whether the
  docs already describe three later features, and to add what was
  missing on its own branch. No application code.
- What was already written: section 12.3 stored private
  portfolios and holdings (#57) without monitoring rules.
  Section 12.4 already allowed post-demo buy/sell signals (#58)
  and required a "not investment advice" notice on every signal.
  An experimental model-managed portfolio was not described.
- Decision, portfolios: several real portfolios. Add, edit and
  remove holdings. Total value is the sum of holding market
  values. Split by instrument type (stock, ETF, ETC). Gain/loss
  per holding and for the portfolio. A missing price is not zero.
  No FX conversion. No broker orders.
- Decision, signals: the application, together with an agent, may
  issue buy and sell signals. Raul does not want a notice that
  this is not investment advice. The demo still has no signals.
  The shipped `/ui` banner stays until a later UI change; it is
  not a requirement anymore. Sources, freshness, assumptions,
  risks and uncertainty stay.
- Decision, AI Portfolio: a later virtual book, separate from
  real portfolios. Editable virtual cash, a monthly top-up whose
  amount is also editable, virtual purchases from the model's
  predictions, and virtual sales when the model exits a position.
  Performance tracking does not count added cash as gain. No
  GitHub issue yet.
- Files: `docs/product-requirements.md` (draft v0.4),
  `AGENTS.md`, `README.md`, `docs/demo-data.md`,
  `docs/RUN_DEMO.md`, this journal, `docs/work-state.md`.
- Verification: no behaviour change. `tests/test_ui_pages.py`
  still expects the current banner, and those tests were not
  run. `tests/test_secure_config.py::test_tracked_files_have_no_personal_machine_paths`
  was run after the edits.
- Published as
  [PR #64](https://github.com/Waber/Investment-AI-Companion/pull/64).
  Not merged.
- AI model: Grok 4.7 (Cursor). Account usage was not available
  in this session.

## 2026-10-09 - Rebase /ui onto secure defaults and add the demo guide (#29)

- Scope: rebase
  [PR #63](https://github.com/Waber/Investment-AI-Companion/pull/63)
  onto `origin/master` `8ee15e3` after PR #61 merged. Same branch
  `cursor/ui-skeleton-htmx-aa8b`. No merge of master into the
  branch. Disclaimer wording, autoescape, the website check, the
  type filter, and the `/ui` id 404 rules stay.
- Conflict, `main.py`: kept both import lines
  (`TrustedHostMiddleware` and `StaticFiles` / the `/ui` router)
  and both behaviours. CORS still uses `settings.cors_origins`.
  `TrustedHostMiddleware` still wraps the app.
  `python main.py` still binds `127.0.0.1`. `/ui` and `/static`
  stay mounted.
- Conflict, journal and work-state: #61's entries and the
  personal-path clean-up stay. The `/ui` section stays the current
  one. The first `/ui` commit had introduced the old personal
  database URL in the sqlite seed tests. That string was replaced
  with `postgresql://investment_ai@localhost:5432/investment_ai`
  in that commit so the guard passes on every commit. No personal
  path was put back.
- Decision, docs: `docs/RUN_DEMO.md` is the copy-pasteable demo.
  README links it near the top. `docs/demo-data.md` points there
  instead of repeating the commands. `SECRET_KEY` is required.
  The bind is `127.0.0.1`. `ALLOWED_HOSTS` is left at its default.
- Verification: no `.env` during pytest. Each rebased commit
  passed
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`.
  Dependency commit: 965 passed, 119 deselected, exact 92.79%.
  Feature commit: 1011 passed, 119 deselected, exact 94.61%.
  Type-filter commit: 1011 passed, 119 deselected, exact 94.63%.
  History-restore commit: 1015 passed, 119 deselected, exact
  94.71%. ASCII-id commit: 1017 passed, 119 deselected, exact
  94.72%. Review commit: 1019 passed, 119 deselected, exact
  94.76%. The docs commits do not change Python and repeat the
  count of the commit they follow. The demo commands in
  `docs/RUN_DEMO.md` were run: seed created 6 companies and 20
  metric rows, `/ui` returned 200 with the disclaimer and the
  language switch, and a non-allowed Host returned 400.
  `docker` is not installed here, so the README `docker run` was
  not executed. `-m integration` with `TEST_POSTGRES_DSN` unset
  was 103 passed, 16 skipped, 1019 deselected.
- AI model: Grok 4.7 (Cursor cloud agent). Account usage was not
  available in this session.

## 2026-10-08 - Review fixes for /ui ids and website links (#29)

- Scope: follow-up on
  [PR #63](https://github.com/Waber/Investment-AI-Companion/pull/63),
  same branch `cursor/ui-skeleton-htmx-aa8b`. Code review of head
  `d64cbbb`. Disclaimer wording, autoescape, the type filter, and
  `/api/v1` id parsing stay. `docs/demo-data.md` was not rewritten
  for `SECRET_KEY` or the bind host. PR #61 is not in this branch.
- Decision, ids: `int` raises `ValueError` on an ASCII digit
  string longer than about 4300 characters, and that was a
  plain-text 500. The helper now returns `None` when the string
  is not ASCII, is not all digits, or is longer than 19
  characters, before calling `int`. A value that still exceeds
  `2**63 - 1` is also `None`. `01` and `007` are not a second URL
  for rows 1 and 7. The single character `0` is still a normal
  id. All of these misses are the existing HTML 404.
- Decision, responses: every `/ui` response also sends
  `Cache-Control: no-store`, next to `Vary: HX-Request`.
- Decision, websites: a `javascript:` or `data:` URL is still
  not a link when it has a host. Unicode format characters
  (category `Cf`, including U+202E and U+200B) and DEL (code
  point 127) are rejected in the view-model. Approved links
  stay `http` or `https` with `rel="noopener noreferrer"`.
- Decision, htmx: the config meta also sets `allowEval` and
  `allowScriptTags` to false, next to `includeIndicatorStyles`.
  The script stays the local file. No CDN.
- Verification: no `.env`, `DATABASE_URL` unset, the CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 900 passed, 119 deselected, exact 94.95%. The docs commit
  does not change Python and repeats that result. `black --check`,
  `isort`, and `flake8` passed on the touched Python files.
- AI model: Grok 4.7 (Cursor cloud agent). Account usage was not
  available in this session.

## 2026-10-08 - ASCII instrument ids and htmx CSP config (#29)

- Scope: follow-up on
  [PR #63](https://github.com/Waber/Investment-AI-Companion/pull/63),
  same branch `cursor/ui-skeleton-htmx-aa8b`. Disclaimer wording,
  autoescape, the http/https website check, and the type filter
  stay. The JSON API is unchanged.
- Decision, ids: `str.isdigit` is true for Unicode digits.
  Superscript `²` made `int` raise (HTTP 500). Arabic-Indic `١`
  became `1` and opened that company. A 23-digit value overflowed
  SQLite's signed 64-bit integer. `/ui` now accepts an id only
  when the string is ASCII, every character is a digit, and the
  integer is `<= 2**63 - 1`. Anything else is the existing HTML
  404.
- Decision, htmx: `base.html` sets
  `<meta name="htmx-config" content='{"includeIndicatorStyles":false}'>`
  before the vendored script. HTMX otherwise injects an inline
  style, which the page CSP does not allow.
- Verification: no `.env`, `DATABASE_URL` unset, the CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 898 passed, 119 deselected, exact 94.91%. The docs commit
  does not change Python and repeats that result. `black --check`,
  `isort`, and `flake8` passed on the touched Python files.
- AI model: Grok 4.7 (Cursor cloud agent). Account usage was not
  available in this session.

## 2026-10-08 - QA fixes on /ui (#29)

- Scope: follow-up on
  [PR #63](https://github.com/Waber/Investment-AI-Companion/pull/63),
  same branch `cursor/ui-skeleton-htmx-aa8b`. QA reviewed head
  `766fbfd`. The type filter and the skip link from the previous
  entry stay. Disclaimer wording, the website http/https check,
  autoescape, and the bind host are unchanged. No CDN was added.
- Decision, history restore: `HX-History-Restore-Request: true`
  returns the full page even when `HX-Request` is also set. HTMX
  writes that response into `body`, so a fragment would drop the
  header, the language switch, and the disclaimer. Every `/ui`
  response sends `Vary: HX-Request`.
- Decision, return path: `safe_next` still requires a `/ui` prefix.
  It also rejects a `..` segment after decoding, so
  `next=/ui/../api/v1/companies/` stays on `/ui`.
- Decision, unknown id: `/ui/instruments/{id}` takes a string. A
  non-integer such as `abc` renders the HTML 404. The API's JSON
  422 handler is unchanged.
- Decision, headers: `/ui` sends `Content-Security-Policy` with
  `default-src 'self'`, `base-uri 'self'`, `form-action 'self'`,
  and `frame-ancestors 'none'`, plus `X-Frame-Options: DENY`,
  `X-Content-Type-Options: nosniff`, and
  `Referrer-Policy: no-referrer`. The local HTMX page does not
  need another host.
- Decision, docs and tests: the sqlite seed tests use
  `postgresql://investment_ai@localhost:5432/investment_ai`. The
  Settings default is unchanged. `docs/demo-data.md` says the
  server filters the list. `SECRET_KEY` is still not required on
  this branch, and `python main.py` still binds `0.0.0.0`. After
  #61, the demo seed and uvicorn both need `SECRET_KEY` and the
  bind becomes `127.0.0.1`. The template scan rejects `| safe`
  with a space. `static/vendor/README.txt` records the sha256 of
  the vendored htmx file.
- Verification: no `.env`, `DATABASE_URL` unset, the CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 896 passed, 119 deselected, exact 94.89%. The docs commit
  does not change Python and repeats that result. `black --check`,
  `isort`, and `flake8` passed on the touched Python files.
- AI model: Grok 4.7 (Cursor cloud agent). Account usage was not
  available in this session.

## 2026-10-08 - Type filter and keyboard focus on /ui (#29)

- Scope: follow-up on
  [PR #63](https://github.com/Waber/Investment-AI-Companion/pull/63),
  same branch `cursor/ui-skeleton-htmx-aa8b`. Issue #29 asks the
  list to filter by type, exchange, and currency. The list already
  filtered by search, exchange, and currency. This adds type.
  Disclaimer text, the bind host, and the website link rule are
  unchanged.
- Decision: the type dropdown is built from the distinct
  `instrument_type` values the view-model returns. On this branch
  that is `stock`. The option label is `type.stock` ("akcja" /
  "stock"). The empty option is the existing "wszystkie" / "any"
  string. An unknown `type` query matches no rows and returns 200.
  A missing catalog key still renders, because `translate` returns
  the key.
- Decision, accessibility only: a skip link to `#main`, `scope="col"`
  on the list table headers, and a `:focus-visible` outline. No
  `outline: none`. No new external asset.
- Verification: no `.env`, `DATABASE_URL` unset, the CI command
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 892 passed, 119 deselected, exact 94.81%. `black --check`,
  `isort`, and `flake8` passed on the touched Python files. In the
  browser, choosing Typ "akcja" requested `type=stock` and kept the
  six demo rows. `type=etf` returned the Polish empty state and
  still offered "akcja". English showed "Type", "any", and "stock",
  plus "Skip to main content" and seven `scope="col"` headers.
- AI model: Grok 4.7 (Cursor cloud agent). Account usage was not
  available in this session.

## 2026-10-08 - /ui instrument list and detail (D4, #29)

- Scope: the first runnable UI demo, rebased onto `origin/master`
  `d7f6798` after PR #60 (the PostgreSQL harness, #9). Branch
  `cursor/ui-skeleton-htmx-aa8b`. Refs #29. This does not close #29,
  and it does not start #26, #27, #28, or #25.
  [PR #63](https://github.com/Waber/Investment-AI-Companion/pull/63).
  PR #61 (secure defaults) is still open and was not copied.
- Decision, read model: templates bind to instrument view-models.
  `CompanyDB` stays behind `app/ui/queries.py`. Every current row is
  type `stock` until #26. A description that starts with
  `[IAC-DEMO-V1]` is synthetic and shows the badge. The list filters
  in Python (`casefold`) because the demo file is small and SQLite
  `LIKE` is not the same case-fold for every character.
- Decision, website links: `website_view` is the only place that
  decides whether a stored string becomes an `href`. After stripping
  whitespace, only an `http` or `https` URL with a host is a link
  (`javascript:` and `data:` stay plain text). The template checks
  `instrument.website.href` and copies `rel` from the view-model
  (`noopener noreferrer`). An empty value uses the catalog string
  "brak danych" / "no data".
- Decision, pages: Jinja2 3.1.6 is pinned and locked. Autoescape is
  on. HTMX 2.0.10 (Zero-Clause BSD) and the CSS are files under
  `static/`; the script URL is root-relative, not a CDN. Language is
  a cookie (`ui_lang`), Polish by default, with the same catalog
  keys in PL and EN. Numbers and dates are formatted in Python, not
  with `locale.setlocale`. `python-multipart` is not added.
- Decision, demo database: `scripts/seed_demo.py --database-url`
  writes sqlite through the same create/skip rules as the HTTP
  seeder. File sqlite engines set `check_same_thread=False` so a
  sync route can use a pooled connection. The personal
  `DATABASE_URL` default is unchanged. PR #60 did not change
  `requirements.txt` or either lock, so this pin was not recompiled.
- Decision, PostgreSQL job: the UI tests are not marked
  `integration`. The default command still deselects that marker.
  The PostgreSQL job runs only `-m integration` and does not execute
  these pages. Deselected tests are not skips, so the zero-skip
  guard does not see them.
- Verification: no `.env`, `DATABASE_URL` unset during pytest.
  Dev venv `/tmp/iac-venv` (Python 3.12.3) installed from
  `requirements-dev.lock` with `--require-hashes`. Command:
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  After the rebase onto `d7f6798`: the dependency commit was
  846 passed, 119 deselected, exact 92.58%. The feature commit
  was 892 passed, 119 deselected, exact 94.79%. The docs commit
  does not change Python and repeats that 892 / 119 / 94.79%.
  `-m integration` with no `TEST_POSTGRES_DSN` was 103 passed,
  16 skipped, 892 deselected. Those 16 skips are the harness
  tests that open PostgreSQL. The UI tests are in the 892
  deselected, not in the skips.
  `black --check`, `isort --check-only`, and `flake8` passed on the
  touched Python files before the rebase. A separate venv installed
  from `requirements.lock` only, then the commands in
  `docs/demo-data.md` (with that venv's Python): seed created 6
  companies and 20 metric rows; uvicorn on `127.0.0.1:8000` returned
  200 for `/ui`, `/ui/instruments/1`, `/static/ui.css`, and the HTMX
  file. In the browser, the list filter swapped to `DEMO_US_GROWTH`
  only, the English cookie rendered "It is not financial advice",
  and `https://vistula.example.com/` was a link with
  `rel="noopener noreferrer"`.
- AI model: Grok 4.7 (Cursor cloud agent). Account usage was not
  available in this session.

## 2026-10-08 - Code Reviewer round 1 on ff300e6

- Scope: requested changes from the review of `ff300e6`, added
  after the rebase onto `d7f6798`. Each item is its own commit.
- B1: `max_length=20` stays on `FinancialMetricsCreate` only.
  `FinancialMetricsUpdate` does not set `period_type`. A SQLite
  row with a 25-character `period_type` returns HTTP 200 from
  `GET /api/v1/financial-metrics/company/{id}`. `Company` and
  `HistoricalData`, the other response models, have no write-time
  length limits. A test locks that in.
- Nit 1: README and `.env.example` say `ALLOWED_HOSTS` is
  enforced, so any other Host gets HTTP 400 `Invalid host header`.
- Nit 2: the IDE settings-errors line says to check `SECRET_KEY`
  is at least 32 characters.
- Nit 3: `ide-startup.md`, `api-demo.md`, and `demo-data.md` name
  `~/IdeaProjects/Investment-AI-Companion`. The historical cluster
  block tells the reader to substitute their own `$TMPDIR` path.
  The personal-path guard still passes.
- Nit 4: a missing `SECRET_KEY` defaults to `""`. `validate_default`
  runs the existing validator, so the error includes
  `token_urlsafe(32)` instead of a bare `Field required`.
- Nit 5: `ALLOWED_HOSTS` entries are stored in lowercase, so
  `LocalHost` is `localhost`. Whitespace and control characters
  inside an entry are rejected, so `local host` fails startup.
- Nit 6: the personal-path test requires `git grep` exit code 1.
  Exit 0 is a match. Any other code is a failed search, not a pass.
- Nit 7: the PostgreSQL `dup` versus `DUP` expected failure stays
  strict. Uppercasing makes `dup` the same unique-index 500 as
  issue #16, so the reason says that instead of claiming case
  folding has not landed.
- Follow-up on nit 4: the empty `SECRET_KEY` default made
  `test_stray_dotenv_database_url_is_ignored` fail, because `""`
  is a substring of every line. The check now runs only when the
  code default is a non-empty string. The harness key in the
  output is still required.
- Verification: SQLite CI command, 965 passed, 119 deselected,
  exact 92.79% (1145 statements, 77 missed, 256 branches, 14
  partial). DSN, isolation, and skip-guard integration tests:
  103 passed, no database. No local PostgreSQL or Docker, so the
  API-level PostgreSQL job is left to GitHub Actions.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - Rebase onto the merged PostgreSQL harness (#60, #9)

- Scope: `cursor/secure-config-provider-hygiene-c91c` rebased onto
  `origin/master` `d7f6798` after pull request #60 merged.
- Decision, journal: newest first. The secure-defaults entry stays
  above #60's entries, and those entries are kept. This branch
  keeps its own personal-path cleanup. Master's older journal
  text still names a home-directory prefix and a
  temporary-directory prefix; using that text fails
  `test_tracked_files_have_no_personal_machine_paths`.
- Decision, work-state: one next action, #24. The branch line names
  `d7f6798`. Incomplete work no longer says the PostgreSQL harness
  stays later. Alembic (#8) still does. #60's harness facts that
  are still true stay in that section, including the integration
  client on `http://127.0.0.1` and the 34-character test secret.
- #60 already reads the database URL default from `Settings` and
  does not add personal paths. No application code changed in this
  rebase for `SECRET_KEY`, `ALLOWED_HOSTS`, or CORS.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - Secure defaults, neutral paths, and provider hygiene (#45, #47, #50)

- Scope: #45 (secure config defaults), #47 (neutral defaults and a
  personal-path guard), and #50 (provider-data hygiene and ticker
  validation) in one pull request. Branch
  `cursor/secure-config-provider-hygiene-c91c`, based on master
  `d568663`.
  [PR #61](https://github.com/Waber/Investment-AI-Companion/pull/61).
  Blank tickers on company create and fetch-company are
  rejected, which is the remaining #17 case, so this pull request
  also closes #17. Out of scope: auth (#48), the collector interface
  (#24), negative pagination (#19), duplicate ticker (#16),
  pip-audit/Dependabot (#52), and universal locks (#53).
  `docs/product-requirements.md` was not edited.
- Decision, ALLOWED_HOSTS: enforced with Starlette
  `TrustedHostMiddleware`. The default is `localhost` and
  `127.0.0.1`. The middleware is added after CORS so it is the
  outermost layer. A host that is not in the list gets HTTP 400
  and the plain text `Invalid host header`. The port is stripped
  before the comparison, so `127.0.0.1:8000` is accepted. Test
  clients use `base_url="http://127.0.0.1"`. The setting stays
  because an unused security-looking list would be misleading.
- Decision, SECRET_KEY: kept and required. Nothing signs tokens
  with it yet, but `GET /api/v1/test-config` reports whether it is
  set, and a default or a placeholder would look like a real
  secret. There is no default. Empty, whitespace, `your-secret-key-here`,
  and `replace-this-in-local-env` fail settings construction.
  Tests and the demo set their own value. `.env.example` leaves
  the key empty and shows how to generate one.
- Decision, DEBUG and test-config: `DEBUG` defaults to false.
  `/api/v1/test-config` stays registered. When DEBUG is off the
  route returns 403. When DEBUG is on the body is presence flags
  only (check marks), never secret values or the database URL.
- Decision, CORS: pydantic-settings stays at 2.1.0. `NoDecode` is
  not in that release, and both hashed locks are unchanged. The
  field `BACKEND_CORS_ORIGINS` is a `str`. A validator accepts a
  comma-separated string, a JSON list string, and a Python list,
  then stores canonical origin strings. `settings.cors_origins`
  is the list the app reads. An invalid URL fails settings
  construction with a clear error. An empty string means no
  origins. This is the fix for the startup crash on a
  comma-separated value: pydantic-settings JSON-decodes `list`
  fields before validators run.
- Decision, bind address: `python main.py` and the documented
  uvicorn commands bind `127.0.0.1`, not every interface.
- Decision, DATABASE_URL: the code default is
  `postgresql://investment_ai@localhost:5432/investment_ai`.
  Tests and the demo still pass their own SQLite URLs. The value
  is not required from the environment.
- Decision, personal paths: tracked files use
  `~/projects/Investment-AI-Companion` and `$TMPDIR`. Historical
  journal and plan text was edited for those paths only. A pytest
  test runs `git grep` for a personal home-directory prefix, the
  old macOS temporary-directory prefix, and the previous local
  account name. The needles are built from string pieces so the
  test file itself does not contain them. After the docs edit
  there are zero matches, so there is no allowlist.
- Decision, ticker pattern: `^[A-Z0-9._\-^=]{1,20}$` after a
  control-character check, then strip and uppercase. The issue
  example was `{1,15}` without underscore. The demo fixture uses
  underscores (`DEMO_PL_TECH`) and `DEMO_DE_INDUSTRY` is 16
  characters. The database column is `String(20)`. The pattern
  matches the column and keeps the fixture loadable. It accepts
  `PKN.WA`, `CDR.WA`, `VWCE.DE`, `BRK-B`, `^GSPC`, `EURUSD=X`,
  and a 20-character symbol. It rejects 21 characters, blank,
  whitespace-only, CR/LF, and other control characters. Control
  characters are rejected before strip, so `"AAPL\n"` is not
  turned into `AAPL`. `None` still means "field omitted" on
  update. Currency keeps the letters it was sent with. Yahoo's
  `GBp` means pence, and rewriting it to `GBP` would treat the
  amount as pounds.
- Decision, provider errors: in `fetch_company_data`, pydantic
  `ValidationError` is caught before `ValueError` (it is a
  subclass) and returned as HTTP 502 with the fixed detail
  `Provider returned invalid company data`. The body does not
  include provider input. The log records field names and error
  types, and the ticker with `%r`. It does not call
  `logger.exception` on that error, because the exception text
  includes the input. Uniqueness `ValueError` stays HTTP 400
  with the business message. `update` returning `None` stays
  HTTP 500 with `Failed to update company`, and that path now
  logs the ticker. Unexpected exceptions stay HTTP 500 with
  `Error fetching company data`.
- `fetch-financial-metrics` was checked. It has no
  `ValidationError` or `ValueError` handler. It is still a
  placeholder. It uses the same `FetchCompanyRequest`, so a bad
  ticker is HTTP 422 before the handler runs.
- Length limits match the database columns: name 255, ticker 20,
  sector, industry, and country 100, website 500, exchange 50,
  currency 3. `description` is text and has no limit.
  `period_type` is 20 on the financial-metrics create and
  response models. Over-length user input is HTTP 422 on company
  create and update. Over-length or invalid provider data on
  fetch-company is HTTP 502.
- Log calls in `data_collection.py` and `yahoo_finance.py` pass
  the ticker as a `%r` argument. A CR/LF inside a ticker cannot
  forge a second log line. Request validation blocks those
  tickers at the API. The log tests bypass that validation and
  call the collector and the handler directly.
- History: four commits, and each one passes the CI pytest
  command. Tests are first and marked `xfail(strict=True)`, so
  the suite exits 0 while `--runxfail` shows assertion failures
  (not import errors). The fix commit removes those markers
  except the personal-path test, which still failed until the
  docs commit. That test is no longer xfail. The last commit
  only adds the pull request link.
- Client-visible behaviour: startup fails without a real
  `SECRET_KEY`. `DEBUG` defaults to false, so
  `/api/v1/test-config` is 403 until a local `.env` turns DEBUG
  on. A bad `Host` header is HTTP 400. The process binds
  `127.0.0.1`. A comma-separated `BACKEND_CORS_ORIGINS` no longer
  crashes startup. Blank, whitespace, and control-character
  tickers are HTTP 422 on company create, company update,
  fetch-company, and fetch-financial-metrics, and no row is
  written. Accepted tickers are stored uppercased and stripped.
  Over-length company fields and `period_type` are HTTP 422.
  Provider data that fails the company schema on fetch-company
  is HTTP 502 with the fixed detail above. Uniqueness is still
  HTTP 400. A missing company on update is still HTTP 500 with
  `Failed to update company`.
- Verification, from the repository root, no `.env`,
  `DATABASE_URL` unset, Python 3.12.3, packages from
  `pip install --require-hashes -r requirements-dev.lock`
  (the venv started on pip 24.0 and the lock upgraded pip):
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`.
  Test commit `e352413`: 865 passed, 51 xfailed, 14.91s, TOTAL
  92.93%. `--runxfail` failures were `AssertionError` or
  `pytest.fail`, not import errors. Fix commit `849b08a`: 918
  passed, 1 xfailed, 14.44s, exact coverage 93.41% (1035
  statements, 65 missed, 194 branches, 6 partial). Docs tree: 919
  passed in 14.56s, no xfailed, exact coverage 93.41%. Collector
  tests stay offline. `black
  --check` passed on the touched Python files. CI runs pytest
  only. `setup_database.py` still has the pre-existing flake8
  unused-import and E402 findings; those were not drive-by
  fixes. isort was applied to that file because the run command
  string changed.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available, so no percentage is
  recorded. No subagents.

### Security and QA review on `b36f7da`

Follow-up commits on the same branch. Each one started with a
failing assertion, then the fix, and the commit itself passes the
same CI pytest command. No force-push. #60 was still open, so this
branch was not rebased.

- B1, `cef67b6`: `hide_input_in_errors=True`. A missing or rejected
  `SECRET_KEY` no longer prints `DATABASE_URL` or `OPENAI_API_KEY`
  in the `ValidationError` text. 920 passed, exact coverage 93.41%.
- N1, `f94088e`: placeholders are compared with `casefold()`, and
  `SECRET_KEY` must be at least 32 characters. `token_urlsafe(32)`
  is 43 characters, which is what `.env.example` and the README
  tell you to generate. Test keys were lengthened in the same
  commit so collection still works. 924 passed, exact 93.41%.
- N2, `7a923f4`: `ALLOWED_HOSTS` is a string plus a validator, like
  CORS. A comma list and a JSON list both work. `*`, an empty
  entry, and a host that includes a port are rejected. The default
  is still `localhost,127.0.0.1`. 931 passed, exact 92.53%.
- N3, `2c94486`: company-name success logs and the collector's
  `str(e)` logs use `%r`. A newline in the name or the exception
  text cannot start a second log line. 933 passed, exact 92.53%.
- N4, `9cc3e0e`: `isascii()` runs before `strip` and `upper`, so
  `aapl` plus a line separator, a no-break space plus `aapl`, and
  `ıbm` are HTTP 422. 936 passed, exact 92.56%.
- N5, `d5c5570`: 422 errors still include `input`, because
  `tests/test_validation_errors.py` checks short values such as
  `inf` and a nested structure. Strings longer than 100 characters
  are cut, so a 200k-character name does not come back in the
  body. `description` is capped at 5000 characters on create and
  update only. The column is `Text`. 5000 is about a page, enough
  for a provider summary, and a longer row already stored can
  still be read. 938 passed, exact 92.71%.
- N6, `531fb00`: a CORS origin must be `http` or `https` with a
  host and an optional port. A path other than `/`, userinfo, a
  query, a fragment, or `*` is rejected at startup. 946 passed,
  exact 92.46%.
- N7, `7c4f7c9`: `fetch_company_data` no longer calls `.upper()`
  again. The request model already did. 947 passed, exact 92.46%.
- QA, documented commands, `8afeafb`: the demo `DATABASE_URL`
  export used single quotes, so `$TMPDIR` never expanded. It is
  double-quoted. A test scans the guides for any other
  single-quoted `$TMPDIR` or `~/`. There were no others. 948
  passed, exact 92.46%.
- QA, currency, `7bb9ee0`: `GBp` is stored and read back unchanged.
  Currency is three letters, and the case is not rewritten.
  Yahoo's `GBp` means pence, and rewriting it to `GBP` would
  treat the amount as pounds. 949 passed, exact 92.49%.
- QA, read model, `88f3250`: ticker, length, and ASCII checks apply
  to create and update only. `GET /companies/` returns 200 when a
  row inserted past the model has a blank ticker. 950 passed,
  exact 92.57%.
- Security and QA approved at `f1072cc`. The pull request now
  says `Closes #50`. Follow-ups stay tracked separately. It still
  closes #45, #47, and #17. fetch-company truncates a provider
  description to the first 5000 characters, with no ellipsis, so
  a long Yahoo summary is stored instead of returning HTTP 502.
  User create and update still reject anything longer with HTTP
  422. 951 passed, exact 92.63%. #60 is a separate PostgreSQL
  harness on the same base. Whichever lands second has to point
  its test client at `http://127.0.0.1`, stop hard-coding the old
  database URL default, clear the personal paths the git-grep
  guard flags, and refresh the work-state line that says `#9 stays
  later`.
- The company read model keeps `website` as plain text. A stored
  value that is not a URL still returns HTTP 200 from
  `GET /companies/`. Create and update still require a URL. 952
  passed, exact 92.63%.
- A CORS origin that includes userinfo fails startup without
  repeating the username or password. 953 passed, exact 92.63%.
- IPv6 CORS origins are not supported for now.
  ``http://[::1]:3000`` is rejected with that reason. The old
  branch that tried to put the brackets back never ran, because
  ``AnyHttpUrl`` receives the host without them. 954 passed,
  exact 92.77%.

## 2026-10-08 - Module-level skips fail the PostgreSQL job (#9)

- Scope: QA approved `5aa1ccf` and sent it to Code Reviewer.
  One low follow-up: `pytest.skip(allow_module_level=True)` left
  the PostgreSQL job green (`5 passed, 1 skipped`, exit 0). That
  skip is a collection report. `pytest_runtest_logreport` never
  sees it.
- Decision: `pytest_collectreport` records the same skips as the
  per-test hook. Expected failures (`wasxfail`) stay ignored.
  The same node id is stored once. The failure banner names the
  first three node ids and, when there are more, how many remain.
  The default SQLite job still does not set `REQUIRE_POSTGRES`.
- Verification, from the repository root, no `.env`,
  `DATABASE_URL` unset, Python 3.12.3: the CI pytest command
  -> 846 passed, 119 deselected in 12.43s, exact 92.58%.
  `REQUIRE_POSTGRES=1` and the local test DSN with
  `-m integration` -> 117 passed, 2 xfailed, 846 deselected in
  4.15s, exit 0. `test_skip_guard.py -m integration` -> 8 passed
  in 1.07s, including a child process whose module-level skip
  exits 1 and names `test_mod.py`. `black`, `isort --check-only`,
  and `flake8` passed on the touched Python files. GitHub Actions
  for this commit follows the push.
- Work-state next action: unchanged. #45 and #47 together, with
  #50 if that fix stays small. Then #24, #19, #25, and #26 (with
  #16 and #17).
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - Rebase onto #59 and three review nits (#9)

- Scope: rebase `cursor/postgres-integration-harness-fc54` onto
  `origin/master` `f66f26b` (issue #59, requirements v0.3). The
  journal keeps both histories, newest first. Code Reviewer
  approved `4960a42` with three nits. Two items stay for later:
  the private pytest frame walk in `env_isolation`, and `PGPORT`
  in the denylist identity.
- Decision, zero skips: `pytest_sessionfinish` in
  `tests/integration/conftest.py` fails the session when
  `REQUIRE_POSTGRES=1` and any test was skipped. Deselected tests
  are not skips. An expected failure is not a skip either: pytest
  reports it with ``outcome == "skipped"`` and sets ``wasxfail``.
  An already failing session keeps its status. The default SQLite
  job does not set `REQUIRE_POSTGRES`.
- Decision, case collision: the expected failure cites PRD open
  question 10 and I1 issue #26.
- Decision, setup: the two expected-failure tests create `DUP`
  in the test body and add the strict xfail marker only after
  that create returns 201. Pytest reports a fixture failure
  inside an already-marked xfail test as xfailed, so the marker
  is added late. A failed create is a normal failure. A pass
  after the marker is a strict XPASS.
- Work-state next action: unchanged. #45 and #47 together, with
  #50 if that fix stays small. Then #24, #19, #25, and #26 (with
  #16 and #17).
- Verification, from the repository root, no `.env`,
  `DATABASE_URL` unset, Python 3.12.3: the CI pytest command
  -> 846 passed, 116 deselected in 8.14s, exact 92.58%.
  `-m integration` with the local test DSN -> 114 passed, 2
  xfailed, 0 skipped in 3.06s. The two target tests with no DSN
  -> 2 skipped. The same tests with `REQUIRE_POSTGRES=1` and no
  DSN -> 1 error, exit 1. `black`, `isort --check-only`, and
  `flake8` passed on the touched Python files.
  GitHub Actions
  [run 37841595814](https://github.com/Waber/Investment-AI-Companion/actions/runs/37841595814)
  on `3ebd6b0` failed the PostgreSQL job: the guard counted the
  two expected failures as skips. The follow-up ignores
  ``wasxfail``.
  [run 37841966780](https://github.com/Waber/Investment-AI-Companion/actions/runs/37841966780)
  on `135bc59bcb851626683902c44121e6e29eb24ec0` is green. SQLite
  job 846 passed, 116 deselected in 16.90s. PostgreSQL job 114
  passed, 2 xfailed, 846 deselected in 4.88s. The summary has
  no skipped tests, and the job stayed green with
  `REQUIRE_POSTGRES=1`.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - Review follow-up on requirements v0.3

- Scope: documentation only, one commit on top of `55cc070`. The
  disclaimer stays in both phases, including on post-demo signals.
  Only the no-buy/sell rule is demo-only. The hosting note is research
  input, not a decision. `docs/work-state.md` is unchanged.
- OVH: the heading "OVH VPS 2027 range" was left as written. OVHcloud's
  VPS page and the 2026 blog post "VPS 2027: OVHcloud's new server
  range" use that name. VPS-1 is the entry model in that range.
- AI model: Grok 4.7 (Cursor cloud agent). Account usage was not
  available in this session.

## 2026-10-08 - Product requirements v0.3 and hosting research

- Scope: documentation only, on a branch from `origin/master` `d568663`.
  `docs/product-requirements.md` is the Project Manager's v0.3 source,
  applied with the PM's v0.2-to-v0.3 diff on top of master.
  `docs/research/hosting-options.md` is the Researcher's hosting note,
  verbatim. No `.py` files, workflows, or config files were edited.
  `docs/work-state.md` is unchanged. The live next action stays #45
  and #47 together.
- Decision: "No authentication, no hosting" and "the score is never a
  buy/sell signal" apply to the demo phase only. Section 12 is the
  PM's post-demo direction (server for the owner, login, private
  holdings, scheduled scanner with signals and notifications).
  Refs #48, #56, #57 and #58. This does not close them.
- Merge with PR #51: two hunks did not apply on the #51 roadmap text.
  The P6 row and the dependency bullet that starts "On 2026-10-08 the
  Project Manager moved #11's security/deps part" stay exactly as on
  master, including the note that the `yfinance>=1.7` pin moved with
  that security/deps part. The P7 row, the issue map (#48, #54–#58),
  the P7 dependency line, and section 12 are the PM's wording.
- There is no `docs/research/README`. The hosting note has no relative
  links to rewrite.
- AI model: Grok 4.7 (Cursor cloud agent). Account usage was not
  available in this session.
- Verification: GitHub Actions Tests run 37833690203 succeeded on
  `786e1e0` (the content commit). Job `pytest (Python 3.12, SQLite)`
  completed with conclusion success.
  https://github.com/Waber/Investment-AI-Companion/actions/runs/37833690203

## 2026-10-08 - PGHOSTADDR applies even when the URL names a host (#9)

- Scope: QA re-check of `3f9de18` approved the four earlier
  findings. One remaining bypass: libpq dials `PGHOSTADDR` even
  when the URL already names a host. A localhost URL with
  `PGHOSTADDR=127.0.0.99` connected to `127.0.0.99`. `PGSERVICE`
  can load a service file that names another server. `PGHOST`
  does not override an explicit host.
- Decision: `decide_test_dsn` now checks `PGHOSTADDR` and
  `PGSERVICE` on every URL. `PGHOSTADDR` must be loopback
  (`localhost`, `127.0.0.1`, or `::1`). Any `PGSERVICE` value is
  refused. `PGHOST` is still checked only when the URL has no
  host. `TEST_POSTGRES_ALLOW_REMOTE=1` does not relax these
  checks. A remote `PGHOST` next to a localhost URL is still
  accepted, and a loopback `PGHOSTADDR` is still accepted.
- Verification, from the repository root, no `.env`,
  `DATABASE_URL` unset, Python 3.12.3, packages from
  `requirements-dev.lock`:
  the CI pytest command -> 846 passed, 111 deselected in 13.37s,
  exact 92.58%. `tests/integration/test_postgres_dsn.py -m integration`
  -> 83 passed in 0.11s. Collection of `-m integration` is 111
  tests (95 do not open PostgreSQL; 16 hit the database: 14
  pass and 2 xfail when a server is configured). `black
  --check`, `isort --check-only`, and `flake8` passed on
  `tests/integration/postgres_dsn.py` and
  `tests/integration/test_postgres_dsn.py`. The database tests
  were not re-run; this change does not open a connection.
  GitHub Actions for this commit follows the push. The previous
  code head `64acc52` is green in
  [run 37838815029](https://github.com/Waber/Investment-AI-Companion/actions/runs/37838815029):
  SQLite 846 passed, 108 deselected in 18.22s. PostgreSQL 106
  passed, 2 xfailed, 846 deselected in 2.96s.
- Work-state next action: unchanged. #45 and #47 together, with
  #50 if that fix stays small, until #61 lands.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.
## 2026-10-08 - DSN query guard and merge-safe integration import (#9)

- Scope: QA follow-up on `c9b7302`, applied on top of `1fc4edb`.
  libpq query parameters and environment variables could point the
  connection at a different database than the allowlist checked.
  Issue #16 does not include case-insensitive tickers. Pull
  request #61 requires `SECRET_KEY` before `Settings()` can be
  built.
- Decision, query and environment: `decide_test_dsn` refuses
  `dbname`, `database`, `hostaddr`, and `service` in the query
  string. A `host` query value is accepted only when every
  comma-separated piece is localhost, `127.0.0.1`, `::1`, or an
  absolute socket path (`?host=/socket/dir` still passes). When
  the URL has no host, `PGHOST` must be local, `PGHOSTADDR` must
  be loopback, and `PGSERVICE` is refused. `TEST_POSTGRES_ALLOW_REMOTE=1`
  does not relax those checks. Only the exact value `1` enables
  the remote-host override.
- Decision, `.env` denylist: `dotenv_values` reads `DATABASE_URL`
  from a `.env` file without applying it, and that URL is refused
  as an application database. The root conftest also treats
  `-qm integration`, an empty `-m` value, and `pytest.main` as
  selecting the marker, using the marker expression pytest has
  already parsed. If the marker is selected, a `.env` exists, and
  isolation did not run, configuration raises `UsageError`.
- Decision, secret: before the isolated import, the root conftest
  sets `SECRET_KEY` with `setdefault` to a 34-character throwaway
  that is not a known placeholder. A shell-exported secret is
  left in place. The default SQLite command does not take this
  path. `tests/conftest.py` was not modified.
- Decision, #16: the current test still expects 500 for an exact
  duplicate `DUP`, then a different ticker `OTHER` to show the
  session recovered. It no longer asserts that `dup` is stored.
  A strict xfail covers the #16 target (exact duplicate is 400 or
  409 and one row). A second strict xfail covers case collision
  and names ticker normalization, not #16. Both start from a
  fixture that creates `DUP`, so a failed create is an error
  rather than an expected failure.
- Verification, from the repository root, no `.env`,
  `DATABASE_URL` unset, Python 3.12.3, packages from
  `requirements-dev.lock`:
  the CI pytest command -> 846 passed, 108 deselected in 13.83s,
  exact 92.58%. Node id without the marker -> 1 deselected,
  exit 5. `-m integration` with the local test DSN -> 106 passed,
  2 xfailed, 846 deselected in 3.65s. Of those 108 integration
  tests, 92 do not open PostgreSQL and 16 hit the database (14
  passed, 2 xfailed). `black`, `isort --check-only`, and
  `flake8` passed on the touched Python files.
  GitHub Actions
  [run 37838815029](https://github.com/Waber/Investment-AI-Companion/actions/runs/37838815029)
  on `64acc52326c638f9ae8c6d645345fde8e751e509`: SQLite job
  846 passed, 108 deselected in 18.22s. PostgreSQL job
  106 passed, 2 xfailed, 846 deselected in 2.96s.
  The previous head `1fc4edb` is green in
  [run 37837340255](https://github.com/Waber/Investment-AI-Companion/actions/runs/37837340255):
  SQLite 846 passed, 68 deselected in 16.98s. PostgreSQL 67
  passed, 1 xfailed, 846 deselected in 2.86s.
- Work-state next action: unchanged. #45 and #47 together, with
  #50 if that fix stays small, until #61 lands. Then #24, #19,
  #25, and #26 (with #16 and #17). The sentence that the harness
  stays later is updated when this branch rebases onto #61.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.
## 2026-10-08 - Integration client host and neutral paths (#9)

- Scope: follow-up on `cursor/postgres-integration-harness-fc54`
  after
  [Actions run 37836507848](https://github.com/Waber/Investment-AI-Companion/actions/runs/37836507848)
  went green on `c9b7302`. Pull request #61 is still open, so
  this branch is not rebased onto it.
- Decision, client host: `postgres_client` uses
  `base_url="http://127.0.0.1"`. #61 adds `TrustedHostMiddleware`
  that allows `localhost` and `127.0.0.1`. The name `testserver`
  would be HTTP 400 and would fail the PostgreSQL API tests
  after that merge. `tests/conftest.py` is still untouched.
- Decision, paths: text added by this pull request no longer
  contains a personal account name or a machine-specific home or
  temporary directory. DSN tests read the application default from
  `Settings.model_fields` instead of copying a role name. Example
  URLs use the role `user`. The README names the refused database
  as `investment_ai` on localhost. Historical journal and
  work-state paths that were already on master are left for #61,
  which rewrites those same lines. Rewriting them here would
  conflict with that edit.
- Not in this commit: the work-state sentence "#9 stays later".
  #61 adds that sentence in its new top section. This branch
  updates it when it rebases onto #61.
- Verification, same environment as the allowlist entry:
  default suite 846 passed, 68 deselected, exact 92.58%.
  `-m integration` with the local test DSN: 67 passed, 1
  xfailed. `black`, `isort --check-only`, and `flake8` passed
  on the touched Python files.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.
## 2026-10-08 - PostgreSQL harness review follow-up (#9)

- Scope: QA and PM follow-up on the harness in
  `cursor/postgres-integration-harness-fc54`, still based on
  `origin/master` `d568663`. The PM accepted the GitHub Actions
  service container and is editing issue #9. Alembic
  upgrade/downgrade on PostgreSQL moves to #8 and is not in this
  change. The disposable `scripts/test_postgres.py` runner and its
  cleanup tests are dropped. `.env` isolation before the
  application import stays in #9 and is in this change.
- Decision, allowlist: refusing only the application URL was not
  enough. The harness drops and truncates tables, so any other
  name would have been destroyed. `decide_test_dsn` now refuses a
  database name unless it contains `test` as its own word
  (`investment_test` passes; `testing`, `testdb`, and
  `investment_ai` do not). The host must be localhost,
  `127.0.0.1`, `::1`, or a Unix socket, unless
  `TEST_POSTGRES_ALLOW_REMOTE=1`. That override does not relax
  the name rule or the application-database check. The CI URL
  `postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  already passes, so the database was not renamed and the job
  does not set the override.
- Decision, image pin: the PostgreSQL job uses
  `postgres:16.15@sha256:ca0bd484cb98bf4b24eb1010e73fb3fcbd6714d240fbc1a10eea5b7dbecb641d`.
  That digest is the `postgres:16` image the earlier CI run
  pulled. The README tells a local Docker run to use the same
  image and `TEST_POSTGRES_DSN`.
- Decision, `.env` isolation: `Settings` reads `env_file=".env"`
  from the process working directory. pytest loads the repository
  root `conftest.py` before `tests/conftest.py`, and
  `tests/conftest.py` imports the application at module level.
  When the command selects the `integration` marker (pytest's own
  `-m` grammar; the last `-m` wins over `PYTEST_ADDOPTS`; no `-m`
  means this repo's addopts, which deselects the marker), the
  root conftest imports `app.core.config`, `app.core.database`,
  and `main` from an empty temporary directory. The later import
  reuses that module, so a `.env` in the original directory is
  not applied. A `DATABASE_URL` exported in the shell is still
  read. The default SQLite command does not select the marker, so
  it does not take this path. `tests/conftest.py` was not
  modified.
- Decision, issue #16: the current-behaviour test stays (duplicate
  `DUP` is 500, and `dup` is stored). A second test expects 400
  or 409 and one row, with `strict` xfail. When the fix lands,
  that marker has to be removed or the suite fails. A fixture
  setup error is not an expected failure.
- Docstring only: `SET TIME ZONE` stays after COMMIT. Only
  ROLLBACK reverts it. The `begin` listener still sets
  `Europe/Warsaw` on every transaction. Behaviour is unchanged.
- Verification, from the repository root, no `.env`,
  `DATABASE_URL` unset, Python 3.12.3, packages from
  `requirements-dev.lock`:
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 846 passed, 68 deselected in 12.84s, no warnings summary,
  TOTAL 92% (exact 92.58%).
  Node id without the marker -> 1 deselected, exit 5.
  `-m integration` with `TEST_POSTGRES_DSN` unset -> 53 passed,
  15 skipped, exit 0. The 53 do not open PostgreSQL (45 DSN
  checks and 8 `.env` checks). The 15 database tests skip.
  The same command with
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  -> 67 passed, 1 xfailed, 846 deselected in 2.00s on the local
  PostgreSQL 16.15. The xfail is the #16 target test.
  `REQUIRE_POSTGRES=1` with the variable unset failed in fixture
  setup, exit 1.
  `black --check`, `isort --check-only`, and `flake8` passed on
  `conftest.py` and `tests/integration`.
  GitHub Actions
  [run 37836507848](https://github.com/Waber/Investment-AI-Companion/actions/runs/37836507848)
  on `c9b7302`: SQLite job 846 passed, 68 deselected in 17.49s,
  TOTAL 93%. PostgreSQL job 67 passed, 1 xfailed, 846 deselected
  in 2.68s on PostgreSQL 16.15 (Debian 16.15-1.pgdg13+2).
- Work-state next action: unchanged. #45 and #47 together, with
  #50 if that fix stays small. Then #24, #19, #25, and #26 (with
  #16 and #17). #8 and #16 stay open. #20 stays open until
  review accepts the PostgreSQL run.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - PostgreSQL integration test harness (#9)

- Scope: issue #9, on a branch from `origin/master` `d568663`.
  Branch `cursor/postgres-integration-harness-fc54`.
  Implementation commit `e242341`. SQLite stays the default
  database. No new package. Alembic is unchanged.
- Decision, opt-in: tests under `tests/integration/` carry the
  existing `integration` marker. `addopts` still passes
  `-m "not integration"`. `python -m pytest` deselects them.
  `pytest -m integration` replaces that expression and runs them.
  A node id without `-m integration` stays deselected and exits 5.
- Decision, configuration: the database URL is
  `TEST_POSTGRES_DSN`. When it is unset, database fixtures skip
  with a message that names the variable and an example URL.
  `REQUIRE_POSTGRES=1` (the CI job) fails that case instead of
  skipping, so a missing CI variable cannot go green on skips.
  DSN comparison tests in `tests/integration/test_postgres_dsn.py`
  do not open a connection, so they still run when the variable
  is unset.
- Decision, refuse the application database: the harness compares
  the test URL with `settings.DATABASE_URL` and with the code
  default (database name `investment_ai` on localhost).
  The same host (localhost, 127.0.0.1, ::1, or a Unix socket),
  port, and database name match even when the role or the driver
  suffix differs. A match fails the run before any connection.
  The tests then drop and recreate only their own tables.
- Decision, schema: `Base.metadata.create_all` on the test
  engine. Issue #8 is still open. `alembic.ini` has
  `version_num_format = %04d`, which crashes Alembic commands
  (the value needs `%%04d`). There is no baseline revision. The
  integration test asserts `alembic_version` is absent and that
  `period_end` is `timestamp with time zone`.
- Decision, CI: a second job, `pytest (Python 3.12, PostgreSQL)`,
  uses a `postgres:16` service container and
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`.
  The SQLite job is unchanged: same checkout SHA,
  `persist-credentials: false`, hashed install from
  `requirements-dev.lock`, and the same pytest flags including
  `--cov-fail-under=80`. The PostgreSQL job does not pass
  coverage flags. No `pytest-postgresql` dependency.
- Decision, session zone: each transaction runs
  `SET TIME ZONE 'Europe/Warsaw'`. December is UTC+1 there, so a
  value shifted into the session zone does not read back as the
  UTC instant. The server default can stay UTC.
- Behaviour pinned on PostgreSQL: `+02:00`, `Z`, and naive
  `period_end` read back as the UTC instant through the API and
  the ORM, and as the UTC wall clock from
  `period_end AT TIME ZONE 'UTC'`. Five other spellings of
  `2025-12-31T00:00:00Z` return 400 with the uniqueness detail,
  and one row remains (issue #20). A direct ORM insert of that
  same instant raises `IntegrityError` on
  `uq_metrics_company_period`. A missing company is 400 from the
  API and `IntegrityError` from a direct insert. `DELETE FROM
  companies` is rejected by `financial_metrics_company_id_fkey`
  while metrics exist. Deleting the company through the ORM
  removes the metrics. After that constraint error, the same
  session can commit a new row.
- Issue #16 is recorded, not fixed. A second company with ticker
  `DUP` returns 500 and `{"detail":"Internal server error"}`.
  Ticker `dup` is stored as a second row.
- `tests/conftest.py` was not modified. The SQLite `client`
  fixture is untouched. PostgreSQL fixtures live in
  `tests/integration/conftest.py`: `postgres_engine` (session),
  `postgres_session_factory` (truncates `companies` and
  `financial_metrics` around each test), and `postgres_client`
  (async HTTP client, `init_database_on_startup=False`). The
  only edit under the existing tests tree is the docstring in
  `tests/test_known_defects.py`, which now points at the
  PostgreSQL duplicate-instant test.
- Out of this pull request: the disposable local cluster runner
  (`scripts/test_postgres.py`) and Alembic upgrade/downgrade.
  The runner would be a new script under `scripts/`, which is
  inside the coverage gate, and the task asked for the GitHub
  Actions service container instead of a Python-managed server.
  Migrations wait for #8.
- Verification, from the repository root, no `.env`,
  `DATABASE_URL` unset, Python 3.12.3, packages from
  `requirements-dev.lock`:
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 846 passed, 37 deselected in 13.55s, no warnings summary,
  TOTAL 92% (exact 92.58%). Same passed count as master
  `d568663`.
  Node id without the marker:
  `python -m pytest -q -p no:cacheprovider tests/integration/test_postgres.py::test_server_is_postgresql`
  -> 1 deselected, exit 5.
  `python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning -m integration`
  with `TEST_POSTGRES_DSN` unset -> 23 passed, 14 skipped,
  exit 0. The skip text is: PostgreSQL integration tests need
  `TEST_POSTGRES_DSN` set to a database that is not the
  application's `DATABASE_URL`.
  The same `-m integration` command with
  `TEST_POSTGRES_DSN=postgresql://postgres:postgres@127.0.0.1:5432/investment_test`
  -> 37 passed, 846 deselected in 1.06s.
  Server version from that run: `PostgreSQL 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1) on x86_64-pc-linux-gnu, compiled by gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, 64-bit`.
  Pointing `TEST_POSTGRES_DSN` at the code default, and setting
  `REQUIRE_POSTGRES=1` with the variable unset, each failed in
  fixture setup before a connection, exit 1.
  `black`, `isort --check-only`, and `flake8` passed on
  `tests/integration` and `tests/test_known_defects.py`.
  The docs tree, measured before this commit: 846 passed,
  37 deselected in 13.00s, exact 92.58%.
  GitHub Actions on `8bfd7ba`
  ([run 37834076658](https://github.com/Waber/Investment-AI-Companion/actions/runs/37834076658)):
  SQLite job 846 passed, 37 deselected in 9.90s, TOTAL 93%.
  PostgreSQL job 37 passed, 846 deselected in 1.20s.
  Service version: `PostgreSQL 16.15 (Debian 16.15-1.pgdg13+2) on x86_64-pc-linux-gnu, compiled by gcc (Debian 14.2.0-19) 14.2.0, 64-bit`.
- Work-state next action: unchanged. #45 and #47 together, with
  #50 if that fix stays small. Then #24, #19, #25, and #26 (with
  #16 and #17). This harness is done. #8 and #16 stay open.
  #20's PostgreSQL check now has a test; the issue stays open
  until review accepts that run.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - Security dependencies, hashed locks, and Actions SHAs (#11, #46)

- Scope: the security/deps part of #11, on a branch from
  `origin/master` `7120577`. Branch
  `cursor/security-deps-hashed-lock-79f1`.
  [PR #51](https://github.com/Waber/Investment-AI-Companion/pull/51).
  #46 is included because the workflow file changed. No Gemini
  adapter, no UI, and no yfinance cache or throttle adapter.
- Decision, one pull request: FastAPI 0.104.1 to 0.143.0 still uses
  Pydantic v2 (locked 2.13.5, floor `>=2.9.0,<3`). Starlette is
  locked at 1.7.0. The suite needed one test change. That is not a
  Pydantic major bump and not a broad behaviour rewrite, so black,
  pytest, yfinance, the removals, the split, and the lock stay in
  this pull request. A follow-up pull request was not opened.
- Decision, Starlette floor: the three named CVEs are fixed in
  0.36.2, 0.40.0, and 0.47.2. The direct pin is `starlette>=1.3.1`
  so resolution also clears the later Starlette advisories that
  pip-audit reports for the 0.x line, through CVE-2026-54283.
  FastAPI 0.135.2 is the first line whose own floors are
  `starlette>=0.46.0` and `pydantic>=2.9.0`. The lock selects
  FastAPI 0.143.0, which allows Starlette 1.7.0.
- Decision, pytest-asyncio: async tests and `tests/conftest.py`
  use `pytest_asyncio` fixtures, so the plugin stays. 0.21.1 does
  not run on pytest 8 or later. The dev file requires
  `pytest-asyncio>=1.0`. The lock installs 1.4.0, which accepts
  pytest 9. scikit-learn is removed. Nothing imports `sklearn`.
- Decision, jinja2 and python-multipart: not pinned. No module
  imports them, and there is no `/ui` template tree yet. D4 and D5
  add the pins when the UI needs them.
- Decision, google-genai: not pinned. It waits for the Gemini
  adapter. `pip install --dry-run google-genai` against the dev
  lock's environment would install `google-genai` 2.29.0. Installed
  FastAPI, Pydantic 2.13.5, httpx 0.28.1, and requests 2.34.2
  already satisfy it. The dry-run would downgrade `websockets`
  from 17.2 (pulled by yfinance 1.7) to 16.1.1, because
  google-genai 2.29.0 requires `websockets<17`. yfinance accepts
  `websockets>=13`, so 16.1.1 still fits. The adapter work should
  regenerate the lock with that constraint included.
- Decision, pandas and numpy: tests import pandas, so
  `requirements-dev.txt` pins `pandas>=1.3.0` (locked 3.0.6).
  numpy is only an `importorskip` in one test. The direct numpy
  pin is removed. yfinance pulls numpy 2.5.3, so that test runs.
  beautifulsoup4 is the same kind of transitive pin: removed as a
  direct requirement, present as 4.15.0 because yfinance needs it.
- Removed direct pins, after grep showed no import under `app/`,
  `main.py`, `scripts/`, or `tests/`: aiohttp, nltk, python-jose,
  passlib, bcrypt, openai, selenium, pandas-datareader, spacy,
  elasticsearch, redis, sphinx, sphinx-rtd-theme, scikit-learn.
  `REDIS_URL`, `ELASTICSEARCH_URL`, and `OPENAI_API_KEY` remain
  settings fields. They are strings, not client libraries.
- httpx stays, in the dev file. Tests use `httpx.AsyncClient` and
  `ASGITransport`. The application does not import httpx.
- Code change: `tests/test_validation_errors.py` calls
  `ValidationError.errors(include_url=False)`. FastAPI 0.143
  builds the request error that way, so the 422 body has no
  Pydantic documentation link. The custom handler still encodes
  the errors FastAPI passes in.
- Client-visible behaviour from FastAPI 0.143 and Starlette 1.7,
  checked against the installed app: when `BACKEND_CORS_ORIGINS`
  is set, every response includes `Vary: Origin`, including a
  request that sends no `Origin` header. An empty CORS list does
  not add that header. A CORS preflight's
  `Access-Control-Allow-Methods` includes `QUERY` (with DELETE,
  GET, HEAD, OPTIONS, PATCH, POST, and PUT). The OpenAPI
  `ValidationError` schema includes `input` and `ctx`. The
  `/api/v1/test-config` 200 schema sets `additionalProperties` to
  true. A 422 detail object has `type`, `loc`, `msg`, and `input`.
  It no longer includes `url`.
- Python 3.12 is the minimum. The locked numpy 2.5.3 declares
  `Requires-Python >=3.12`.
- `--strip-extras` on the runtime compile does not change pins or
  hashes, so `requirements.lock` was left as compiled without that
  flag. The same flag on the dev compile changes one line,
  `coverage[toml]==7.16.2` to `coverage==7.16.2`, and the hashes
  stay the same. `requirements-dev.lock` was regenerated with the
  flag. The documented commands pass `--strip-extras`.
- History: four commits, and each one passes the CI pytest
  command. The dependency commit carries the requirements split,
  both hashed locks, the workflow change to
  `pip install --require-hashes -r requirements-dev.lock`, and the
  `include_url=False` test fix. Action tags stay on that commit.
  The CI commit pins `actions/checkout` and `actions/setup-python`
  to commit SHAs. The style commit is the Black 26 reformat only.
  Docs are last. Per-commit results are in the verification
  section below.
- Black 26.10.0 reformatted 14 legacy files in its own commit.
  `black --check` then passes on `app`, `main.py`,
  `setup_database.py`, and `tests`. isort and flake8 still report
  the previous import-order, unused-import, and long-line findings
  on those paths. CI runs pytest and does not run the linters.
- Gaps between the floor in the text files and the locked install:
  FastAPI 0.143.0 (floor 0.135.2), Starlette 1.7.0 (floor 1.3.1),
  Pydantic 2.13.5 (was 2.6.1, floor `>=2.9.0,<3`), python-dotenv
  1.2.4 (floor 1.2.2), requests 2.34.2 (floor 2.33.0), pytest
  9.1.1 (floor 9.0.3), pytest-asyncio 1.4.0 (floor 1.0), pytest-cov
  7.1.0 (floor 4.1.0), black 26.10.0 (floor 26.3.1), httpx 0.28.1
  (floor 0.25.2), pandas 3.0.6 (floor 1.3.0), yfinance 1.7.0
  (floor 1.7), pip-tools 7.6.2 (floor 7.0). Exact pins that match
  the lock: uvicorn 0.24.0, pydantic-settings 2.1.0, SQLAlchemy
  2.0.23, psycopg2-binary 2.9.9, alembic 1.12.1, isort 5.12.0,
  flake8 6.1.0, mypy 1.7.1.
- The previous flat `requirements.txt` installs on Python 3.12.
  GitHub Actions run
  [37780801408](https://github.com/Waber/Investment-AI-Companion/actions/runs/37780801408)
  on master `7120577` installed that file on Python 3.12 and the
  Tests job succeeded. The new dev lock also installs on Python
  3.12. A clean venv whose pip was 24.0 accepted
  `pip install --require-hashes -r requirements-dev.lock` and the
  same command for `requirements.lock`.
- Verification, from the repository root, no `.env`,
  `DATABASE_URL` unset, Python 3.12.3, packages from the dev lock:
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 846 passed in 12.42s, no warnings summary, TOTAL 92% (exact
  92.58%). The 80% gate passed. `coverage report --precision=2`
  reports the same total. Collector tests are in that run and stay
  offline. `pip-audit -r requirements.lock` and
  `pip-audit -r requirements-dev.lock` both reported no known
  vulnerabilities. CI runs pytest only, so these checkouts were
  not asked to pass black, isort, or flake8. Each commit was
  checked out and the command above was run in a Python 3.12.3
  virtualenv installed with
  `pip install --require-hashes -r requirements-dev.lock` from
  that commit. The lock blob is the same on every commit
  (`9b70931`). No warnings summary on any run. Exact coverage
  is 92.58% on every run (`coverage report --precision=2`).
  `a585a01` (deps): 846 passed in 12.75s.
  `912c12b` (Actions SHAs): 846 passed in 12.57s.
  `3bbea71` (Black): 846 passed in 12.79s.
  The docs tree, measured before this commit: 846 passed in
  12.92s.
- Work-state next action: #45 and #47 together, with #50 if that
  fix stays small. Then #24, #19, #25, and #26 (with #16 and #17).
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - Fetch-company 500 detail and debt_to_assets (#18, #21)

- Scope: bugs #18 and #21, on a branch from `origin/master` `a03ca24`.
  Branch `cursor/fetch-company-500-debt-to-assets-9f95`.
  [PR #49](https://github.com/Waber/Investment-AI-Companion/pull/49).
  No global exception middleware. No Yahoo change besides the
  `debt_to_assets` mapping. `fetch-financial-metrics` stays a
  placeholder.
- Decision for #18: the 500 detail is the fixed string
  `Error fetching company data`. The handler uses `logger.exception`,
  so the traceback stays in the server log, and the log message
  includes the ticker. The ticker is read before the `try`, so the
  log can name it. 404 (empty provider payload) and 400 (`ValueError`,
  including "Company name or ticker already exists") are the same
  handlers as before.
- Decision for #21: `debt_to_assets` is `totalDebt / totalAssets` when
  both values are already on the `info` dict that `fetch_key_metrics`
  just loaded. `totalDebtPerShare` is a currency amount per share, so
  the mapping never reads it. There is no second provider call. If
  either total is missing, is not an int or float (booleans count as
  not numbers, because `bool` is a subclass of `int`), or total assets
  is zero, the ratio is `None`. With yfinance 1.7, `info` has no
  `totalAssets` for equities. QA checked AAPL and PKN.WA, so
  `debt_to_assets` will be `None` for equities. For ETFs such as SPY,
  `totalAssets` is assets under management, not a balance-sheet
  figure. A real ratio needs `balance_sheet` ('Total Debt' /
  'Total Assets'), which is planned for #24.
- Reviewer nits on the ratio: NaN and infinity are None, and so are
  negative debt and a non-positive asset total. `OverflowError` from
  a huge int is caught, so the other metrics stay. `numbers.Real`
  accepts NumPy numbers and still rejects bool. Local suite after
  that: 846 passed in 15.09s, TOTAL 92% (exact 92.75%).
- Test-first commits, then the fix. On `6a7f533`, QA's two strict
  xfails were `2 xfailed`. With `--runxfail` both failed as
  `AssertionError`: the 500 body contained `hunter2`, and
  `debt_to_assets` was `7.5`. On `a06ca28` the further tests were
  `8 failed`, `2 passed`, `2 xfailed`. The failures were assertion
  failures: the error log did not contain the ticker `FAIL`, and
  `debt_to_assets` was still `7.5` instead of `0.25`, `0.0`, or
  `None`. `test_fetch_company_404_and_400_stay_unchanged` already
  passed. The fix commit removes both xfail markers.
- `app/api/data_collection.py` and
  `app/data_collectors/yahoo_finance.py` were reformatted in their own
  commit (`4bb8f1f`) because Black, isort, and flake8 have to pass on
  every file the fix touches, and both files already failed that
  check. Unused imports were removed in that same commit. The 500
  detail and the per-share mapping were still the old code there.
- Verification, from the repository root, no `.env`, `DATABASE_URL`
  unset:
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 838 passed in 15.33s, no warnings summary, TOTAL 92% (exact
  92.70%). The 80% gate passed. `coverage report --precision=2`
  reports the same total. Black, isort, and flake8 (line length 79)
  pass on the files this change touches. CI on `526990d`:
  [run 37778103776](https://github.com/Waber/Investment-AI-Companion/actions/runs/37778103776),
  838 passed in 23.14s, TOTAL 92% (exact 92.70%).
- Work-state next action, after the security review: #11, the
  security/deps part (FastAPI and Starlette CVE upgrade, `requests`,
  `python-dotenv`, `black`, `pytest`, removing unused pins,
  `yfinance>=1.7`, and a lock file with hashes). After it come #45
  and #47 together (secure config defaults and neutral defaults, one
  pull request), then #24, #19, #25 and #26 (with #16 and #17). #46
  (pin Actions to SHAs) goes into any pull request that touches CI.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - SQLite UTC timestamps and foreign keys (D1, #23 and #20)

- Scope: demo slice D1 from `docs/product-requirements.md` section 5
  ("Other model points") and section 11 phase P1, together with bug #20.
  Rebased onto `origin/master` `f8266ea`.
  [PR #22](https://github.com/Waber/Investment-AI-Companion/pull/22)
  is merged as `778735e`.
  [PR #41](https://github.com/Waber/Investment-AI-Companion/pull/41)
  is merged as `07c30f6`.
  [PR #43](https://github.com/Waber/Investment-AI-Companion/pull/43)
  is merged as `f8266ea`. Branch
  `cursor/sqlite-utc-timestamps-foreign-keys-feb1`.
- `app/core/utc_datetime.py` adds `UTCDateTime`. On write it converts
  the value to UTC. On SQLite it then drops `tzinfo` and stores that
  UTC wall clock, because SQLite keeps the clock and throws away the
  offset. On read it attaches UTC. On PostgreSQL the bound value stays
  timezone-aware, so `timestamptz` is unchanged. `as_utc` is the shared
  helper: a naive datetime is treated as UTC, an aware one is converted
  with `astimezone` so the instant stays the same.
- Decision for naive `period_end`: treat it as UTC. The API already
  accepts offset-less strings such as
  `2024-12-31T00:00:00` (see `tests/test_metric_creation_conflicts.py`).
  Rejecting them would break that contract. The same instant sent as
  `Z` or as `+02:00` is a duplicate (400). On PostgreSQL, naive
  `period_end` input used to be interpreted in the session time zone
  and is now UTC. Responses now always use the `Z` suffix.
- The metrics repository calls `as_utc` before the uniqueness pre-check
  and before the insert or update. `FinancialMetricsUpdate` accepts an
  optional `period_end` so an update can move the period and still hit
  that check. A row is not a duplicate of itself (`exclude_id`).
  An explicit JSON null is rejected because the update field is a
  `datetime` with default `None` (HTTP 422). Omitting it leaves the
  field unset, so the column stays unchanged. OpenAPI drops that null
  default and shows `period_end` as a non-nullable date-time. On
  master, `PUT` with null `period_end` returned 200 and the value was
  ignored. At `c3c8911` null reached the database and came back as 400
  `constraint violation`. `PUT` can move `period_end`. Moving onto an
  existing company, period, and type is 400.
- `create_db_engine` in `app/core/database.py` runs
  `PRAGMA foreign_keys=ON` on each SQLite connection. The test client
  uses that function, so the pragma is not copied into `tests/conftest.py`.
  The foreign-key test builds its own engine and does not use the
  `client` fixture.
- `scripts/seed_demo.py` still requires an offset on fixture rows.
  Rows read back from the API may be naive; those are matched as UTC,
  so `python scripts/seed_demo.py --apply` (with the required
  `--base-url` and the repo on `PYTHONPATH`) can run twice against a
  fresh SQLite file. The second run creates nothing.
- Test-first commits, then the fix: the strict xfail for #20
  (`1 xfailed` on the parent of the fix), then eight failing #23/#20
  tests (`8 failed`), then this change removes the xfail marker.
  QA verified #20 on PostgreSQL 16 (session timezone Europe/Warsaw)
  at the application level: the same instant with `+02:00`, `Z`, or
  naive returns 400, and readback has no double shift. The formal
  harness is still #9. Out of scope: Alembic (#8), that harness, the
  instrument model (#26), and bugs #18, #19, and #21.
- `app/models/database_models.py`, `app/models/financial_metrics.py`,
  and `app/repositories/financial_metrics_repository.py` were
  reformatted because Black, isort, and flake8 have to pass on every
  file this change touches, and those three already failed that check.
  Untouched files with the same old debt were left alone.
- QA's carried-over nit: #43 added the README sentence "CI does not
  run these lint checks yet".
- Verification, from the repository root, no `.env`:
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 822 passed in 14.80s, no warnings summary, TOTAL 92% (exact
  92.36%) on the rebased head `c3c8911`. The 80% gate passed.
  After the null `period_end` follow-up, the same command is
  823 passed in 15.55s, no warnings summary, TOTAL 92% (exact 92.41%).
  Reviewer follow-up on this branch: 825 passed in 15.31s, no warnings
  summary, TOTAL 92% (exact 92.35%). `database.py` is fully covered,
  including the non-SQLite branch of `create_db_engine`.
- Work-state next action: bugs #18 and #21, then #24. Bug #19 can be
  slotted in.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not
  measured. Account usage was not available in this session; no
  percentage recorded.

## 2026-10-08 - Reviewer nits on the merged coverage gate

- Scope: [PR #43](https://github.com/Waber/Investment-AI-Companion/pull/43)
  on `cursor/reviewer-nits-minimal-c3a6`, rebased onto `origin/master`
  `07c30f6`. [PR #22](https://github.com/Waber/Investment-AI-Companion/pull/22)
  is merged as `778735e`. [PR #41](https://github.com/Waber/Investment-AI-Companion/pull/41)
  is merged as `07c30f6`. Master's journal and work-state sections from
  those pull requests are kept. No production `.py` edits.
- `actions/checkout` sets `persist-credentials: false`. The Tests job
  never pushes, so the checkout token is not stored in `.git/config`.
- isort `known_first_party` is `app`, `main`, and `scripts`.
- The README lint section no longer names a file that fails isort. It
  says older files still have formatting debt.
- Work-state no longer says Code Reviewer approved `63822cd` and is
  waiting on Raul. That line now says PR #22 is merged as `778735e`.
  The live next action is the product-requirements section at the top
  of `docs/work-state.md`.
- Verification: no `.env`, Python 3.12.3, pytest 7.4.3. Command:
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  Result on this head: `813 passed in 11.32s`, TOTAL exact `91.77%`.
  `--cov-fail-under=80` passed.
- Lint comparison, same interpreter, from the repository root.
  `python -m isort --check-only --diff .` still fails 12 files, and the
  diff is identical with or without `known_first_party`.
  `python -m black --check .` would reformat 15 files, and
  `python -m flake8 .` reports 388 findings. Those two counts do not
  change when the isort setting is removed. The setting matters when
  isort runs outside the repo root, for example an IDE or pre-commit
  whose settings file is not this repository. Without
  `known_first_party`, isort treats `app` as third-party and regroups
  `app/api/companies.py`, placing the `app` imports in the same group
  as FastAPI and SQLAlchemy. With the setting, those imports stay in
  the first-party group.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not measured.
  Account usage was not available in this session; no percentage recorded.

## 2026-10-08 - Product requirements and research docs

- Scope: documentation only. Add Raul's product requirements (draft v0.2,
  2026-10-08) and the two research notes from the same day. Paths match
  the Demo v1 issues (#23–#40, label `demo`):
  `docs/product-requirements.md`,
  `docs/research/market-data-sources.md`, and
  `docs/research/llm-comparison.md`. No `.py` files, workflows, or config
  files were edited.
- Decision: `docs/product-requirements.md` matches the PM's updated copy
  (2026-10-08), which fixes the research paths and makes N1 optional for
  A1. There were no `/workspace` paths.
- Work-state next action is Demo v1 issue #23 together with bug #20
  first, then bugs #18 and #21, then #24, then #25, then #26. Issues
  #8, #9, and #10 come after the demo.
- Verification: from the repository root, no `.env`,
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider`
  -> 758 passed in 6.48s, no warnings summary. This machine provides
  `python3` (3.12.3); `python` on `PATH` was that interpreter. Dependencies
  came from `requirements.txt` and were not changed.
- GitHub Actions Tests on `8ba25ee` succeeded:
  https://github.com/Waber/Investment-AI-Companion/actions/runs/37756800118
  Job `pytest (Python 3.12, SQLite)` completed with conclusion success.
  That run is from before this rebase. The final run on `973330b`
  succeeded:
  https://github.com/Waber/Investment-AI-Companion/actions/runs/37758000432
  The same job completed with conclusion success. Rebase-merge recorded
  that commit on master as `07c30f6`.
- After the rebase onto `778735e`, from the repository root, no `.env`:
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  -> 813 passed in 11.50s, no warnings summary, TOTAL 92% (exact 91.77%).
  The 80% gate passed.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not measured.
  Account usage was not available in this session; no percentage recorded.
- Rebased onto `origin/master` `778735e`. PR #13 is merged as `a10e196`.
  PR #15 is merged as `b2541d7`. PR #22 is merged as `778735e`.
  PR #41 is merged as `07c30f6`.

## 2026-10-08 - Review notes on the coverage tests

- Scope: one commit on `cursor/coverage-threshold-80-c3a6` on top of
  `63822cd`. QA's two commits are unchanged. No production `.py` edits.
  The 80% gate is unchanged. Code Reviewer approved the earlier head.
  PR #22 is merged as `778735e`.
- `test_test_config_marks_missing_settings` only blanked four settings.
  `Settings` fills any name it was not given from the process environment,
  so `NEWS_API_KEY=x` made that optional mark present and the test failed.
  The test now calls `monkeypatch.delenv` for every name the endpoint
  reports and passes each of those fields (`None` or `""`). With
  `NEWS_API_KEY=x` exported, the test passes.
- `test_financial_statements_return_all_six_frames` now checks
  `set(STATEMENT_ATTRIBUTES) <= set(statements)`. A new statement key
  does not fail it. The entry below said an added key would fail; that
  was true before this commit.
- `debt_to_assets` is still not asserted. The comment now names GitHub
  issue #21.
- Each company-shaped pin listed in the entry below has the comment
  `# company-shaped pin, see #26`. Issue #26 is the instrument model.
- `datetime` imports in `tests/test_repository_edge_paths.py` are at the
  top of the module. The stray parentheses around `200` are gone.
- README: the copied command includes `--cov-fail-under=80`, so a subset
  run with that flag fails the gate. The README shows the same command
  without the flag.
- Raul explicitly chose the 80% coverage threshold on 2026-10-08 at
  10:48 Warsaw time, overriding the earlier 70% recommendation. The
  Project Manager relayed the decision. The gate stays
  `--cov-fail-under=80`. JUnit XML and the `MIN_TESTS` gate are still
  not enabled.
- The live next action is the product-requirements entry at the top of
  this journal: Demo v1 issue #23 together with bug #20 first, then bugs
  #18 and #21, then #24, then #25, then #26. Issues #8, #9, and #10 come
  after the demo.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not measured.
  Account usage was not available in this session; no percentage recorded.

## 2026-10-08 - Coverage gate at 80%

- Scope: QA's two commits, applied with `git am` on
  `cursor/coverage-threshold-80-c3a6` from `origin/master` `b2541d7`.
  Authorship stays `QA prototype <qa@local>`. No production `.py` edits.
  No test was rewritten after review. JUnit XML and the `MIN_TESTS` gate
  stay off.
- What the new tests cover: Yahoo Finance collector (a stand-in for
  `yfinance.Ticker`, so nothing is downloaded), `init_db` and
  `seed_sample_data` on a private in-memory SQLite engine, `get_db`
  closing its session, company and metrics delete/404/500 responses,
  repository paths the HTTP API does not hit by itself, CORS origin
  parsing, `/api/v1/test-config`, and the placeholder
  `fetch-financial-metrics` route. 55 new tests. The previous suite was
  758.
- Decision, 80% gate: `.github/workflows/tests.yml` and the README test
  command add `--cov-fail-under=80`. pytest-cov fails the process when
  the TOTAL for `app`, `main`, and `scripts` is below 80. `--cov-branch`
  counts branches as well as statements. The table rounds TOTAL to a
  whole percent; the sentence under the table is the exact figure the
  gate uses.
- Decision, tests left as QA wrote them. The `get_db` tests use a small
  stand-in session so they can see that the real generator yields that
  object and calls `close()`, including when the caller raises. The
  repository tests inject `IntegrityError` because SQLite's message does
  not contain the constraint name `uq_company_name_ticker`; they assert
  the `ValueError` (or the re-raised `IntegrityError`) and that
  `rollback` ran. The 500 tests inject a repository failure and assert
  the HTTP body, including that a password in the exception text is not
  returned. Those doubles drive a real branch. They are not assertions
  that a mock was configured.
- Company-shaped pins, left in place for the later instrument model
  (GPW/US/EU stocks plus ETFs/ETCs). Each one matches today's code.
  - `test_yahoo_finance_collector.py::test_company_info_maps_provider_fields`
    pins the mapped company keys and the fixture name `Apple Inc.`.
    Needed today. Extra keys would still pass.
  - `test_company_info_falls_back_to_short_name_and_usd` pins the
    `shortName` fallback and default currency `USD`. Needed today.
  - `test_financial_statements_return_all_six_frames` pins the exact set
    of six statement keys. Needed today. A new key would fail it.
  - `test_key_metrics_map_ratios_from_provider_info` pins the ratio keys
    the collector copies. It does not assert `debt_to_assets` (open
    issue #21). Needed today for the keys it lists.
  - `test_init_db.py::test_init_db_creates_tables_on_configured_engine`
    requires tables `companies` and `financial_metrics` to exist. It is
    a subset check. Needed today.
  - `test_seed_sample_data_inserts_companies_and_apple_metrics` requires
    the exact ticker list `AAPL`, `MSFT`, `TSLA` and two annual Apple
    metrics for 2022 and 2023. Needed today; this is the seed catalog.
  - `test_seed_sample_data_runs_once` requires 3 companies and 2 metrics.
    Needed today.
  - `test_delete_and_not_found_api.py` 404 tests require the detail
    `Company not found`. Needed today.
  - `test_delete_company_keeps_other_companies` requires the remaining
    ticker list `[KEEP]`. Needed today for that one-row case.
  - `test_create_company_business_error_returns_400` requires the detail
    `Company name or ticker already exists`, which the test raises
    itself. Needed today as a pass-through. It does not cover a real
    duplicate insert (open issue #16).
  - `test_data_collection_wiring.py::test_fetch_financial_metrics_is_a_documented_placeholder`
    requires the placeholder body and ticker `AAPL`, which is the
    request it sends. Needed today.
  - `test_repository_edge_paths.py::test_company_create_maps_named_constraint_to_value_error`
    requires `uq_company_name_ticker` in the error text. Needed today.
  - `test_company_is_unique_checks_name_or_ticker` requires uniqueness on
    name or ticker. Needed today.
- PR #13 is merged as `a10e196`. PR #15 is merged as `b2541d7`.
  PR #14 is merged as `db0cc12`. PR #22 is merged as `778735e`.
- Reviewer nits from PRs #14 and #15 (`persist-credentials: false`,
  isort `known_first_party`, README lint wording) are not in this
  change. They are a separate branch off master.
- Verification, from the repository root, no `.env` file, in a network
  namespace whose connect to `1.1.1.1:443` failed. Python 3.12.3,
  pytest 7.4.3, packages from `requirements.txt`. Command:
  `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -W error::DeprecationWarning --cov=app --cov=main --cov=scripts --cov-branch --cov-report=term-missing --cov-fail-under=80`
  - This branch: `813 passed in 11.89s`, no warnings summary, TOTAL
    `92%`, exact total `91.77%`.
  - Same command on `b2541d7` (master, without these tests): `758 passed
    in 10.73s`, TOTAL `76%`, exact total `76.08%`, gate failed. That is
    the point of the threshold.
  - Random order seeds 7, 21, and 42, same flags: `813 passed` each,
    exact total `91.77%`, no warnings summary.
  - Each new test file collected and passed in its own process.
  - An open audit saw no read or write of a `.env` inside the
    repository. One existing test writes a `.env` under
    `/tmp/pytest-of-ubuntu/...` and reads that temporary file. pytest-cov
    writes a gitignored `.coverage` data file in the repo root; it was
    deleted and is not part of the commit. No `__pycache__` was written
    while `PYTHONDONTWRITEBYTECODE=1`.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not measured.
  Account usage was not available in this session; no percentage recorded.
- The next-action line that named Alembic and PostgreSQL (#8, #9, #10)
  as the next work was the order when this entry was written. The live
  next action is the product-requirements entry at the top of this
  journal.
- Published as [PR #22](https://github.com/Waber/Investment-AI-Companion/pull/22),
  merged as `778735e`.

## 2026-10-07 - Tooling configuration

- Scope: configuration and docs only. Black line length 79 with target
  Python 3.12, isort profile `black` at line length 79, flake8 max line
  length 79, and pytest `testpaths` plus a registered `integration` marker.
  No `.py` files edited. No new tools, dependency changes, or CI.
  Rebased onto `origin/master` `db0cc12` after PR #14 (minimal CI) was
  rebase-merged. The CI entry is next, then the deprecation entries.
  Both are kept. CI's `-W error::DeprecationWarning` and
  `-p no:cacheprovider` still apply: this config sets neither
  `filterwarnings` nor a cache plugin. With those flags and the coverage
  report, local `pytest -q` is 758 passed, no warnings summary, coverage
  total 76%. `addopts` `-m "not integration"` does not drop any current test.
- Why a separate `.flake8`: Black, isort, and pytest read `pyproject.toml`.
  flake8 does not. It only looks at `setup.cfg`, `tox.ini`, and `.flake8`.
  flake8 6 already defaults to 79 columns, so a no-flag `flake8` run is 79
  even without this file. `.flake8` records that 79 in a file flake8 reads.
  Black is the tool whose default (88) changes results unless
  `line-length = 79` is set.
- Decision, `--strict-markers`: adopted, in pytest `addopts`. An unregistered
  marker is a collection error instead of a warning the run can still pass.
  Checked with a throwaway test using `not_a_registered_marker`: collection
  stopped with that name not found in `markers`. The suite uses
  pytest-asyncio's registered `asyncio` marker and built-in `parametrize`
  only, including `tests/test_model_config_compatibility.py`. A misspelled
  `integration` marker cannot silently join the SQLite suite.
- Decision, default selection: `addopts` also passes `-m "not integration"`.
  A test marked `integration` is deselected unless the command line passes
  `-m integration` (that later `-m` replaces the addopts expression). A
  throwaway marked test was deselected by `pytest -q` and ran only with
  `-m integration`. There are no integration tests in the tree yet.
- Decision, flake8 `extend-ignore`: not set. flake8 6 already ignores W503
  and W504. E203 does not occur on the files that pass Black at 79 columns.
  No per-file ignores.
- Decision, pytest config boundary: `pyproject.toml` does not declare a
  pytest version, dependencies, or `filterwarnings`. pytest-asyncio 0.21.1
  breaks on pytest 8 or later, so versions stay in `requirements.txt`.
  `filterwarnings = error` is a pending decision and is not set here.
- Files checked with `black --check`, `isort --check-only`, and `flake8`
  and no extra flags. Results match `black --check --line-length 79`,
  default isort, and default flake8 on the same files, including isort
  `--profile black --line-length 79`. Pass means exit 0. Not reformatted.
  - Pass all three: `main.py`, `app/core/validation.py`,
    `tests/test_lifespan_cors.py`, `tests/test_validation_errors.py`,
    `tests/test_collection_updates.py`,
    `tests/test_metric_creation_conflicts.py`,
    `tests/test_financial_metric_updates.py`,
    `tests/test_model_config_compatibility.py`.
  - `tests/test_company_update_conflicts.py`: Black and flake8 pass. isort
    fails because `sqlalchemy.exc` is imported after the application
    imports. The black profile asks for the same move as default isort.
  - Production files from the deprecation cleanup, same before and after
    this config: isort passes `app/core/database.py`, `app/models/company.py`,
    `app/models/financial_metrics.py`, and `app/models/historical_data.py`.
    isort fails `app/api/data_collection.py`. Black 79 and flake8 still fail
    all five for pre-existing debt.
- `python3 -m isort --check-only .` with this profile fails 12 files, not
  only the cleanup files. None were reformatted. The list is
  `alembic/env.py`, `setup_database.py`, `app/api/companies.py`,
  `app/api/data_collection.py`, `app/api/financial_metrics.py`,
  `app/core/config.py`, `app/core/init_db.py`,
  `app/data_collectors/yahoo_finance.py`, `app/models/database_models.py`,
  `app/repositories/company_repository.py`,
  `app/repositories/financial_metrics_repository.py`, and
  `tests/test_company_update_conflicts.py`.
  `black --check tests` leaves 19 files unchanged and `flake8 tests`
  passes. `isort --check-only tests` fails only
  `tests/test_company_update_conflicts.py`. README lint commands now
  include `tests`.
- Default Black (88 columns) would reformat `main.py` and
  `tests/test_lifespan_cors.py`. Configured 79 leaves both unchanged.
- Verification, from the repository root, no `.env` (only `.env.example`):
  - Before this config, on `origin/master` `a10e196`:
    `PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q` -> 758 passed, no
    warnings summary. `python3 -m pytest --collect-only -q` -> 758 collected.
  - After this config: the same command -> 758 passed in 9.34s, no warnings
    summary. `python3 -m pytest --collect-only -q` -> 758 collected.
    `python3 -m pytest --markers` lists `integration`.
  - This environment has no project `.venv`. The interpreter was Python 3.12
    with the pinned Black 23.11.0, isort 5.12.0, flake8 6.1.0, and
    pytest 7.4.3 from `requirements.txt`. README lint commands were run the
    same way via `python3 -m` and read the new config. `app/` and
    `setup_database.py` still fail those checks because of older debt.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not measured.
  Account usage was not available in this session; no percentage recorded.
- Published as [PR #15](https://github.com/Waber/Investment-AI-Companion/pull/15),
  merged as `b2541d7`.

## 2026-10-07 - Minimal pytest CI

- Scope: one GitHub Actions workflow for the existing SQLite pytest suite
  (issue #5). No lint gate, Postgres, Docker, dependency changes,
  or `pyproject.toml`. Coverage is reported and does not fail the job.
- Decision: `.github/workflows/tests.yml` on `pull_request` and `push` to
  `master`. Python 3.12, `python -m pip install -r requirements.txt` with
  the setup-python pip cache, `PYTHONDONTWRITEBYTECODE=1`, the job fails if
  `.env` exists, and the workflow does not read GitHub Actions secrets.
  Command adds a coverage report and does not write JUnit XML.
  PR #13 is rebase-merged, so the command now includes
  `-W error::DeprecationWarning`.
- The draft QA spec is applied. Pending Raul: the coverage threshold
  (`--cov-fail-under=70`), JUnit XML, and the `MIN_TESTS` gate.
- PR #14 is merged into master as `db0cc12`. Local Python 3.12.3 with
  no `.env`: `758 passed in 13.56s`, no warnings summary, coverage total
  `76%`.
  Negative check: commit `806faef` failed on purpose
  (https://github.com/Waber/Investment-AI-Companion/actions/runs/37681557386,
  `1 failed, 742 passed, 4 warnings`) and was dropped before merge.
- Verification: with `-W error::DeprecationWarning` and the coverage report,
  the suite is `758 passed`, 0 warnings, and `76%` coverage. GitHub Actions
  run 37682560920 is green:
  https://github.com/Waber/Investment-AI-Companion/actions/runs/37682560920
  Job log: `758 passed in 13.67s` and `TOTAL ... 76%`.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not measured.
- Delivery: [PR #14](https://github.com/Waber/Investment-AI-Companion/pull/14)
  on `cursor/minimal-pytest-ci-ed2f`. PR #14 is merged into master as
  `db0cc12`.

## 2026-10-07 - QA nits on the deprecation cleanup

- QA approved [PR #13](https://github.com/Waber/Investment-AI-Companion/pull/13)
  at `b05c79a` with three non-blocking notes. Fixed on
  `cursor/deprecation-cleanup-7154`. PR #13 is merged as `a10e196`.
- `docs/work-state.md` now says issue #5 and issue #6. Those numbers are
  GitHub issues, not pull requests. The pull request body matches.
- The suite command in the cleanup entry below is the portable form, run
  from the repository root: `.venv/bin/python -m pytest -q -p no:cacheprovider`.
- Code review of `330c1bd` asked to stop writing `.env` into the repo.
  The warning check still starts in a temporary directory with a minimal
  environment. The child asserts that its working directory is not the
  project root. `Settings` reads `.env` from that directory, so a repo-root
  `.env` is not loaded. The test does not write any file into the repo.
  `PYTHONPATH` still points at the repo.
- RED, with the pre-cleanup sources restored and this test kept: the check
  failed. The child raised `MovedIn20Warning` from `declarative_base()` in
  `app/core/database.py`.
- Full suite on the current sources: `758 passed in 6.39s`, no warnings
  summary. The targeted warning check is included.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not measured.
- PR #13 is merged as `a10e196`.

## 2026-10-07 - Pydantic and SQLAlchemy deprecation cleanup

- Scope: remove project-owned deprecated configuration without changing
  validation, ORM conversion, response fields, or OpenAPI examples.
  Tracked as GitHub issue #4. Branch `cursor/deprecation-cleanup-7154`,
  based on `origin/master` `a58dc8a`. No dependency upgrade, migration,
  schema redesign, live provider call, or private `.env`.
- Why this shape, for learning: Pydantic v1 stored model options in a nested
  `class Config`. Pydantic 2.6 still accepts that nested class, but warns and
  will remove it in v3. `model_config = ConfigDict(...)` is the same map of
  options, declared directly on the class. `from_attributes=True` is what
  lets `model_validate` read a SQLAlchemy row (or any object with attributes)
  instead of only a dict. Financial metrics already set
  `allow_inf_nan=False` on the shared base model. The response model sets
  that flag again next to `from_attributes=True`, so replacing the nested
  `Config` class cannot drop the Infinity/NaN ban. Pydantic 2.6 merges a
  subclass `model_config` with its parent; setting the flag explicitly does
  not rely on that merge. `FetchCompanyRequest` keeps
  `json_schema_extra={"example": {"ticker": "AAPL"}}`, which is the example
  FastAPI copies into the OpenAPI component. SQLAlchemy 2 moved
  `declarative_base` to `sqlalchemy.orm`. The function still builds one
  shared `Base`; only the import path changed. `CompanyDB` and
  `FinancialMetricsDB` still use that same `Base.metadata`.
- Decisions: do not reformat untouched legacy lines. `class Config` remains
  only where it existed. Create and update metric models stay without
  `from_attributes`. Historical prices still have no SQLAlchemy model; the
  new test uses a plain attribute object for that schema. The warning check
  runs in a fresh interpreter and turns the two targeted messages into
  errors. It does not ignore warnings.
- RED, before any production edit: `tests/test_model_config_compatibility.py::test_project_imports_do_not_emit_targeted_deprecations`
  failed. The child process raised `sqlalchemy.exc.MovedIn20Warning` at
  `app/core/database.py` while importing `declarative_base` from
  `sqlalchemy.ext.declarative`. A separate import of the five modules, with
  warnings recorded, showed five warnings: that SQLAlchemy warning plus four
  `PydanticDeprecatedSince20` warnings (`company`, `financial_metrics`,
  `historical_data`, `data_collection`). The normal suite showed four because
  it did not import `historical_data`. The other new behavior tests passed
  against the old code.
- GREEN: the warning check passes, and importing those five modules records
  zero warnings. Focused file plus JSON-overflow, lifespan/CORS, financial
  metric validation, and data-collection tests: 580 passed before the final
  unused-import cleanup. Final full suite is below.
- Baseline, clean environment, no `.env`, pinned requirements
  (`pydantic==2.6.1`, `sqlalchemy==2.0.23`), Python 3.12.3:
  `742 passed, 4 warnings in 5.67s`.
- Final full suite: `758 passed in 6.50s` before the pre-PR rebase, and
  `758 passed in 6.74s` after `git fetch` and `git rebase origin/master`.
  The branch was already on `a58dc8a`, so the rebase did not change files.
  Pytest printed no warnings summary either time. Sixteen new tests.
- Command, from the repository root:
  `.venv/bin/python -m pytest -q -p no:cacheprovider`
- Style: `black --check --line-length 79`, `isort --check-only`, and
  `flake8` pass for `tests/test_model_config_compatibility.py`. `isort`
  passes for `app/core/database.py`, `app/models/company.py`,
  `app/models/financial_metrics.py`, and `app/models/historical_data.py`.
  `isort` still fails `app/api/data_collection.py` for pre-existing import
  order. `black --line-length 79` still wants to reformat the five production
  files, and `flake8` still reports pre-existing long lines, whitespace, and
  unused imports on those files. None of the new lines are in that flake8
  list. `git diff --check` is clean. Repo-wide lint was not run. Full-file
  reformatting was skipped because it would rewrite untouched lines.
- Status corrections kept alongside the older entries below: PR #2
  (`fix/startup-lifespan-cors`) is merged as `b10d06e`. PR #3 (rebase
  workflow) is rebase-merged as `a58dc8a`. Sentences below that still say
  those pull requests were open are the record of that moment, not the
  current state.
- AI model: Grok 4.7 (Cursor cloud agent). Wall clock started about
  19:49 UTC; elapsed time was not stopwatch-measured. Account usage was not
  available in this Cursor session; no percentage was recorded and no reset
  was redeemed.
- Published as [PR #13](https://github.com/Waber/Investment-AI-Companion/pull/13),
  merged as `a10e196`.
- After that delivery: guarded Alembic baseline and isolated PostgreSQL
  tests. Issues #5 (minimal CI) and #6 (tooling config) are separate and
  do not own this journal or `docs/work-state.md`. PR #15 is merged as
  `b2541d7`. PR #22 is merged as `778735e`.

## 2026-10-07 - Rebase workflow rule

- Scope: documentation only. Record that this project keeps a linear history
  with rebase. No production code, tests, or GitHub repository settings.
- Decision: add a dedicated `## Git Workflow` section to AGENTS.md, after
  Working Agreements. Feature branches rebase onto `origin/master`
  (`git fetch`, then `git rebase origin/master`). Pulls use `git pull --rebase`.
  Own unpublished or feature-branch commits may be tidied with interactive
  rebase before a pull request. After rebasing an already-pushed feature
  branch, push only with `--force-with-lease`, and only on that author's own
  feature branch. Never rewrite `master` or shared branches. Pull requests
  are integrated with GitHub "Rebase and merge". That option is enforceable
  only when the repository has "Allow rebase merging" enabled; changing
  repository settings is the user's decision, not an agent's. Agents still
  must not merge a pull request unless the user explicitly authorizes it.
  `git config pull.rebase true` in this repository makes later pulls rebase.
  On a branch someone else also pushes to, coordinate before rebasing, or
  rebase only right before merge. Rebase conflicts are resolved by preserving
  both sides' intent, then the relevant tests are rerun; if unsure, stop and
  report.
- Why, for learning: a straight line of commits is easier to read, bisect,
  and review than merge-commit knots.
- Verification: reviewed the documentation diff. Pytest was not run because
  no code behavior changed. Account usage from the previous ChatGPT tooling
  was not available in this Cursor session; no usage percentage was recorded.
- AI model: Grok 4.7 (Cursor cloud agent). Elapsed time was not measured.
- Delivery: one commit on `cursor/rebase-workflow-rule-0803`, based on
  `origin/master` (`b10d06e`, merge of pull request #2). Pull request opened
  against `master` and left unmerged. Deprecation cleanup is in progress on
  a separate Developer branch. This pull request and that one both edit the
  top of the journal and work-state; whichever merges second rebases and
  resolves those conflicts carefully.
- Update: PR #3 was rebase-merged as `a58dc8a` on 2026-10-07. The deprecation
  cleanup entry above is the later edit to these docs.

## Next Iteration Handoff - 2026-10-07

Status update: PR #2 is merged as `b10d06e`. PR #3 is rebase-merged as
`a58dc8a`. The deprecation cleanup this handoff describes is implemented on
`cursor/deprecation-cleanup-7154`
([PR #13](https://github.com/Waber/Investment-AI-Companion/pull/13));
see the 2026-10-07 cleanup entry above.
The bullets below stay as the original handoff.

### Resume Here

- User requested documentation only for this handoff. Do not treat it as an
  instruction to start implementation now. PR #2 is open against master:
  https://github.com/Waber/Investment-AI-Companion/pull/2
- Delivered branch: `fix/startup-lifespan-cors`, last implementation `5bd286c`,
  publication checkpoint `4fa939d`. This documentation commit follows both.
- Primary repository: `~/projects/Investment-AI-Companion`.
  Current worktree: `$TMPDIR/investment-metric-updates`. The configured
  PycharmProjects directory is not the authoritative repository. Temporary
  worktrees may disappear; recover committed work from Git, not stale paths.
- Read AGENTS.md and docs/work-state.md, inspect status/worktrees, fetch origin
  and check PR #2 before editing. If merged, branch from updated origin/master.
  If still open, use an explicit dependent branch from its current head and
  document the dependency; do not assume master contains these changes.
- Preserve user changes and the primary checkout's untracked `.python-version`.
  Do not assume any historical demo server/database remains available.
- No agents or implementation tasks remain active. Stop reason: user chose to
  defer further implementation and requested a reusable handoff, not exhaustion.
  Last checked usage before handoff: 42% five-hour / 7% weekly. Recheck live usage
  on resume; default checkpoint threshold is 80% unless explicitly overridden.

### Next Bounded Task: Deprecation Cleanup

Goal: remove project-owned Pydantic/SQLAlchemy deprecated configuration/imports
without changing validation, ORM conversion, response fields or OpenAPI examples.
Use a dedicated branch, a developer agent and an independent reviewer.

Files to inspect (do not mechanically replace configuration without tests):
- `app/core/database.py`: import declarative_base from sqlalchemy.orm; preserve
  the shared Base, engine and session behavior.
- `app/models/company.py`, `app/models/financial_metrics.py`,
  `app/models/historical_data.py`: migrate class Config to ConfigDict while
  retaining from_attributes. Financial metrics already inherits
  ConfigDict(allow_inf_nan=False); preserve that restriction when adding config.
- `app/api/data_collection.py`: migrate FetchCompanyRequest's json_schema_extra
  and retain its ticker example in generated schema.

Execution and acceptance:
1. Establish the full-suite baseline: last verified 742 passed, four warnings.
   Explicitly import historical_data in focused tests; it may not be loaded by
   the normal app suite, so four warnings are not an exhaustive file count.
2. Add regression coverage for model_validate on attribute/ORM objects, response
   serialization, rejection of nonfinite metrics and schema example preservation.
   Add a warning-as-error check for the targeted deprecations and demonstrate
   failure before migration. Do not suppress warnings to make tests pass.
3. Apply only minimal configuration/import changes; no dependency upgrades,
   migrations, schema redesign, provider calls or unrelated formatting.
4. Run focused tests, full suite, targeted warning checks and scoped style checks.
   Existing JSON-overflow, lifespan and CORS regressions must remain green.
5. Independent review, fix findings, then commit and update this journal and
   work-state with actual results, remaining warnings, branch and next action.
   Confirm publication scope with the next user instruction; this handoff only
   authorizes adding documentation to the existing PR.

Known test command (run from `$TMPDIR`, replace worktree path if changed):
```bash
/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 \
  PYTHONPATH=$TMPDIR/investment-metric-updates \
  ~/projects/Investment-AI-Companion/.venv/bin/python \
  -m pytest -q -p no:cacheprovider $TMPDIR/investment-metric-updates/tests
```
This avoids loading private .env configuration. Verify the interpreter still
exists. Run style checks from the worktree, not /tmp; the previous scoped checks
used Black with explicit --line-length 79, isort and flake8. Do not claim default
Black or repository-wide lint passed unless actually verified.

### Subsequent Backlog

After the small cleanup: guarded Alembic baseline/adoption and automated isolated
PostgreSQL tests, then editable investor profiles, then source-aware AI analysis.
Use the September research-workflow plan/spec for requirements, but reconcile its
old checkboxes with current code and this journal. CRUD/collector regressions,
JSON-safe overflow errors and lifespan/CORS are already delivered in PR #2.
Never merge the historical dependency WIP blindly: its OpenAI pin conflicted
with the FastAPI dependency set. Financial-metrics ingestion remains a placeholder.

## 2026-10-07 - Lifespan, CORS And Publication

- Dedicated branch `fix/startup-lifespan-cors` in the existing isolated worktree.
  User requested completion, push and PR; no merge. Includes five unpublished
  ancestor commits from the October 4 regression/validation work.
- Kierkegaard implemented lifespan using existing `init_db()`, propagation of
  initialization failures, disabled initialization mode and exact CORS matching
  without the URL-added root slash. No new database creation path or migrations.
- RED: 7 failed / 18 passed before implementation. GREEN: 25 focused cases;
  coordinator full isolated suite 742 passed with four preexisting warnings
  (SQLAlchemy and Pydantic). Deprecated FastAPI startup warnings are gone.
- Full command from `$TMPDIR`: `/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$TMPDIR/investment-metric-updates ~/projects/Investment-AI-Companion/.venv/bin/python -m pytest -q -p no:cacheprovider $TMPDIR/investment-metric-updates/tests`.
- Scoped checks: `black --check --line-length 79 main.py tests/test_lifespan_cors.py`,
  `isort --check-only` and `flake8` on the same files, plus `git diff --check`.
  Black's default 88-column check differs; explicit 79 matches default flake8.
- Updated IDE startup guide and stale remaining-work items. No user database,
  live provider, dependency upgrade or service restart. Migration/PG integration,
  profiles, AI and remaining deprecations deferred.
- Carver independently approved code/tests and the ancestor integration scan;
  reviewer reran 25 focused cases. Stop at completed scope, not quota. Commit,
  push and PR follow verification; no merge. Usage 6% at start, 29% after implementation.
  Agent model inherited; precise model identifier and elapsed time not measured.
- Published implementation `5bd286c` and prior slices in
  [PR #2](https://github.com/Waber/Investment-AI-Companion/pull/2) targeting master.
  No merge; agents closed. Final account usage 40% five-hour / 6% weekly.

## 2026-10-04 - JSON overflow validation fix

- Started from `2374acf` at50% five-hour/8% weekly usage. Dedicated branch
  `fix/json-overflow-validation`; bounded part of approved Task1, not full hardening.
- Plan: failing raw-overflow POST/PUT tests, minimal JSON-safe422 handler preserving
  ordinary error structure, persistence checks, full tests and independent review.
- Developer owns new validation module/tests and minimal main registration;
  coordinator owns documentation. No live calls, migrations or dependency changes.
- Faraday RED evidence:5 failed/4 passed, including four raw overflow500 responses
  and a nested nonfinite serialization failure. GREEN9 focused passed; coordinator
  independently ran full717 passed with six existing warnings using the clean-env
  command from prior entries. New-file Black/isort/flake8 checks passed.
- Nash approved independent spec/quality review and ran9 focused tests. Ordinary
  error detail structure remains unchanged; nonfinite float values become strings
  after jsonable encoding. No request body added to error responses. Main changes
  limited to registering the handler; no broad legacy formatting.
- Both agents closed at commit. Final review usage77% (below session90% ceiling).
  Stop at three completed slices with checkpoint buffer; do not start lifecycle
  work now. No push/merge or reset redemption. Inherited model, effort not timed.

## 2026-10-04 - Fake collector refresh regressions

- Separate branch `test/collector-refresh-regressions` based on reviewed `d9e56ce`.
  Developer owns only `tests/test_collection_updates.py`; no live provider calls.
- Scope: existing-company refresh, identity preservation, repeat without duplicates,
  missing provider result404 without writes, unrelated company/metrics preservation.
  Coordinator handles full tests/docs, followed by independent spec/quality review.
- Cicero delivered6 cases; coordinator full708 passed/six legacy warnings and
  scoped Black/isort/flake8 passed. Epicurus approved spec/quality without findings.
  No production changes or live provider calls. Both agents closed at commit.
  Characterization completes the planned collector refresh/not-found coverage.

## 2026-10-04 - Resume after user reset: metric creation conflicts

- User performed reset (coordinator did not redeem credit), usage0% both windows.
  Session-specific limit90%; AGENTS now permits an explicit session override.
- Branch `test/metric-creation-conflicts`, base `0008b0c`. Helmholtz owns a bounded
  test file: duplicate tuple rejection, each key component distinguishing records,
  real FK/unique constraint rollback with same-session reuse and persisted state.
- No production edits planned; characterize correct behavior. Coordinator owns
  continuity/full verification; independent review before commit. Collector follows
  as a separately committed slice if usage permits. Inherited model, time not timed.
- Results:6 new cases passed against unchanged production code. Full702 passed,
  six existing warnings, using prior clean-env pytest command. Poincare approved
  spec/quality with no findings. Black/flake8 passed; coordinator worktree-local
  isort found grouping drift from developer's temporary CWD check and corrected it.
  Usage20% five-hour/3% weekly; commit before starting collector work.

## 2026-10-04 - Company update conflicts and rollback

- Continued at60% five-hour usage with a small characterization slice on
  `test/company-update-conflicts`, based on `569a89e`. Same isolated worktree.
- Kant owns only the new conflict tests. Scope: duplicate name/ticker API
  rejection without mutation, then successful update; real constraint failure
  and recovery using the SAME repository session. No collector/metrics expansion.
- Coordinator will run full tests and independent review before local commit.
  At80% stop and notify user; no automatic reset. Inherited model, effort not timed.
- Completed3 characterization cases without production changes; coordinator full
  isolated pytest run696 passed, six existing warnings. Same env-i command as
  metric slice. Kant reports scoped Black/isort/flake8 passed; Raman static review
  approved specification/quality with no findings. No live database/provider calls.
- Usage rose60% ->75% ->82% between checks. Stop reason: user80% threshold reached;
  save local checkpoint and wait for explicit continuation, no reset redeemed.
  Agents closed. Next scope: metrics creation conflicts/rollback, then collector.

## 2026-10-04 - Financial metric update characterization

- User confirmed PR1 merged and authorized continuation with an80% account-usage
  stop threshold. Recorded this policy in AGENTS; no reset may be redeemed without
  authorization. Start usage29% five-hour/4% weekly consumed.
- New branch `test/financial-metric-updates`, base `1e05ab1`, worktree
  `$TMPDIR/investment-metric-updates`. Primary checkout/user files untouched.
- Hubble owns only new update tests; coordinator handles docs and full verification;
  independent reviewer follows. Scope: partial updates/null/zero/omission and invalid
  updates, not all remaining Task2 work. Existing correct code need not change.
- Inherited agent model; exact model identity and elapsed effort not measured.
- Results:82 new API characterization cases across all20 numeric fields. All pass
  against existing production code; no newly reproduced/fixed defect is claimed.
  Tests compare PUT/GET, fresh persisted snapshots, identity and unrelated rows;
  rejected422 payloads preserve timestamps as well as values.
- Coordinator full suite:693 passed, six existing warnings. Command from
  `$TMPDIR`: `/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$TMPDIR/investment-metric-updates ~/projects/Investment-AI-Companion/.venv/bin/python -m pytest -q -p no:cacheprovider $TMPDIR/investment-metric-updates/tests`.
- Black/isort/flake8 checks passed for the new test file. Independent Aristotle
  review approved spec compliance and quality without actionable findings.
- Hubble and Aristotle closed at delivery. Verification usage50% five-hour/8%
  weekly consumed; no reset. Stop at completed bounded scope, not exhaustion.
  Local commit only; remaining Task2 uniqueness/rollback/collector work not complete.

## 2026-10-04 - Recover and publish recent work

- User requested commit, push and PR. Recovered committed fixture/API/test work
  from `69258b9` onto `docs/demo-and-ide-delivery` in a new temporary worktree.
- Previous IDE documentation agents hit the usage limit before commit/review.
  The old temporary worktree now contains no files. Reconstructed the guide;
  do not describe it as an exact recovery of the uncommitted file.
- README links the guide. Current-state notes distinguish historical runtime
  observations from the present, unverified service state.
- No production behavior, dependency, database or primary-checkout changes.
  GUI startup and fresh installation remain untested. Verification and review
  results will be recorded before publication. No merge requested.
- Model inherited from session; exact identity and elapsed effort not measured.
- Verification: full isolated pytest suite passed611 cases with six existing
  warnings; `git diff --check` passed. Independent reviewer Ptolemy approved
  reconstructed documentation without actionable findings. Review was read-only;
  no GUI/provisioning/live provider validation is claimed.
- Publication includes the prior unpublished ancestor commits (404 behavior,
  website-update tests, API demo, fixtures and planning docs), but excludes the
  separate dependency-conflict WIP branch. Latest usage12% five-hour/2% weekly
  consumed; no reset redeemed. Scope ends with push and PR, not merge.

`CONVERSATION.md` contains legacy project history. This journal is the forward-looking delivery log for new agentic development.

## 2026-07-04 - Iteration 1 (project guidance and baseline tests)

### Scope
- Add repository-level agent/developer guidance.
- Add baseline automated tests.
- Fix financial metrics schema alignment.
- Add test seams for local API work without live providers.

### Status
- Delivered.

### Verification
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider` -> passed, 4 tests, 6 legacy warnings.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m black --check tests` -> passed, 5 test files unchanged.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m isort --check-only tests` -> passed.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m flake8 tests` -> passed.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m black --check app main.py setup_database.py tests` -> failed on legacy formatting debt in application files; this was already present in the pre-edit baseline. New tests were formatted separately and pass `black --check tests`.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m isort --check-only app main.py setup_database.py tests` -> failed on legacy import-order debt in application files; this was already present in the pre-edit baseline.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m flake8 app main.py setup_database.py tests` -> failed on legacy style/import issues in application files; `tests/` passes separately.

### AI model
- ChatGPT Codex (GPT-5).
- Subagents used: spec reviewer, plan reviewers, and a documentation implementation worker.

### Time tracking
- Task window: 2026-07-04 17:46-18:05 CEST, about 19 minutes for implementation and verification after plan approval.
- Team/subagents used: yes.
- Coordinator effort: about 19 minutes wall-clock in this implementation window, plus earlier spec/plan orchestration on this branch.
- Developer effort: documentation worker completed Task 1; remaining implementation was coordinated in-session with TDD checkpoints.
- Reviewer effort: one spec review and three plan review passes before implementation; final code review was pending at delivery and was completed on 2026-09-08 (see follow-up below).

### Notes
- `.python-version` existed before this iteration as an untracked local file and was left unmodified/uncommitted.
- Local `.venv` has `httpx 0.28.1` while `requirements.txt` pins `httpx==0.25.2`; tests use `httpx.ASGITransport` to avoid the incompatible legacy `TestClient` path in this environment.
- Full application lint/format cleanup should be handled as a separate technical-debt iteration to avoid mixing broad style churn with this baseline test/refactor slice.

## 2026-09-08 - Baseline review and corrective changes

### Scope and status
- Completed the independent senior engineer/architect review of the full baseline iteration, not only the latest documentation commit.
- Fixed all three actionable findings on dedicated branches and integrated the approved commits into `feature/project-guidance-and-baseline-tests`.
- Independent reviewer Noether accepted each fix. No reported blockers remain for this iteration.
- Full findings, evidence, and remaining limitations: [baseline review](reviews/2026-09-08-baseline-review.md).

### Changes
- Configuration: represent CORS origins as a JSON array in `.env.example`; add a smoke test that loads the actual template in an isolated environment.
- Financial metrics: reject non-finite values before persistence across all 20 numeric fields, preserving finite numbers, nulls, and omitted update fields.
- Test database: enable SQLite foreign keys on every physical connection before schema creation; test missing-company rejection, valid persistence, and replacement connections.

### Team and branches
- Coordinator: Codex (GPT-6), integration, independent verification, and documentation.
- Noether: senior engineer/architect, baseline review and independent review of each corrective change.
- Descartes: configuration fix on `fix/config-template-startup` (source commit `2c7fae8`).
- Linnaeus: database/QA fix on `fix/test-database-integrity` (source commit `00d346b`).
- Ohm: financial validation fix on `fix/finite-financial-metrics` (source commit `bc7c724`).
- Developers worked in separate worktrees; the database and validation fixes ran in parallel. Agents inherited the coordinator model.
- Integrated application commits: `5597a00`, `5f1b2fb`, and `719f691`. At review delivery these were on the development branch; subsequent publication is recorded below.

### Verification
- Combined suite at `719f691`: **537 passed, 6 existing deprecation warnings**. This includes parameterized unit cases and API regression tests, not 537 distinct workflows.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m black --check tests`: passed, 8 files unchanged.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m isort --check-only tests`: passed with default settings.
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m flake8 tests`: passed with default settings.
- Each corrective code commit passed `git diff --cached --check` before commit.
- The combined suite ran from `$TMPDIR` with a clean environment and the repository on `PYTHONPATH`, without reading the developer's `.env`. Exact command:

```bash
/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=~/projects/Investment-AI-Companion ~/projects/Investment-AI-Companion/.venv/bin/python -m pytest -q -p no:cacheprovider ~/projects/Investment-AI-Companion/tests
```

- An earlier coordinator test launcher disabled dotenv loading globally and caused the template smoke test to fail. Removing that launcher override, without changing application code, produced the final result above.
- No live PostgreSQL instance or market-data providers were used. Full legacy application lint cleanup and dependency upgrades were not part of this follow-up.

### Time tracking and continuity
- Recorded local commit checkpoints (CEST): configuration at 20:16, database at 20:21, validation at 20:24 on 2026-09-08.
- Exact per-agent durations were not measured; no synthetic effort totals are reported.
- A usage-limit interruption stopped Ohm before final verification; work resumed from the existing files after the user reset the limit.
- The existing untracked `.python-version` was preserved.

### Publication after user approval
- On 2026-09-08 the user authorized committing, pushing, and merging the reviewed iteration into the default branch.
- Confirmed GitHub's default branch is `master`; fetching showed no divergent remote commits.
- Pushed `feature/project-guidance-and-baseline-tests`, then fast-forwarded local `master` through all 14 iteration commits to `08fc2fe` without conflicts.
- Re-ran the full isolated suite on `master`: **537 passed, 6 existing warnings**.
- Pushed `master` and independently confirmed the remote ref at `08fc2fe72fa6dce61b5856d36a120c6d99b52bc5`.
- This documentation-only follow-up records that completed publication; it does not change the tested application or test files.

## 2026-09-08 - Remaining-work iteration (in progress)

- User authorized continuing the remaining work listed in the baseline review.
- Created `feature/research-workflow-and-hardening` from published `master` at `6e1f2fc` in an isolated worktree.
- Added explicit session checkpoint rules and `docs/work-state.md` at the user's request, so later sessions can identify what is done, what is unfinished, and why work stopped.
- This is a documentation checkpoint while work continues, not a usage-limit stop. The current usage check did not indicate a reached limit.
- Product clarification received: horizon over ten years, broad markets including Poland/US/Europe/Asia, moderate-to-high risk, stocks/bonds/ETFs/ETCs, excluding direct derivatives such as futures/CFDs. The user requires an editable demo profile and support for different preferences, not hardcoded personal assumptions.
- Coordinator: Codex (GPT-6). No implementation agents dispatched for this new iteration yet. Precise elapsed time is not being measured; implementation and verification will be logged at delivery.
- No application or test files changed in this checkpoint. The previously published baseline passed 537 test cases; tests are not being represented as a new run for documentation-only changes.

## 2026-09-08 - WIP partial checkpoint: Task 2 CRUD regressions (paused)

### State and stop reason
- Worktree: `$TMPDIR/investment-crud-regressions`.
- Branch: `fix/crud-update-regressions`; pre-checkpoint HEAD: `10ab10d6bf1ba15e9105dc85d86b32c1816a5835`.
- User-requested pause to preserve state before the next iteration after context/usage pressure. The user reports that the previous run encountered a usage-limit error and that credits have now been reset. No credit balance or reset result was independently checked in this task.
- Task 2 remains incomplete and paused. The checkpoint is not approval to resume implementation or integrate changes.

### Actual work and decisions
- Confirmed the requested worktree, branch, and base commit; located AGENTS, the approved plan/design, and relevant source/test paths.
- Read the workflow skills for TDD, systematic debugging, plan execution, and verification; read AGENTS and the existing journal for this checkpoint.
- No application or test edits were made. Neither `tests/test_updates_api.py` nor `tests/test_collection_updates.py` was created. The only checkpoint edit is this journal entry.
- No implementation/design decisions or behavior corrections have been established. No delegation, integration, push, or worktree deletion was performed.
- All commands launched by this task had exited; no owned implementation or testing process remained running.

### Verification actually performed
- `pwd`: confirmed `$TMPDIR/investment-crud-regressions`.
- `git status --short --branch`: clean worktree on `fix/crud-update-regressions` before the journal edit.
- `git log -1 --format='%H %s'`: confirmed the pre-checkpoint HEAD above (`docs: clarify migration and analysis contracts`).
- `git diff --stat`, `git diff`, and `git diff --cached`: all empty before the journal edit.
- `git diff --check`: passed after adding this checkpoint entry.
- No pytest, red/green cycle, full suite, formatter, or linter was run. Earlier journal test results are historical, not verification of Task 2.

### Pending work, blockers, and exact next action
- The intentional user pause is the current stop condition; implementation blockers have not yet been investigated. Parent and Russell reviews remain pending before any final implementation commit or integration; the user separately authorized this WIP checkpoint commit.
- On explicit resumption, first inspect git status, read `docs/work-state.md`, the latest journal entry, `docs/superpowers/plans/2026-09-08-research-workflow-and-hardening.md` (Task 2), and `docs/superpowers/specs/2026-09-08-research-workflow-and-hardening-design.md`. Then inspect the assigned APIs/repositories, existing tests/conftest, and configuration without reading `.env` or a private database.
- Write the first failing regression test before production edits. Cover missing-update 404, company URL omitted/changed/null, metrics partial updates/null, conflicts, rollback/recovery, relevant cascade behavior, and fake-collector existing-company/404 paths. Investigate deterministic duplicate-ticker 400 semantics only as supported by regression evidence and existing constraints.
- Implementation ownership remains limited to `app/api/companies.py`, `app/api/financial_metrics.py`, `app/repositories/company_repository.py`, `app/repositories/financial_metrics_repository.py`, `tests/test_updates_api.py`, and `tests/test_collection_updates.py`. Do not edit data collection API, main, models, conftest, or unrelated files.
- Pending test invocation after confirming isolation: `/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 ~/projects/Investment-AI-Companion/.venv/bin/python -m pytest -q -p no:cacheprovider`, from this worktree. Use deterministic fakes, no live providers, no `.env`, and no private database. Record exact red/green and full-suite results when actually run.

### Model and time tracking
- Agent: Codex (GPT-6); no subagents used.
- Exact elapsed time was not measured. This entry records a partial checkpoint, not delivery of Task 2.

## 2026-09-22 - Missing-update responses (bounded iteration, completed locally)

### Scope and plan
- User authorized only the missing-record update fix, regression tests, independent review, a local commit, and journal. Other remaining-work tasks stay paused.
- Created `fix/missing-update-not-found` at `$TMPDIR/investment-update-404` from CRUD checkpoint `83bb7ed`. Old temporary worktrees are absent, but commits remain in Git. No old registrations/branches removed.
- Both update routes raise intended HTTP 404 inside a broad exception handler that converts it to 500. Start with failing API regressions, apply the smallest fix, verify 400/500 and successful-update behavior remains intact.
- Carson implements two routes and focused tests. Coordinator handles baseline/final verification, usage checks, and documentation; separate review follows implementation.
- No migrations, dependency updates, profiles, broad formatting, push, or merge.

### Baseline and resource checks
- Fresh baseline: 537 passed, six existing warnings. Command, from `$TMPDIR`:

```bash
/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$TMPDIR/investment-update-404 ~/projects/Investment-AI-Companion/.venv/bin/python -m pytest -q -p no:cacheprovider $TMPDIR/investment-update-404/tests
```

- Usage: before work, 8% five-hour and 2% weekly used; after preparation, 14% and 3%. These are not remaining-context measurements. No exact context counter is exposed; no reset/purchase performed.
- After implementation usage: 33% five-hour/6% weekly used; initial verification: 40%/7%; review and formatting completion: 48%/9%. These account-wide snapshots do not measure task cost or context capacity.
- Coordinator and agents use the configured inherited Codex model; exact model identity and elapsed effort were not independently measured in this iteration.

### Changes and verification
- Both update routes now re-raise HTTPException before the broad exception handlers. Missing company and financial-metrics updates preserve their existing 404 messages rather than returning 500. No repository/model/dependency changes.
- Added eight cases in `tests/test_missing_updates_api.py`: missing-record exact 404 and no DML/data changes, existing successful persisted updates, business errors mapped to 400, unexpected errors mapped to generic 500 without leaking their message.
- Carson reported RED: two tests failed with 500 instead of 404, six passed. After the fix, eight passed; full suite 545 passed. The coordinator did not independently reproduce RED.
- Hume independently reviewed specification compliance and code quality: approved, no actionable findings. His focused test run passed all eight cases.
- Coordinator's first style check found new-test formatting/import/line-length issues. Carson corrected only test formatting; no functional changes.
- Coordinator reran the full command above after formatting: **545 passed, six existing deprecation warnings**.
- Default checks passed for all nine test files: `.venv/bin/python -m black --check tests`, `-m isort --check-only tests`, `-m flake8 tests` (using the primary repository interpreter from this worktree).
- Tests use isolated SQLite, with repository exceptions injected only for error mapping. No live database/provider verification or application-wide lint cleanup was performed. Legacy warnings remain out of scope.

### Delivery and next action
- Carson and Hume were closed after final reports. No owned long-running process remains from this iteration.
- This change and documentation are saved together in a local commit on `fix/missing-update-not-found`; no push or merge. Primary `master` and the user's untracked `.python-version` remain unchanged.
- Stop reason: approved bounded scope completed, not resource exhaustion. No account reset or credit purchase was needed or performed.
- Next authorized iteration: integrate this reviewed fix as appropriate, then add failing Task 2 regressions for URL omission/change/null. Broader CRUD, lifecycle, PostgreSQL, profiles, and AI work remain unfinished; see [work-state](work-state.md).

## 2026-09-22 - Company website updates (bounded test-only task, completed locally)

- User authorized the next small task with resource checks; scope is only website omission, replacement, null clearing, and invalid URL rejection. No broader CRUD/migration/AI work.
- Branch `test/company-website-updates` at `$TMPDIR/investment-website-updates`, based on reviewed `3a2b0af`; parent suite verified in this session: 545 passed, six legacy warnings.
- Existing update code already handles `exclude_unset` and optional URL serialization. Contrary to the earlier generic next-step wording, characterization tests can legitimately pass immediately; do not invent a failing bug or change correct production behavior.
- Ohm owns only `tests/test_company_website_updates.py`; coordinator owns documentation and final verification. Separate independent review follows.
- Initial resource check: 59% five-hour and 10% weekly used. These account-wide percentages are not a context measurement or a completion guarantee. No reset/purchase.
- No push/merge; preserve prior branches and the primary checkout's unrelated `.python-version`.

### Results and handoff
- Added only `tests/test_company_website_updates.py` plus coordinator documentation. Four cases verify omission, normalized replacement, null clearing, and invalid URL rejection without mutation through PUT responses, GET readback, and fresh database sessions. Production code was already correct and remains unchanged.
- Ohm reported focused four passed/full 549 passed, six existing warnings. Dalton independently approved spec and quality, no findings, and ran all four focused cases successfully.
- Coordinator independently ran the full suite: 549 passed, six existing warnings. Command from `$TMPDIR`: `/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$TMPDIR/investment-website-updates ~/projects/Investment-AI-Companion/.venv/bin/python -m pytest -q -p no:cacheprovider $TMPDIR/investment-website-updates/tests`.
- Coordinator's repository-local isort check required one blank line between third-party and application imports despite the developer's reported pass; corrected that formatting-only issue after review. Default Black/isort/flake8 checks and the suite are rerun before commit.
- Usage after preparation: 65% five-hour/11% weekly used; after implementation and full verification: 78%/13%. No exact context counter, reset, or purchase. Stop at completed scope to conserve the remaining allowance, not because a limit was reached.
- Agents Ohm and Dalton closed at delivery. Same configured inherited model; exact identity and elapsed effort not independently measured. No agent-owned long-running process.
- SQLite-only characterization; no PostgreSQL/provider calls and no claim of fixing a newly reproduced bug. Existing warnings remain.
- Next separately authorized slice: metric partial-update/null regression coverage. The full Task 2 remains incomplete. Keep this local branch for later integration; no automatic push/merge.
- Final post-format verification: 549 passed, six existing warnings; default Black/isort/flake8 passed for all ten test files. After review and final verification, usage was 85% five-hour/14% weekly consumed. Scope completed with remaining allowance; both agent shutdowns confirmed.

## 2026-09-26 - Local API demo and request guide

- User approved running the latest tested backend with an isolated database and documenting API requests. Worktree `$TMPDIR/investment-api-demo`, branch `chore/local-api-demo`, base `731c513`. No production behavior/dependency changes or merge/push.
- Design: reuse installed Python environment and existing app; fresh owner-only PostgreSQL cluster, Unix socket only, loopback HTTP, synthetic data. Avoid real `.env`, API credentials and developer database. Provide a curl walkthrough and repeatable HTTP smoke client; review them independently.
- Coordinator initialized PostgreSQL14.19 at `$TMPDIR/iac-demo.h7TbGw/data`, role `demo`, DB `investment_demo`, socket directory `$TMPDIR/iac-demo.h7TbGw`, port15432, host authentication rejected and TCP listening disabled.
- API runs detached on `127.0.0.1:8081` with clean environment and DEBUG=False. Logs/PID reside in the runtime directory; these intentionally running services remain available to the user. Temporary files are not durable storage or backups.
- Verified startup schema creation, company POST and financial-metrics POST on PostgreSQL, Swagger HTML200, and diagnostic endpoint403. Seeded one synthetic `DEMO` company and one metrics row (IDs1 initially); no external providers called.
- Fresh isolated regression suite: 549 passed, six existing deprecation warnings. Command from `$TMPDIR`: `/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$TMPDIR/investment-api-demo ~/projects/Investment-AI-Companion/.venv/bin/python -m pytest -q -p no:cacheprovider $TMPDIR/investment-api-demo/tests`.
- Curie develops only `docs/api-demo.md` and `scripts/smoke_demo.py`; coordinator owns runtime, README and state/journal. Independent review and final live smoke results follow below.
- Initial usage60% five-hour/26% weekly; after launch73%/28%. No context-capacity inference, reset or purchase. Exact agent model/effort duration not independently measured.
- This manually tested local PostgreSQL runtime does not replace the remaining automated migration/integration-test work. AI/profile functionality remains unimplemented; provider metrics route remains a placeholder.
- Curie's smoke and coordinator repeat passed against live PostgreSQL, including CRUD, persisted updates, 422/404 and own-record cleanup. Script passed Black79/isort/flake8.
- Ohm's review found one proxy/config inheritance concern; all curl examples now use `-q --noproxy '*'`. Otherwise approved by static review. Restart commands documented but not exercised.
- A usage-limit error blocked the final documentation/commit on the previous turn. Existing files and running services were preserved. User then authorized continuation; limits now report 0% used. No reset was redeemed by the coordinator.
- Demo documentation checkpoint completed before adding reusable fixtures. No production code changed, no push/merge. Intentional API/PostgreSQL services remain available; agents are closed after their reports.

## 2026-09-26 - Reusable synthetic demo fixtures (completed locally)

- User requested persistent/reproducible test data for API and future frontend testing. Worktree `$TMPDIR/investment-demo-fixtures`, branch `feature/reusable-demo-fixtures`, base `83940ea`.
- Decision: versioned JSON plus create-only HTTP seeder; keep the running API unchanged and avoid direct DB/private settings access. Default preview is GET-only; --apply explicit. Existing records/values remain unchanged; partial failures can be resumed by rerun, not rolled back across requests.
- Coordinator fixture: six explicitly synthetic companies, five currencies, 20 financial rows across2023-2025 annual/Q12026. Profit/loss/zero/null/no-reports scenarios. No real security data or unsupported ETF/bond claims.
- Existing live records include original `DEMO` and a user-created `string` ticker. Neither may be modified or removed by seeding.
- Developer Laplace owns `scripts/seed_demo.py` and `tests/test_seed_demo.py`; coordinator owns fixture/schema tests/documentation. Independent review follows before live writes.
- Fixture schema/scenario verification: two tests passed, six existing warnings. Full seed behavior tests/review/live application pending.
- Usage restarted at0% five-hour/weekly as reported by tool, not reset by coordinator; after preparation24% five-hour/4% weekly used. No exact context counter available.

### Verification and review
- Laplace implemented only seeder and unit tests. Initial TDD run failed collection because the implementation module did not exist; subsequent60 focused cases passed. This is new functionality, not a claim of reproducing an old application bug.
- Volta independently reviewed fixture, script, tests and guide: approved without actionable findings; 62 focused cases passed. Tests cover dry run, creation, repeatability, edits/unrelated records, timezone equivalence, pagination, collisions before writes, invalid fixtures and partial-failure resumption.
- Coordinator reran full isolated suite: **611 passed, six existing warnings**. Exact command from `$TMPDIR`: `/usr/bin/env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$TMPDIR/investment-demo-fixtures ~/projects/Investment-AI-Companion/.venv/bin/python -m pytest -q -p no:cacheprovider $TMPDIR/investment-demo-fixtures/tests`.
- Default Black/isort/flake8 checks passed for `scripts/seed_demo.py`, `tests/test_seed_demo.py`, and `tests/test_demo_fixture.py` from the worktree. No production app/style/dependency changes.
- Live CLI dry run against verified loopback demo planned6companies/20metrics and performed no writes. First `--apply` created6companies/20metrics; second `--apply` created0/0 and skipped all6/20. UTC matching worked against PostgreSQL's offset timestamps.
- Compared pre-seed JSON snapshots against fresh API reads: both preexisting companies (including user-created ticker `string`) and original metrics row were unchanged. At verification total8companies/21metrics; fixture IDs6-11. IDs are not portable and docs do not rely on them.
- One initial coordinator curl snapshot command was rejected by shell globbing before any request; quoting the URL corrected the launcher. No data writes were involved in that error.

### Delivery and continuity
- Both agents closed. API and PostgreSQL intentionally remain running for the user. No other long-running process.
- Dataset/scenarios and commands: [demo-data](demo-data.md). API request/lifecycle examples: [api-demo](api-demo.md). JSON fixture is versioned and can repopulate a new isolated demo; temporary DB files are not backups.
- At final verification70% five-hour/11% weekly allowance was used. Completed this scope without another limit failure; no reset/purchase. Exact effort/model identity not independently measured; agents used inherited model.
- Work saved locally on `feature/reusable-demo-fixtures`; no push/merge. Remaining technical tasks are unchanged. Next separately authorized task can cover metric partial updates/null; do not reset the user's running demo to develop it.
