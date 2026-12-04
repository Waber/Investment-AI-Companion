# Database Setup Guide

This guide explains how to set up the PostgreSQL database for the Investment AI Companion application.

## Prerequisites

1. **PostgreSQL** installed and running
2. **Python** with virtual environment activated
3. **Dependencies** installed from the hashed lock
   (`pip install --require-hashes -r requirements-dev.lock` for tests,
   or `requirements.lock` for the application only)

## Quick Setup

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
2. Run `python setup_database.py`. It runs `alembic upgrade head`.
   `alembic upgrade head` on its own does the same.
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

`--seed` still loads the sample companies after the schema exists.
Use it only on a disposable database.

```bash
python setup_database.py --seed
```

A database that already has tables and no `alembic_version` is left
unchanged. `--adopt-existing` compares it with the current models:
tables, columns, column types, nullability, server defaults, indexes
(including the `upper(ticker)` index), unique constraints, foreign
keys, and CHECK constraints. CHECK constraints are compared by name.
On SQLite their SQL text is compared too. PostgreSQL stores a
rewritten form of a CHECK, so there only the names are compared.
On SQLite, a compared table or index whose stored SQL has a comment
(`--` or `/*`) is refused: a comment can read like a constraint the
table does not have. Primary keys are not compared. When everything matches, it records
the current revision with `alembic stamp head` and keeps the rows. A
mismatch stops with no changes. Do not run `alembic stamp head` by
hand on a database whose tables do not match: every later upgrade
would skip the revisions that stamp records as applied. Do not run
`alembic upgrade head` on that database: the upgrade alters tables
that already have the current columns and fails.

```bash
python setup_database.py --adopt-existing
```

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

### Relationships

- **One-to-Many**: Company → Financial Metrics
- **Cascade Delete**: Deleting a company removes all related metrics

## Sample Data

The seed script adds:

- **3 Sample Companies**: Apple, Microsoft, Tesla
- **2 Financial Records**: Apple's 2022-2023 annual metrics

## Troubleshooting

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

## Development vs Production

### Development
- Use `setup_database.py`, which runs `alembic upgrade head`
- Sample data only when you pass `--seed` on a disposable database
- Debug mode enabled
- Local PostgreSQL instance

### Production
- Alembic migrations are the schema path here too
- No sample data
- Debug mode disabled
- Managed PostgreSQL service (e.g., AWS RDS, Google Cloud SQL)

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
