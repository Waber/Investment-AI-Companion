"""add instrument type and ISIN on companies

Revision ID: 0001
Revises:
Create Date: 2026-10-20

Existing rows become STOCK. The ISIN column is null until a caller
sets one.

An empty database has no ``companies`` table. This revision creates
that table with its own ``instrument_type`` and ``isin`` columns, and
``financial_metrics`` in the shape it had before ``source``. The
CHECK is a named, column-level constraint inside ``CREATE TABLE``, so
SQLite stores and reflects ``ck_companies_instrument_type`` as the
models declare it, and a batch rebuild keeps it. A table-level CHECK
would stop SQLite's ``DROP COLUMN`` in the downgrade. Later
revisions add the columns and tables that arrived after this one.
``revision`` and ``down_revision`` stay as they were, so a revision
that revises the current head still applies on top of this chain.

A database that already has ``companies`` takes the ALTER below. That
is the path an older ``create_all`` database uses. ``companies`` is
not built again. ``financial_metrics`` is created only when it is
missing; an existing one is left for revision ``0009`` to extend.

SQLite cannot ADD CONSTRAINT, and rebuilding the table would drop
``companies`` while ``financial_metrics`` still points at it. On that
path the CHECK is therefore part of the ADD COLUMN on SQLite, which
leaves it unnamed, and a named constraint on PostgreSQL. Neither path
copies the table.

Downgrade removes the columns this revision added. It does not drop
``companies`` or ``financial_metrics``: a database that already had
those tables before ``0001`` must keep them.
"""

import sqlalchemy as sa

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

_TYPE_CHECK = "instrument_type IN ('STOCK', 'ETF', 'ETC')"


def _table_exists(bind, table):
    """True when ``table`` is already in the current schema.

    SQLite reads ``sqlite_master``. PostgreSQL reads
    ``information_schema`` for the current schema, so a test schema
    does not see another schema's table.
    """
    if bind.dialect.name == "sqlite":
        row = bind.execute(
            sa.text(
                "SELECT 1 FROM sqlite_master "
                "WHERE type = 'table' AND name = :table"
            ),
            {"table": table},
        ).scalar()
        return row is not None
    row = bind.execute(
        sa.text(
            "SELECT 1 FROM information_schema.tables "
            "WHERE table_schema = current_schema() "
            "AND table_name = :table"
        ),
        {"table": table},
    ).scalar()
    return row is not None


def _create_companies_at_this_revision() -> None:
    """The ``companies`` columns that revisions after this one do not add.

    ``is_synthetic``
    and ``source`` are revision ``0009``. The ticker indexes are
    revisions ``0003`` and ``0007``. ``ix_companies_id`` and
    ``ix_companies_name`` are not created by a later revision, so they
    are created here.
    """
    op.create_table(
        "companies",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("ticker", sa.String(length=20), nullable=False),
        sa.Column("sector", sa.String(length=100), nullable=True),
        sa.Column("industry", sa.String(length=100), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("website", sa.String(length=500), nullable=True),
        sa.Column("country", sa.String(length=100), nullable=True),
        sa.Column("exchange", sa.String(length=50), nullable=True),
        sa.Column("currency", sa.String(length=3), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column(
            "last_data_update", sa.DateTime(timezone=True), nullable=True
        ),
        sa.Column(
            "instrument_type",
            sa.String(length=8),
            sa.CheckConstraint(
                _TYPE_CHECK, name="ck_companies_instrument_type"
            ),
            nullable=False,
            server_default=sa.text("'STOCK'"),
        ),
        sa.Column("isin", sa.String(length=12), nullable=True),
    )
    op.create_index("ix_companies_id", "companies", ["id"])
    op.create_index("ix_companies_name", "companies", ["name"])
    _create_isin_index()


def _create_financial_metrics_before_source() -> None:
    """``financial_metrics`` without the ``source`` column from ``0009``.

    The foreign key has no ON DELETE. The application deletes metric
    rows in the session. The unique key is one row per company, period
    end, and period type.
    """
    op.create_table(
        "financial_metrics",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column(
            "company_id",
            sa.Integer(),
            sa.ForeignKey("companies.id"),
            nullable=False,
        ),
        sa.Column("period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("period_type", sa.String(length=20), nullable=False),
        sa.Column("revenue", sa.Float(), nullable=True),
        sa.Column("net_income", sa.Float(), nullable=True),
        sa.Column("total_assets", sa.Float(), nullable=True),
        sa.Column("total_liabilities", sa.Float(), nullable=True),
        sa.Column("total_equity", sa.Float(), nullable=True),
        sa.Column("roe", sa.Float(), nullable=True),
        sa.Column("roa", sa.Float(), nullable=True),
        sa.Column("gross_margin", sa.Float(), nullable=True),
        sa.Column("net_margin", sa.Float(), nullable=True),
        sa.Column("current_ratio", sa.Float(), nullable=True),
        sa.Column("quick_ratio", sa.Float(), nullable=True),
        sa.Column("debt_to_equity", sa.Float(), nullable=True),
        sa.Column("debt_to_assets", sa.Float(), nullable=True),
        sa.Column("asset_turnover", sa.Float(), nullable=True),
        sa.Column("inventory_turnover", sa.Float(), nullable=True),
        sa.Column("revenue_growth", sa.Float(), nullable=True),
        sa.Column("net_income_growth", sa.Float(), nullable=True),
        sa.Column("pe_ratio", sa.Float(), nullable=True),
        sa.Column("pb_ratio", sa.Float(), nullable=True),
        sa.Column("ev_ebitda", sa.Float(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "company_id",
            "period_end",
            "period_type",
            name="uq_metrics_company_period",
        ),
    )
    op.create_index("ix_financial_metrics_id", "financial_metrics", ["id"])
    op.create_index(
        "ix_financial_metrics_company_id",
        "financial_metrics",
        ["company_id"],
    )


def _create_isin_index() -> None:
    op.create_index(
        "uq_companies_isin",
        "companies",
        ["isin"],
        unique=True,
    )


def upgrade() -> None:
    bind = op.get_bind()
    built_companies = not _table_exists(bind, "companies")
    if built_companies:
        _create_companies_at_this_revision()
    if not _table_exists(bind, "financial_metrics"):
        _create_financial_metrics_before_source()
    if not built_companies:
        _add_columns_to_existing_companies(bind)


def _add_columns_to_existing_companies(bind) -> None:
    if bind.dialect.name == "sqlite":
        op.execute(
            "ALTER TABLE companies ADD COLUMN instrument_type "
            "VARCHAR(8) NOT NULL DEFAULT 'STOCK' "
            "CHECK (" + _TYPE_CHECK + ")"
        )
    else:
        op.add_column(
            "companies",
            sa.Column(
                "instrument_type",
                sa.String(length=8),
                nullable=False,
                server_default=sa.text("'STOCK'"),
            ),
        )
        op.create_check_constraint(
            "ck_companies_instrument_type",
            "companies",
            _TYPE_CHECK,
        )
    op.add_column(
        "companies",
        sa.Column("isin", sa.String(length=12), nullable=True),
    )
    _create_isin_index()


def downgrade() -> None:
    op.drop_index("uq_companies_isin", table_name="companies")
    op.drop_column("companies", "isin")
    if op.get_bind().dialect.name != "sqlite":
        op.drop_constraint(
            "ck_companies_instrument_type",
            "companies",
            type_="check",
        )
    op.drop_column("companies", "instrument_type")
