from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import inspect
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.core.database import engine
from app.core.migrations import prepare_database
from app.models.database_models import (
    RECORD_SOURCE_DEMO,
    CompanyDB,
    FinancialMetricsDB,
)

# These two arrived in revision 0001. An empty database gets them from
# that revision, and an unversioned one stops before this check. The
# check stops a database that was stamped past 0001 without them.
_COMPANY_COLUMNS = ("instrument_type", "isin")


def _column_names(bind, table: str) -> set[str] | None:
    opened_here = isinstance(bind, Connection) and not bind.in_transaction()
    try:
        inspector = inspect(bind)
        if table not in inspector.get_table_names():
            return None
        return {column["name"] for column in inspector.get_columns(table)}
    finally:
        if opened_here and bind.in_transaction():
            bind.rollback()


class CompanySchemaError(RuntimeError):
    """``companies`` exists and is missing columns this process needs."""


def require_company_instrument_columns(db_engine) -> None:
    """Stop startup when an older ``companies`` table is still in use.

    A missing table is not an error here: ``prepare_database`` has
    already built it, or the database has not reached this check.
    A table that is present without ``instrument_type`` or ``isin``
    would otherwise start and fail on the first query.

    ``prepare_database`` runs first, so only a versioned database
    reaches this point: one stamped with ``0001`` or later while its
    ``companies`` still had the older shape. ``alembic upgrade head``
    cannot help, because Alembic counts ``0001`` as applied. The
    message says to stamp the revision the tables really have first;
    for a ``companies`` without these columns that is usually
    ``base``.
    """
    present = _column_names(db_engine, "companies")
    if present is None:
        return
    missing = [name for name in _COMPANY_COLUMNS if name not in present]
    if not missing:
        return
    raise CompanySchemaError(
        "companies is missing "
        + " and ".join(missing)
        + ". This database was stamped with revision 0001 or a later "
        "one while companies did not have these columns, so `alembic "
        "upgrade head` skips revision 0001 and does not add them. Take "
        "a backup, then stamp the database with the revision its tables "
        "really have: `alembic stamp base` when no revision was ever "
        "applied to them. Then run `python setup_database.py`, which "
        "runs `alembic upgrade head`. Adding the columns "
        "by hand skips the ck_companies_instrument_type CHECK and the "
        "uq_companies_isin unique index. Do not stamp it with "
        "`alembic stamp head`."
    )


class ThesisSchemaError(RuntimeError):
    """``theses`` exists and is missing ``closed_at`` from revision 0008."""


def require_thesis_closed_at_column(db_engine) -> None:
    """Stop startup when a ``theses`` table from before 0008 is in use.

    A missing table is not an error here. A table that is present
    without ``closed_at`` would otherwise start and fail on the
    first thesis query.

    ``prepare_database`` runs first, so only a versioned database at
    head reaches this point: one stamped with ``0008`` or later while
    ``theses`` still had the older shape. As for ``companies``, the
    message says to stamp the revision the tables really have, which
    for a ``theses`` without ``closed_at`` is usually ``0007``.
    """
    present = _column_names(db_engine, "theses")
    if present is None or "closed_at" in present:
        return
    raise ThesisSchemaError(
        "theses is missing closed_at. This database was stamped with "
        "revision 0008 or a later one while theses did not have this "
        "column, so `alembic upgrade head` skips revision 0008 and does "
        "not add it. Take a backup, then stamp the database with the "
        "revision its tables really have: `alembic stamp 0007` when the "
        "tables are as revision 0007 left them. Then run `python "
        "setup_database.py`, which runs `alembic upgrade head`. Adding "
        "the column by hand skips the closed_at value revision 0008 "
        "copies into closed theses. Do not stamp it with `alembic stamp "
        "head`."
    )


def init_db(
    bind=None, *, adopt_existing=False, upgrade_versioned=False, report=None
):
    """Build the schema with Alembic, then refuse an old table.

    No arguments uses the application engine. Pass an engine or a
    connection to migrate that database instead. ``adopt_existing``
    records an unversioned database whose tables already match the
    models. It does not migrate a database that does not match, and
    it does not build an empty one or upgrade a versioned one.

    The default builds an empty database and stops on a database
    behind head with ``DatabaseNotAtHeadError``. Lifespan and
    ``python -m app.core.init_db`` use it. ``setup_database.py``
    passes ``upgrade_versioned=True`` and upgrades a versioned
    database. A failure here propagates and the application does not
    start serving. ``report`` is passed on to ``prepare_database``
    for its progress lines.
    """
    target = engine if bind is None else bind
    prepare_database(
        target,
        adopt_existing=adopt_existing,
        upgrade_versioned=upgrade_versioned,
        report=report,
    )
    require_company_instrument_columns(target)
    require_thesis_closed_at_column(target)
    print("Database schema is at the Alembic head.")


def seed_sample_data(db: Session) -> bool:
    """
    Add sample data to the database for testing purposes.
    This is optional and only used during development.

    Returns True when the sample rows were committed and False when
    the database already had a company. The caller prints the success
    line. A print that fails after the commit must not look like a
    failed seed, so nothing is printed here once the rows are stored.
    """
    # Check if we already have data
    if db.query(CompanyDB).first():
        print("Database already contains data, skipping seed.")
        return False

    print("Seeding database with sample data...")

    # One transaction for every sample row. A failure rolls back the
    # companies too, so setup_database.py can truthfully say that no
    # sample rows were written.
    try:
        _add_sample_rows(db)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return True


def _add_sample_rows(db: Session) -> None:
    sample_companies = [
        CompanyDB(
            name="Apple Inc.",
            ticker="AAPL",
            sector="Technology",
            industry="Consumer Electronics",
            description=(
                "Apple Inc. designs, manufactures, and markets smartphones, "
                "personal computers, tablets, wearables, and accessories "
                "worldwide."
            ),
            website="https://www.apple.com",
            country="USA",
            exchange="NASDAQ",
            currency="USD",
            is_synthetic=True,
            source=RECORD_SOURCE_DEMO,
        ),
        CompanyDB(
            name="Microsoft Corporation",
            ticker="MSFT",
            sector="Technology",
            industry="Software",
            description=(
                "Microsoft Corporation develops, licenses, and supports "
                "software, services, devices, and solutions worldwide."
            ),
            website="https://www.microsoft.com",
            country="USA",
            exchange="NASDAQ",
            currency="USD",
            is_synthetic=True,
            source=RECORD_SOURCE_DEMO,
        ),
        CompanyDB(
            name="Tesla, Inc.",
            ticker="TSLA",
            sector="Consumer Discretionary",
            industry="Automobiles",
            description=(
                "Tesla, Inc. designs, develops, manufactures, leases, and "
                "sells electric vehicles, and energy generation and storage "
                "systems."
            ),
            website="https://www.tesla.com",
            country="USA",
            exchange="NASDAQ",
            currency="USD",
            is_synthetic=True,
            source=RECORD_SOURCE_DEMO,
        ),
    ]

    # Add companies to database
    for company in sample_companies:
        db.add(company)

    # flush, not commit: it assigns the IDs inside the same transaction.
    db.flush()

    # Create sample financial metrics for Apple
    apple = db.query(CompanyDB).filter(CompanyDB.ticker == "AAPL").first()
    if apple:
        sample_metrics = [
            FinancialMetricsDB(
                company_id=apple.id,
                period_end=datetime(2023, 12, 31, tzinfo=timezone.utc),
                period_type="annual",
                revenue=Decimal("383285000000"),  # $383.285 billion
                net_income=Decimal("96995000000"),  # $96.995 billion
                total_assets=Decimal("352755000000"),
                total_equity=Decimal("62146000000"),
                roe=15.6,  # 15.6%
                roa=27.5,  # 27.5%
                gross_margin=44.1,
                net_margin=25.3,
                pe_ratio=31.2,
                source=RECORD_SOURCE_DEMO,
            ),
            FinancialMetricsDB(
                company_id=apple.id,
                period_end=datetime(2022, 12, 31, tzinfo=timezone.utc),
                period_type="annual",
                revenue=Decimal("394328000000"),  # $394.328 billion
                net_income=Decimal("96995000000"),  # $96.995 billion
                total_assets=Decimal("346747000000"),
                total_equity=Decimal("50672000000"),
                roe=19.1,  # 19.1%
                roa=28.0,  # 28.0%
                gross_margin=43.3,
                net_margin=24.6,
                pe_ratio=25.8,
                source=RECORD_SOURCE_DEMO,
            ),
        ]

        for metrics in sample_metrics:
            db.add(metrics)


if __name__ == "__main__":
    # This allows us to run this script directly to initialize the database
    init_db()
    print("Database initialization complete!")
