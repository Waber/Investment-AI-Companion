# Local PostgreSQL backup

This page is the backup and restore procedure for the personal
PostgreSQL database on the owner's Mac. The local v1.0 setup note
(issue #173) can link here.

The command writes a custom-format dump with `pg_dump -Fc` and loads
it with `pg_restore` into a different, empty database. It does not
copy the dump to a server, encrypt it, or delete old files. Off-site
copies and encryption stay with issue #56.

Run it from the repository with the virtual environment active, so
`sqlalchemy` and `python-dotenv` are the ones the app uses:

```bash
source .venv/bin/activate
python -m scripts.postgres_backup backup
python -m scripts.postgres_backup restore DUMPFILE
```

`python -m scripts.postgres_backup --help` prints the same two
commands.

## Install the client tools on a Mac

`pg_dump` and `pg_restore` are not part of this repository. They
come with the PostgreSQL client. Homebrew:

```bash
brew install libpq
```

Apple silicon puts the tools in `/opt/homebrew/opt/libpq/bin`.
An Intel Mac puts them in `/usr/local/opt/libpq/bin`. Add that
directory to `PATH` (for example in `~/.zshrc`) and open a new
terminal. `pg_dump --version` should then print a version.

Use a client whose major version is the same as the server, or
newer. A client older than the server stops instead of writing a
dump. Postgres.app also ships these tools; add its `bin` directory
to `PATH` if you use that app instead of Homebrew.

Keep the client tools on the latest minor release, and use
`pg_dump` and `pg_restore` 16.10 or later (17.6 or later on 17).
Older releases have restore-time injection bugs:
[CVE-2025-8714](https://www.postgresql.org/support/security/CVE-2025-8714/)
(`pg_dump`) and
[CVE-2025-8715](https://www.postgresql.org/support/security/CVE-2025-8715/)
(`pg_restore`). `brew upgrade libpq` updates a Homebrew install.

## Where the password is read

`DATABASE_URL` in the environment is used first. When that variable
is unset, the command reads the `DATABASE_URL` line from `.env` in
the current directory and ignores every other line in that file.

The password is passed to `pg_dump` and `pg_restore` as
`PGPASSWORD`. It is not placed on the command line, so `ps` and
the shell history do not show it. The command does not print it.
A refusal message is fixed text and holds no part of the URL. If a
tool includes the password in an error, the command replaces it
with `***` before printing the error.

The URL is read once, by SQLAlchemy, the same way the app reads
it. A password may contain `?`, `/`, `:`, `#`, a space, or `%`
as typed. Write an `@` in the password or the role name as
`%40`, and a `/` in the role name as `%2F`. A URL with more than
one `@`, an `@` in the host or the database name, or an `@` that
SQLAlchemy does not read as the end of the role and password (for
example `me/x:pw@host` or a `:///` typo), is refused before any part
of it reaches `pg_dump`, a file name, or a message. The port must
be from 1 to 65535. A control character (such as a NUL
byte or a tab) in the role, password, host, or query is refused,
and so is a host list such as `a,b`. `postgres://` and
`postgresql://` both work.

The client process receives `PATH`, `HOME`, `LANG`, `LC_*`, and
`TMPDIR` when those are set, plus `PGPASSWORD` and any SSL setting
named in the URL. It does not inherit other `PG*` variables, such
as `PGSERVICEFILE`, `PGOPTIONS`, a parent `PGSSLMODE`, or
`PGPASSFILE`.

The command ignores `PG*` environment variables everywhere, so
`PGHOST`, `PGHOSTADDR`, `PGPORT`, `PGSERVICE`, `PGDATABASE`,
`PGUSER`, and the rest set in your shell change nothing. The check
that a restore target is empty runs inside the command, and it
connects with those variables removed. A URL without a port means
port 5432, for that check and for `pg_dump` and `pg_restore`. The
app itself still follows `PG*` variables: `PGHOST` and `PGPORT` when
`DATABASE_URL` leaves the host or port out, and `PGHOSTADDR` and
`PGSERVICE` even when it names them. Unset those in the shell that
runs the app, or name the host and port in `DATABASE_URL` and leave
`PGHOSTADDR` and `PGSERVICE` unset, so the app and this command use
the same server.

Prefer the environment or `.env` for any URL that contains a
password. `--target-url` overrides `RESTORE_DATABASE_URL`, but a
URL on the command line can appear in shell history and in `ps`.

## Backup

With `DATABASE_URL` pointing at the personal database:

```bash
python -m scripts.postgres_backup backup
```

On a Mac the file is written under:

```text
~/Library/Application Support/Investment-AI-Companion/backups/
```

A sample name, with the database name and a UTC timestamp:

```text
~/Library/Application Support/Investment-AI-Companion/backups/investment-ai-investment_ai-20261203T092500Z.dump
```

The directory is created with mode `0700`. The dump file is created
with mode `0600` before `pg_dump` writes into it, so the file is
not briefly world-readable. If the dump does not succeed, including
when the command is interrupted, that file is removed. An existing
file is left as it is: run the command again
in a later second, or pass `--output` with a new path outside this
repository. A path inside the repository is refused. `*.dump` is
listed in `.gitignore` as a second guard.

On Linux the default directory is
`$XDG_DATA_HOME/investment-ai-companion/backups`, or
`~/.local/share/investment-ai-companion/backups` when
`XDG_DATA_HOME` is unset. The Mac path above is the one to use on
the owner's machine.

A successful run prints `Wrote` and the path, and exits 0.

## Restore into a new empty database

Restore only a dump this command made from your own database. A
custom-format dump holds SQL that `pg_restore` runs as the role in
the target URL. On Homebrew that role is often a superuser, so a
dump from someone else can run any command that role can.

Create a database that is not the one `DATABASE_URL` names. This
example uses `investment_ai_restore`. `createdb` may ask for the
database password; that prompt is the PostgreSQL client, not this
command.

```bash
createdb -h localhost -p 5432 -U investment_ai investment_ai_restore
```

Put the target URL in `.env` (that file is not committed) or export
it for one command:

```bash
# .env
RESTORE_DATABASE_URL=postgresql://investment_ai:your-password@localhost:5432/investment_ai_restore
```

```bash
python -m scripts.postgres_backup restore \
  "$HOME/Library/Application Support/Investment-AI-Companion/backups/investment-ai-investment_ai-20261203T092500Z.dump"
```

The environment variable wins over the same name in `.env`.
`--target-url` wins over both.

A successful run prints `Restored into database investment_ai_restore.`
and exits 0. Objects are owned by the role in the target URL
(`--no-owner`), so a dump made by another role can load on this Mac.
The restore runs in one transaction. If it stops part way, the
target is left as it was before the command.

## Check the copy

The app keeps using `DATABASE_URL`. Compare the empty-database copy
with the live one before you treat the copy as good:

```bash
psql -h localhost -p 5432 -U investment_ai -d investment_ai_restore -c '\dt'
psql -h localhost -p 5432 -U investment_ai -d investment_ai_restore \
  -c 'SELECT count(*) FROM companies;'
```

Use the role from your target URL in place of `investment_ai`.
`psql` may ask for the password, as `createdb` did. These commands
do not put the URL or the password on the command line.

Run the same `SELECT` against the live database and compare the
counts you care about (companies, prices, notes). When you want the
restored copy to be the one the app opens, stop the app and change
`DATABASE_URL` yourself. This command will not do that step.

## What the command refuses

Exit 2 means the command refused the request before `pg_dump` or
`pg_restore` ran; the list below and the exit-status table name
each case. Exit 1 means something failed. Most often that is the
tool: it was missing or it failed. Exit 1 is also returned before
any tool runs when the dump directory or the dump file cannot be
created, or when the restore target cannot be opened for the
emptiness check. The printed message says which one. A partial
dump file from a failed `pg_dump` is removed.

- Restore into the database named by `DATABASE_URL` is refused,
  including when the two URLs differ only by role, by letter case,
  or by which loopback name they use (`localhost`, `127.0.0.1`,
  `::1`, or a Unix socket). The same database name and port are
  also refused when one URL is local and the other uses a different
  address, because that address can still be this Mac. Two
  non-local hosts are not treated as one server. A different port
  is a different server.
- A target that already has tables, views, or sequences is refused
  unless you pass `--allow-non-empty`. That flag does not drop
  what is already there, and it still refuses the live database.
  `pg_restore` will stop if an object name is already taken.
- A file that does not start with the custom-format header `PGDMP`
  is refused.
- `sqlite` URLs are refused. Query parameters other than
  `sslmode`, `sslrootcert`, `sslcert`, `sslkey`, `sslcrl`,
  `connect_timeout`, `gssencmode`, `channel_binding`, and
  `target_session_attrs` are refused, so `host`, `dbname`,
  `hostaddr`, `service`, and similar cannot select another
  database or server. A parameter given twice is refused. A
  parameter with an empty value is ignored, as the app ignores it.
- A database name with `=`, `#`, or a space, or one that starts with
  `postgresql:`, is refused. `pg_dump` and `pg_restore` would read
  such a name as connection settings that override the host and
  port, so the live-database check could look at one database while
  the tool opened another.

## Retention

The command never deletes a dump.

- Run a backup before `alembic upgrade head`.
- Keep the newest 7 dump files.
- Also keep one dump from the first backup of each month, for
  three months.
- Delete older files in Finder, after you have checked that a
  newer dump restores.

Once a month, restore the newest dump into a new empty database
and run the checks above. That is the habit that shows the file
is still a real copy.

## Exit status

| Exit | Meaning |
| --- | --- |
| 0 | The dump was written, or the restore finished. |
| 1 | Something failed. `pg_dump` or `pg_restore` failed, was not on `PATH`, or `pg_dump` did not write a dump. Before any tool ran: the dump directory or dump file could not be created, or the restore target could not be opened for the emptiness check. |
| 2 | The command refused the request before any tool ran: usage error, `DATABASE_URL` or the restore target not set, a URL it will not use, the live database as the target, a non-empty target, a dump file that is missing, unreadable, or not custom format, a path inside the repository, or an existing dump file. |
