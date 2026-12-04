# Run And Debug The Backend In An IDE

The current application is a FastAPI backend with Swagger, not a separate
frontend. Investor profiles and AI analysis are not implemented. This guide
describes local development, not a public deployment: there is no authentication.

## 1. Open The Correct Source And Interpreter

Open the checkout containing this guide in PyCharm (**File > Open**). The
recovery worktree from the September session is
`$TMPDIR/investment-pr-delivery`; temporary directories can disappear, so
prefer a persistent checkout for ongoing work.

### Create the virtual environment on each machine

A virtual environment (`.venv`) is the Python counterpart of the
classpath Maven or Gradle builds for a Java project: its own interpreter
and the exact libraries from the lock, for this checkout only. It holds
absolute paths and platform binaries, so it belongs to one machine.
Create it on every machine from the lock; never commit or copy it
(`.gitignore` excludes `.venv/`).

Use Python 3.12, the version CI runs. Python 3.14 does not install the
locks yet ([#73](https://github.com/Waber/Investment-AI-Companion/issues/73)).
On macOS with Homebrew:

```bash
brew install python@3.12
which -a python3.12        # the first entry is the one the shell runs
python3.12 --version       # Python 3.12.x
```

From the checkout root, create the environment and install the hashed
dev lock:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements-dev.lock
.venv/bin/python -m pytest -q
```

That was checked on 2026-10-20 with Homebrew Python 3.12.15 on macOS
arm64. Use `requirements.lock` instead when the environment only runs
the API. Do not upgrade an existing environment merely to follow this
guide. After a lock changes, rerun the install command, or delete
`.venv` and create it again.

### Select the interpreter in the IDE

Select `<checkout>/.venv/bin/python` once per machine and IDE. On the
original development machine it is:

```text
~/IdeaProjects/Investment-AI-Companion/.venv/bin/python
```

The setting stays local: `.idea/` and `.vscode/` are git-ignored, so IDEs on
different machines do not overwrite each other's configuration.

- **PyCharm**: **Settings > Project > Python Interpreter > Add
  Interpreter > Add Local Interpreter > Select existing**, then choose
  `.venv/bin/python` in the checkout.
- **IntelliJ IDEA**: install the Python plugin, then **File > Project
  Structure > SDKs > + > Add Python SDK from disk > Virtualenv
  Environment > Existing environment** with the same path, and select
  that SDK for the project (or as the module SDK).
- **Cursor** (based on VS Code): install the Python extension, open
  the command palette, run **Python: Select Interpreter**, and choose
  `.venv`. Cursor usually offers a `.venv` in the opened folder on its
  own, which is one reason to keep that name.

The interpreter does not choose the source checkout: open the checkout
that contains this guide, and keep one `.venv` per checkout.

## 2. Prepare A Dedicated Local Database

Use a dedicated, disposable PostgreSQL database, never a production database.
The September demo used a private Unix socket and temporary database files.
Those paths are historical and must not be assumed to survive cleanup/reboot.
See [API demo lifecycle](api-demo.md) if that cluster still exists. If it does
not, provision a new local database before continuing. Do not run `initdb`
against an existing cluster or point the API at an unrelated database.

For an already running local PostgreSQL server, the following terminal commands
create a new, dedicated login and database. They require a PostgreSQL administrator
login; replace `YOUR_LOCAL_PG_ADMIN` and the port with your local configuration.
Choose unused names and stop on errors, rather than reusing an unknown database.

```bash
createuser -h 127.0.0.1 -p 5432 -U YOUR_LOCAL_PG_ADMIN -P iac_demo
createdb -h 127.0.0.1 -p 5432 -U YOUR_LOCAL_PG_ADMIN -O iac_demo iac_demo
```

The password prompt avoids putting the password in shell history. The resulting
SQLAlchemy URL has the form
`postgresql://iac_demo:URL_ENCODED_PASSWORD@127.0.0.1:5432/iac_demo`.
Percent-encode special characters in the password. Keep the URL local and do not
commit it. Installing/initializing a PostgreSQL server is a prerequisite, not
performed by these commands. Redis, Elasticsearch and provider keys are not
required for the company/financial-metrics CRUD walkthrough.

No setup command is needed here: the application creates the tables
when it starts (step 4), with the `DATABASE_URL` from the run
configuration. A shell in this step has no `DATABASE_URL`, so
`python setup_database.py` run there would use the checkout's `.env`
or the code default, not this database.

This database is disposable, and the same rule holds for it as for
any other PostgreSQL database. Do not run `python setup_database.py --seed` on the real database.
`--seed` is for an empty throwaway SQLite file. It refuses a
PostgreSQL URL and a database that already has companies unless
`--allow-sample-seed` is set. Do not pass that flag against this
database either. The flag is not an environment variable. Details are
in [Database Setup](../DATABASE_SETUP.md).

## 3. Create A Run/Debug Configuration

Create an empty local runtime directory outside the source checkout, for example
`$HOME/.local/share/investment-ai-demo`. It must not contain `.env`; the app loads
that filename relative to its working directory. Resolve `$HOME` to the actual
absolute path in IDE fields.

Choose **Run > Edit Configurations > + > Python** and set:

| Field | Value |
| --- | --- |
| Name | `Investment API local` |
| Target type | Module name |
| Module name | `uvicorn` |
| Parameters | `main:app --host 127.0.0.1 --port 8082` |
| Interpreter | The Python 3.12 environment selected above |
| Working directory | Your empty runtime directory |

Disable inherited system environment variables, automatic content/source roots
in `PYTHONPATH`, and any IDE `.env` loader. Add these environment variables as
individual entries, with literal values and no shell quoting:

| Variable | Value |
| --- | --- |
| `PYTHONPATH` | Absolute path to the checkout containing this guide |
| `PATH` | `/usr/bin:/bin` (macOS/Linux) |
| `PYTHONDONTWRITEBYTECODE` | `1` |
| `DATABASE_URL` | Your dedicated PostgreSQL URL from step 2 |
| `DEBUG` | `False` |
| `BACKEND_CORS_ORIGINS` | `[]`, or a comma-separated origin list |
| `OPENAI_API_KEY` | Empty |
| `SECRET_KEY` | Required. A locally generated random value |
| `DEMO_SEED_ENABLED` | `true` for this disposable API, so `seed_demo --base-url` can mark rows demo. Leave it unset, or `false`, on any other server |

Generate the secret using the selected interpreter:

```bash
python -c 'import secrets; print(secrets.token_urlsafe(32))'
```

Paste the result into the field; IDE fields do not evaluate shell commands.
Keep this configuration local, not committed. Other Python IDEs need the same
interpreter, module, arguments, working directory and environment values.

`python main.py` binds `127.0.0.1:8000`. This IDE configuration uses port
8082 on the same loopback address. `BACKEND_CORS_ORIGINS` accepts a
comma-separated list (`http://localhost:3000,http://127.0.0.1:3000`) or a
JSON list. `[]` means no browser origins. Startup fails when `SECRET_KEY`
is missing. `ALLOWED_HOSTS` defaults to `localhost` and `127.0.0.1` and is
enforced. Do not add `--reload` for debugging. `DEBUG=False` does not
disable IDE breakpoints.

## 4. Run And Verify

Click **Run**, then open [Swagger](http://127.0.0.1:8082/docs). Check the console
for database errors and make a database-backed request:

```bash
curl -q --noproxy '*' -fsS 'http://127.0.0.1:8082/api/v1/companies/?skip=0&limit=100'
```

An empty new database should return `[]`. Startup initializes tables through
`init_db()` during the application lifespan. An empty database is created by
`alembic upgrade head`. A database behind the current Alembic head stops
startup unchanged: take a backup, then run `python setup_database.py` (see
`DATABASE_SETUP.md`, "Upgrading an existing database"). A database with tables and no
Alembic version stops startup until `python setup_database.py --adopt-existing`
confirms the tables match this version. A database initialization failure
aborts startup; fix the connection or permissions before restarting. The root endpoint
is not a continuous database health check after startup.

For debugging, set a breakpoint in a GET handler in `app/api/companies.py`, use
**Debug**, and request that endpoint. Resume execution to receive the response.
Stop only this IDE process with **Stop**; do not kill another API or database.
Port 8082 avoids the earlier demo's 8081; if occupied, choose a free port and
update all URLs. Two API processes using the same database see the same writes.

## 5. Load Test Data

From the checkout root, using the selected interpreter, preview first:

```bash
python -m scripts.seed_demo --base-url http://127.0.0.1:8082
# Only after verifying that this API uses your disposable database:
python -m scripts.seed_demo --base-url http://127.0.0.1:8082 --apply
```

The fixture adds six synthetic companies and 20 financial records. Repeated
application does not overwrite existing values. Run one seeder at a time;
multi-request writes are not atomic. See [demo data](demo-data.md) for details
and [API requests](api-demo.md) for curl examples, substituting port 8082.
Avoid external collection endpoints during synthetic testing.
`fetch-financial-metrics` calls the configured collector (Yahoo when
`DATA_COLLECTOR=yahoo`) and stores what it returns.

## Troubleshooting And Verification Limits

- Import errors: check interpreter, module target and explicit `PYTHONPATH`.
- `python3.12` fails to start or reports another version: run
  `which -a python3.12`. An older entry earlier on `PATH` (for example a
  broken link in `~/.local/bin`) wins over Homebrew's
  `/opt/homebrew/bin/python3.12`; remove it or call the full path.
- `git status` lists `.venv/` files: the checkout predates the
  `.gitignore` entry; pull `master`. Do not commit the environment.
- Database errors: check PostgreSQL status, database ownership and the URL.
- Settings errors: ensure the working directory has no `.env` and CORS is `[]`. Check `SECRET_KEY` is at least 32 characters.
- Blank Swagger: CDN assets require network access; use curl or OpenAPI JSON.
- `/api/v1/test-config` returns 403: expected with `DEBUG=False`.
- No breakpoint: check Debug mode, route, port and source checkout; omit reload.
- Missing temporary files: recover committed code from Git and reprovision an
  isolated database. Fixtures restore baseline samples, not user edits.

IDE GUI execution, fresh dependency installation and new database provisioning
were not performed for this guide. Tests do not establish those workflows.
Field names vary by IDE version; see the
[JetBrains Python configuration reference](https://www.jetbrains.com/help/pycharm/run-debug-configuration-python.html).
