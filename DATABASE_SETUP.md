# Database Setup Guide

This guide explains how to set up the PostgreSQL database for the Investment AI Companion application.

## Prerequisites

1. **PostgreSQL** installed and running
2. **Python** with virtual environment activated
3. **Dependencies** installed from the hashed lock
   (`pip install --require-hashes -r requirements-dev.lock` for tests,
   or `requirements.lock` for the application only)

## First-time local database (v1.0)

PostgreSQL is the real local database. Do not run `python setup_database.py --seed` on the real database. That command loads three sample companies (Apple, Microsoft, and Tesla). Their ratios are stored as percents, which is not the unit the score uses.

Safe path: create the database, build the schema without sample rows, then import real instruments.

```bash
# 1. Create the database (the manual commands below do the same).
createdb investment_ai

# 2. Build the current schema. This does not load sample companies.
python setup_database.py
```

`python setup_database.py` runs `alembic upgrade head`, so the database records its Alembic revision. A later `alembic upgrade head` applies only the newer revisions. Do not run `alembic stamp head` on it.

Then import real instruments through the application (the company forms, or the data-collection endpoints). Do not pass `--seed`.

`python setup_database.py --seed` is only for an empty throwaway SQLite file, for example with `DATABASE_URL` set to `sqlite:///throwaway.db` for that one command. The command exits with status 1, and writes no sample rows, when `DATABASE_URL` points at PostgreSQL. That includes the `postgres://` alias and a driver suffix such as `postgresql+psycopg2`. The same refusal applies when the database already has a company, when the URL is not SQLite, and when the URL cannot be read. The error goes to stderr and does not include the URL.

`--allow-sample-seed` overrides that refusal. Do not pass it against the real database. It is a command-line flag, not an environment variable, so a value left in `.env` cannot turn it on. The seeder still skips a database that already has a company, so the sample rows are not added beside real ones. `--allow-sample-seed` without `--seed` is a usage error (exit status 2).

### Manual Setup

Create an empty database, then build the schema with migrations.
`setup_database.py` runs `alembic upgrade head`. Application startup
runs it only on an empty database. Neither calls `create_all`.

```bash
# 1. Create an empty database
createdb investment_ai

# 2. Build the current schema
python setup_database.py

# 3. Start the application
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Startup on an empty database runs the same upgrade. A database at
the current head starts normally.

### Upgrading an existing database

Startup does not upgrade a database that already has an Alembic
version. When a new version of the code adds a revision, the database
is behind head, and startup stops before it serves with
`DatabaseNotAtHeadError`. Nothing is changed. Upgrade it on purpose:

1. Take a backup first. For PostgreSQL run
   `python -m scripts.postgres_backup backup` (see
   [docs/postgres-backup.md](docs/postgres-backup.md)). For a SQLite
   file, copy the file while the application is stopped.
2. Run `python setup_database.py`. It prints the current revision
   and the head, then runs `alembic upgrade head`. It does not ask
   for confirmation. `alembic upgrade head` on its own does the same.
3. Start the application again.

Some revisions rebuild tables (`0006`, `0007`) or stop on duplicate
tickers (`0003`). The backup is what lets you go back if a revision
fails or changes data you did not expect.

A database can also be ahead of the code. That happens when a newer
branch applied a revision and you switched back to older code. Startup
and `python setup_database.py` both stop with
`DatabaseAheadOfCodeError` and change nothing, because these scripts
cannot upgrade or downgrade from a revision they do not have. Switch
to the newer code, or restore a backup taken before that upgrade.

A database whose only table is `alembic_version`, with a revision in
it, is not treated as empty. The revision says the tables were built,
so startup and `python setup_database.py` stop with
`VersionWithoutTablesError` and change nothing. Check that
`DATABASE_URL` names the database (and on PostgreSQL the schema) you
meant, or restore a backup. An `alembic_version` table with no row is
empty and is built as usual.

`alembic upgrade head` on an empty database builds the same schema
as the models. `alembic downgrade base` keeps `companies` and
`financial_metrics`, so a later `alembic upgrade head` on SQLite adds
`instrument_type` to the kept table with `ALTER TABLE`. That CHECK is
enforced but has no name, unlike the `ck_companies_instrument_type`
a fresh build has. The database is versioned, so adoption does not
compare it.

A database that already has tables and no `alembic_version` is left
unchanged. `--adopt-existing` compares it with the current models:
tables, columns, column types, nullability, server defaults, primary
keys (on PostgreSQL also the sequence or identity behind each `id`),
indexes (including the `upper(ticker)` index), unique constraints,
foreign keys, and CHECK constraints. CHECK constraints are compared by
name.
On SQLite their SQL text is compared too. PostgreSQL stores a
rewritten form of a CHECK, so there only the names are compared.
On SQLite, a compared table or index whose stored SQL has a comment
(`--` or `/*`) is refused: a comment can read like a constraint the
table does not have. On SQLite, a trigger or a view that uses a
compared table is refused too, because triggers and views are not
compared. PostgreSQL triggers and views are not checked. Column
collations are not compared on either database. When everything
matches, it records
the current revision with `alembic stamp head` and keeps the rows. A
mismatch stops with no changes. `--adopt-existing` never builds or
upgrades: on an empty database, or on a database that already has an
Alembic version behind head, it stops and changes nothing. Run
`python setup_database.py` without the flag for those. Do not run `alembic stamp head` by
hand on a database whose tables do not match: every later upgrade
would skip the revisions that stamp records as applied. Do not run
`alembic upgrade head` on that database: the upgrade alters tables
that already have the current columns and fails.

```bash
python setup_database.py --adopt-existing
```

Tables with an `alembic_version` table that has no row (what
`alembic stamp base` leaves) are at base. `python setup_database.py`
upgrades them from base, which is the path for a `companies` table
from before revision `0001`. When the tables already match the
models, setup, startup, and `--adopt-existing` stop with a fixed
message and change nothing: the upgrade from base would fail on the
existing tables. Take a backup, drop the empty `alembic_version`
table, then run `python setup_database.py --adopt-existing`.

## Database Configuration

### Environment Variables

Create a `.env` file in your project root:

```env
# Database connection
DATABASE_URL=postgresql://username:password@localhost:5432/investment_ai

# DEBUG defaults to false. Set it true only for /api/v1/test-config.
DEBUG=False
# Required. At least 32 characters. Generate with:
# python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY=
# Comma-separated origins, or a JSON list.
BACKEND_CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### Connection String Format

```
postgresql://username:password@host:port/database_name
```

**Examples:**
- Local development: `postgresql://postgres:password@localhost:5432/investment_ai`
- With SSL: `postgresql://user:pass@host:5432/db?sslmode=require`

## Database Schema

### Tables Created

1. **`companies`** - Company information
   - Primary key: `id` (auto-increment)
   - Unique constraints: `ticker`, `(name, ticker)`
   - Indexes: `id`, `name`, `ticker`

2. **`financial_metrics`** - Financial performance data
   - Primary key: `id` (auto-increment)
   - Foreign key: `company_id` → `companies.id`
   - Unique constraint: `(company_id, period_end, period_type)`
   - Indexes: `id`, `company_id`
   - `revenue`, `net_income`, `total_assets`, `total_liabilities`, and
     `total_equity` are exact decimals: `NUMERIC(28, 8)` on PostgreSQL,
     the 8-place text on SQLite (revision `0013`). The ratio columns
     are floats. The columns hold up to `1e20`, but the API and the
     `/ui` form accept only `-1e18` to `1e18`, so a legacy row above
     that is shown and must be lowered or cleared before its period
     can be saved again.

### Relationships

- **One-to-Many**: Company → Financial Metrics
- **Cascade Delete**: Deleting a company removes all related metrics

## Sample Data

Do not run `python setup_database.py --seed` on the real database. The legacy seed adds:

- **3 Sample Companies**: Apple, Microsoft, Tesla
- **2 Financial Records**: Apple's 2022-2023 annual metrics, with ratios stored as percents

The companies are stored with `is_synthetic` true and source `demo`, and the metrics with source `demo`, so the figures are not shown as the owner's own manual data.

It runs only against an empty SQLite file unless `--allow-sample-seed` is passed. Without the flag, a database that already has a company is refused before any table is created. With the flag, missing tables are still created, but no sample rows are added beside an existing company. The seed is one transaction: if it fails, no sample rows are written.

## Troubleshooting

When `python setup_database.py` fails, it prints `Database setup failed.` and a line such as `Error type: OperationalError. See Troubleshooting in DATABASE_SETUP.md.` The driver's own message is not printed, because it can contain the URL and the password. `OperationalError` usually means one of the issues below, or a wrong user or password in `DATABASE_URL`.

Some failures print their own fixed guidance instead of the `Error type` line, because that text holds no URL: a database with tables and no `alembic_version` (run `python setup_database.py --adopt-existing` when the tables match this version), an adoption the schema check refused, a database behind the Alembic head, a database at a revision this code does not have, a revision with no tables, an `alembic_version` table with no revision in it (`EmptyVersionTableError`), and a table missing columns from revision `0001` or `0008`.

A revision that stops on legacy data prints only `Error type: <name>`. `alembic upgrade head` run on its own prints the full message, which names the row ids and no URL. Those revisions are listed under Common Issues below.

### Common Issues

1. **Connection Refused**
   ```
   Error: connection to server at "localhost" (127.0.0.1), port 5432 failed
   ```
   **Solution**: Start PostgreSQL service

2. **Database Does Not Exist**
   ```
   Error: database "investment_ai" does not exist
   ```
   **Solution**: Create database first: `createdb investment_ai`

3. **Permission Denied**
   ```
   Error: permission denied for database "investment_ai"
   ```
   **Solution**: Check user permissions or create user with proper rights

4. **Port Already in Use**
   ```
   Error: port 5432 is already in use
   ```
   **Solution**: Check if another PostgreSQL instance is running

5. **`OversizedStatementAmountError` (revision `0013`)**

   A `financial_metrics` row has a revenue, net income, total assets,
   total liabilities, or total equity that is not finite, is text
   that is not a number, or is `1e20` or more after rounding to 8
   places. Revision `0013` changed nothing. On SQLite, earlier
   revisions applied by the same run may already be stored, and the
   next run continues from the last one. **Solution**: Take a backup.
   Run `alembic upgrade head` to see the ids. Correct those cells, or
   set them to NULL, then run `python setup_database.py` again.

6. **`OversizedAumError` (revision `0012`)**

   A `fund_attributes.aum` is not finite, is text that is not a
   number, or is `1e16` or more after rounding to 8 places. Revision
   `0012` changed nothing. On SQLite, earlier revisions applied by the
   same run may already be stored, and the next run continues from the
   last one. **Solution**: Take a backup. Run `alembic upgrade head`
   to see the ids. Correct those amounts, or set `aum`,
   `aum_currency`, and `aum_as_of` to NULL together, then run setup
   again.

7. **`LeftoverBatchCopyError` (revision `0013`), or `table
   _alembic_tmp_fund_attributes already exists` (revision `0012`)**

   A SQLite rebuild that did not finish can leave a copy table named
   `_alembic_tmp_<table>`, and the next run cannot create it again.
   Revision `0013` stops before any change. Its own copy runs in one
   transaction and rolls back on failure, so the table comes from an
   earlier build of `0013`, `0012`, or a manual batch step.
   **Solution**: Stop the application and copy the database file. If
   `financial_metrics` (or `fund_attributes` for `0012`) still has
   every row, drop the `_alembic_tmp_` table with `sqlite3`, for
   example `DROP TABLE _alembic_tmp_financial_metrics;`, and run setup
   again. `0013` keeps a `financial_metrics` row whose company is
   gone. `0012` does not yet (issue #179): if the run after the drop
   prints only `Error type: IntegrityError`, a `fund_attributes` row
   points to a missing company, and that run leaves
   `_alembic_tmp_fund_attributes` behind again, so drop it again after
   you fix or delete that row. If the original table is missing,
   restore the copy taken before the upgrade.

8. **`PendingRollbackError` (revision `0013`)**

   The `financial_metrics` copy stopped (Ctrl-C, a full disk, or an
   I/O or memory error) and its connection was closed. Nothing was
   committed, and the database is still at `0012`. **Solution**: Fix
   the cause and run setup again.

9. **`EmptyVersionTableError`**

   The database has tables and an `alembic_version` table with no
   revision in it, for example after `alembic stamp base`. Nothing
   was changed. **Solution**: Follow the printed message. When the
   tables match this version, take a backup, drop the empty
   `alembic_version` table, and run
   `python setup_database.py --adopt-existing`. When an older version
   built them, see "Upgrading an existing database" above.

### PostgreSQL Commands

```bash
# Start PostgreSQL service
sudo systemctl start postgresql

# Connect to PostgreSQL
psql -U postgres

# List databases
\l

# Create database
CREATE DATABASE investment_ai;

# Grant permissions
GRANT ALL PRIVILEGES ON DATABASE investment_ai TO username;

# Exit
\q
```

## Local v1.0 and production

The owner's local v1.0 database is PostgreSQL with real instruments. Create the database, run `python setup_database.py` with no `--seed`, then import real instruments. That command runs `alembic upgrade head`, so a later `alembic upgrade head` applies only the newer revisions. Do not run `python setup_database.py --seed` on the real database.

A throwaway SQLite file is the only database `--seed` fills without `--allow-sample-seed`.

A deployed database uses Alembic for schema changes, has no sample data, and keeps `DEBUG` false.

## Next Steps

After database setup:

1. **Test the API**: Visit `http://localhost:8000/docs`
2. **Create Companies**: Use POST `/api/v1/companies/`
3. **Add Financial Metrics**: Use POST `/api/v1/financial-metrics/`
4. **Run Tests**: `pytest` (when implemented)

## Alembic Migrations

`alembic upgrade head` on an empty database builds the current schema.
The same command applies later revisions to a database that already
has `alembic_version`.

```bash
# Build or update the schema
alembic upgrade head

# Create a new revision after a model change
alembic revision --autogenerate -m "Description of changes"

# Roll back one revision
alembic downgrade -1
```

`alembic stamp head` is only for a database this version already
built, recorded with `python setup_database.py --adopt-existing` after
the schema check passes. On a database an older version built, stamping
head would skip revisions added since.

## Support

If you encounter issues:

1. Check the error messages carefully
2. Verify PostgreSQL is running
3. Confirm database connection string
4. Check user permissions
5. Review the application logs
