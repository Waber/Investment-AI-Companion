"""Adoption compares what autogenerate alone does not.

``--adopt-existing`` stamps head only when the live schema matches the
models. Alembic's default comparison skips CHECK constraints and
server defaults, and SQLite cannot reflect ``uq_companies_ticker``.
Each test builds a ``create_all`` file that differs in one of those
places and expects adoption to refuse it with the file unchanged.
"""

import hashlib
import warnings

import pytest
from sqlalchemy import CheckConstraint, MetaData, inspect, text
from sqlalchemy.exc import SAWarning
from sqlalchemy.schema import CreateTable

from app.core.database import Base, create_db_engine
from app.core.init_db import init_db
from app.core.migrations import (
    COMMENT_MESSAGE,
    TRIGGER_OR_VIEW_MESSAGE,
    SchemaMismatchError,
    _generates_ids,
    _has_sql_comment,
    _owned_sequence,
    prepare_database,
)
from tests.company_migration import script_head


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _copy_of_models():
    copy = MetaData()
    for table in Base.metadata.sorted_tables:
        table.to_metadata(copy)
    return copy


def _check(table, name):
    return next(
        constraint
        for constraint in table.constraints
        if isinstance(constraint, CheckConstraint) and constraint.name == name
    )


def _build(path, metadata):
    engine = create_db_engine(f"sqlite:///{path}")
    metadata.create_all(bind=engine)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO companies (name, ticker, source) "
                "VALUES ('Kept', 'KEEP', 'manual')"
            )
        )
    engine.dispose()


def _assert_refused_and_unchanged(path):
    before = _digest(path)
    engine = create_db_engine(f"sqlite:///{path}")
    with pytest.raises(SchemaMismatchError) as error:
        init_db(bind=engine, adopt_existing=True)
    with engine.connect() as connection:
        assert "alembic_version" not in inspect(connection).get_table_names()
    engine.dispose()
    assert _digest(path) == before
    return str(error.value)


def test_adoption_refuses_a_database_missing_a_check_constraint(tmp_path):
    copy = _copy_of_models()
    companies = copy.tables["companies"]
    companies.constraints.discard(
        _check(companies, "ck_companies_instrument_type")
    )
    path = tmp_path / "no_check.db"
    _build(path, copy)

    message = _assert_refused_and_unchanged(path)

    assert "CHECK constraints" in message
    assert "Do not run `alembic stamp head` by hand" in message


def test_adoption_refuses_a_check_constraint_with_other_sql(tmp_path):
    copy = _copy_of_models()
    companies = copy.tables["companies"]
    companies.constraints.discard(
        _check(companies, "ck_companies_instrument_type")
    )
    companies.append_constraint(
        CheckConstraint(
            "instrument_type IN ('STOCK', 'ETF')",
            name="ck_companies_instrument_type",
        )
    )
    path = tmp_path / "narrow_check.db"
    _build(path, copy)

    _assert_refused_and_unchanged(path)


@pytest.mark.parametrize(
    "sql",
    [
        "instrument_type IN ('stock', 'etf', 'etc')",
        "instrument_type IN ('ST OCK', 'ETF', 'ETC')",
    ],
    ids=["lowercase_literal", "space_inside_literal"],
)
def test_adoption_refuses_a_check_that_differs_inside_a_literal(tmp_path, sql):
    """Case and whitespace are folded outside quoted literals only.

    Either CHECK rejects ``'STOCK'``, so the file has no company row.
    """
    copy = _copy_of_models()
    companies = copy.tables["companies"]
    companies.constraints.discard(
        _check(companies, "ck_companies_instrument_type")
    )
    companies.append_constraint(
        CheckConstraint(sql, name="ck_companies_instrument_type")
    )
    path = tmp_path / "literal_check.db"
    engine = create_db_engine(f"sqlite:///{path}")
    copy.create_all(bind=engine)
    engine.dispose()

    _assert_refused_and_unchanged(path)


def test_adoption_refuses_an_extra_check_constraint(tmp_path):
    copy = _copy_of_models()
    copy.tables["companies"].append_constraint(
        CheckConstraint("length(ticker) > 1", name="ck_companies_extra")
    )
    path = tmp_path / "extra_check.db"
    _build(path, copy)

    _assert_refused_and_unchanged(path)


def test_adoption_refuses_a_database_missing_a_server_default(tmp_path):
    copy = _copy_of_models()
    copy.tables["companies"].c.source.server_default = None
    path = tmp_path / "no_default.db"
    _build(path, copy)

    _assert_refused_and_unchanged(path)


@pytest.mark.parametrize(
    "replacement",
    [
        None,
        "CREATE UNIQUE INDEX uq_companies_ticker ON companies (ticker)",
        "CREATE INDEX uq_companies_ticker ON companies (upper(ticker))",
        "CREATE UNIQUE INDEX uq_companies_ticker "
        "ON companies (upper(ticker), id)",
        "CREATE UNIQUE INDEX uq_companies_ticker "
        "ON companies (upper(ticker)) WHERE is_active",
        "CREATE UNIQUE INDEX uq_companies_ticker "
        "ON companies (upper(ticker) COLLATE NOCASE)",
    ],
    ids=[
        "missing",
        "raw_column",
        "not_unique",
        "composite",
        "partial",
        "collated",
    ],
)
def test_adoption_refuses_a_wrong_upper_ticker_index(tmp_path, replacement):
    path = tmp_path / "index.db"
    _build(path, Base.metadata)
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text("DROP INDEX uq_companies_ticker"))
        if replacement:
            connection.execute(text(replacement))
    engine.dispose()

    _assert_refused_and_unchanged(path)


def test_adoption_accepts_the_upper_ticker_index_in_other_spacing(tmp_path):
    path = tmp_path / "spacing.db"
    _build(path, Base.metadata)
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text("DROP INDEX uq_companies_ticker"))
        connection.execute(
            text(
                "create unique index uq_companies_ticker "
                "on companies ( UPPER( ticker ) )"
            )
        )

    init_db(bind=engine, adopt_existing=True)

    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
    engine.dispose()
    assert version == script_head()


def test_adoption_of_a_matching_database_raises_no_reflection_warning(
    tmp_path,
):
    engine = create_db_engine(f"sqlite:///{tmp_path / 'quiet.db'}")
    Base.metadata.create_all(bind=engine)
    with warnings.catch_warnings():
        warnings.simplefilter("error", SAWarning)
        warnings.simplefilter("error", UserWarning)
        init_db(bind=engine, adopt_existing=True)
    engine.dispose()


def test_adoption_accepts_a_check_that_differs_only_outside_literals(
    tmp_path,
):
    """Keyword case and spacing outside the quotes are not a difference."""
    copy = _copy_of_models()
    companies = copy.tables["companies"]
    companies.constraints.discard(
        _check(companies, "ck_companies_instrument_type")
    )
    companies.append_constraint(
        CheckConstraint(
            "instrument_type  in ('STOCK','ETF','ETC')",
            name="ck_companies_instrument_type",
        )
    )
    path = tmp_path / "spaced_check.db"
    _build(path, copy)
    engine = create_db_engine(f"sqlite:///{path}")

    init_db(bind=engine, adopt_existing=True)

    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
        kept = connection.execute(
            text("SELECT ticker FROM companies WHERE ticker = 'KEEP'")
        ).scalar()
    engine.dispose()
    assert version == script_head()
    assert kept == "KEEP"


_REAL_CHECK = (
    "CONSTRAINT ck_companies_instrument_type "
    "CHECK (instrument_type IN ('STOCK', 'ETF', 'ETC'))"
)


def _build_with_companies_sql(path, edit):
    """A ``create_all`` file whose ``companies`` SQL went through ``edit``.

    ``companies`` is created from the edited text first. ``create_all``
    then skips it and builds the other tables, and the model's
    ``companies`` indexes are created by hand.
    """
    engine = create_db_engine(f"sqlite:///{path}")
    companies = Base.metadata.tables["companies"]
    sql = str(CreateTable(companies).compile(dialect=engine.dialect))
    edited = edit(sql)
    assert edited != sql
    with engine.begin() as connection:
        connection.execute(text(edited))
        for index in companies.indexes:
            index.create(connection)
    Base.metadata.create_all(bind=engine)
    engine.dispose()


def test_adoption_refuses_a_check_that_exists_only_in_a_comment(tmp_path):
    """SQLAlchemy reads a CHECK out of a ``--`` comment as a live one.

    The table has no CHECK. Without the comment refusal, adoption
    would see ``ck_companies_instrument_type`` and stamp head.
    """
    path = tmp_path / "commented_check.db"
    _build_with_companies_sql(
        path,
        lambda sql: sql.replace(
            ", \n\t" + _REAL_CHECK, "\n\t-- , " + _REAL_CHECK + "\n"
        ),
    )

    message = _assert_refused_and_unchanged(path)

    assert message == COMMENT_MESSAGE


def test_adoption_refuses_a_block_comment_in_an_index(tmp_path):
    path = tmp_path / "commented_index.db"
    _build(path, Base.metadata)
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text("DROP INDEX uq_companies_ticker"))
        connection.execute(
            text(
                "CREATE INDEX uq_companies_ticker ON companies "
                "(ticker /* unique upper(ticker) */)"
            )
        )
    engine.dispose()

    message = _assert_refused_and_unchanged(path)

    assert message == COMMENT_MESSAGE


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        ("CREATE TABLE t (a TEXT) -- note", True),
        ("CREATE TABLE t (a TEXT /* note */)", True),
        ("CREATE TABLE t (a TEXT DEFAULT '--')", False),
        ("CREATE TABLE t (a TEXT DEFAULT '/* x */')", False),
        ('CREATE TABLE "t--x" (a TEXT)', False),
        ("CREATE TABLE t (a TEXT DEFAULT 'it''s') -- note", True),
        ("CREATE TABLE t (a INTEGER CHECK (a - -1 > 0))", False),
    ],
    ids=[
        "line_comment",
        "block_comment",
        "dashes_in_literal",
        "block_in_literal",
        "dashes_in_identifier",
        "escaped_quote_then_comment",
        "minus_minus_with_space",
    ],
)
def test_comment_detection_skips_quoted_text(sql, expected):
    assert _has_sql_comment(sql) is expected


@pytest.mark.parametrize(
    "statement",
    [
        "CREATE TRIGGER keep_name BEFORE UPDATE ON companies "
        "BEGIN SELECT RAISE(ABORT, 'no'); END",
        "CREATE TRIGGER copy_note AFTER INSERT ON audit_log "
        "BEGIN UPDATE companies SET name = name; END",
        "CREATE VIEW active_companies AS "
        'SELECT id FROM "companies" WHERE is_active',
        "CREATE VIEW loud AS SELECT id FROM COMPANIES",
    ],
    ids=["trigger_on_table", "trigger_body", "view", "uppercase_view"],
)
def test_adoption_refuses_a_trigger_or_view_on_a_compared_table(
    tmp_path, statement
):
    path = tmp_path / "trigger.db"
    _build(path, Base.metadata)
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE audit_log (id INTEGER)"))
        connection.execute(text(statement))
    engine.dispose()

    assert _assert_refused_and_unchanged(path) == TRIGGER_OR_VIEW_MESSAGE


@pytest.mark.parametrize(
    "statement",
    [
        "CREATE VIEW one AS SELECT 1 AS value",
        "CREATE VIEW companies_summary AS SELECT 1 AS value",
    ],
    ids=["no_table", "longer_word"],
)
def test_adoption_accepts_a_view_that_uses_no_compared_table(
    tmp_path, statement
):
    path = tmp_path / "view.db"
    _build(path, Base.metadata)
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text(statement))

    init_db(bind=engine, adopt_existing=True)

    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
    engine.dispose()
    assert version == script_head()


def _watchlist_with_key(path, key):
    _build(path, Base.metadata)
    engine = create_db_engine(f"sqlite:///{path}")
    watchlist = Base.metadata.tables["watchlist_items"]
    sql = str(CreateTable(watchlist).compile(dialect=engine.dialect))
    edited = sql.replace("\tPRIMARY KEY (id), \n", key)
    assert edited != sql
    with engine.begin() as connection:
        connection.execute(text("DROP TABLE watchlist_items"))
        connection.execute(text(edited))
    engine.dispose()


def test_adoption_refuses_a_table_without_its_primary_key(tmp_path):
    path = tmp_path / "no_primary_key.db"
    _watchlist_with_key(path, "")

    message = _assert_refused_and_unchanged(path)

    assert "primary keys" in message


@pytest.mark.parametrize(
    "key",
    ["\tPRIMARY KEY (company_id), \n", "\tPRIMARY KEY (id, company_id), \n"],
    ids=["other_column", "composite"],
)
def test_adoption_refuses_a_primary_key_on_other_columns(tmp_path, key):
    path = tmp_path / "other_primary_key.db"
    _watchlist_with_key(path, key)

    _assert_refused_and_unchanged(path)


def test_a_view_refusal_leaves_no_transaction_on_a_caller_connection(
    tmp_path,
):
    path = tmp_path / "view_connection.db"
    _build(path, Base.metadata)
    engine = create_db_engine(f"sqlite:///{path}")
    with engine.begin() as connection:
        connection.execute(text("CREATE VIEW v AS SELECT id FROM companies"))

    with engine.connect() as connection:
        with pytest.raises(SchemaMismatchError):
            prepare_database(connection, adopt_existing=True)
        assert connection.in_transaction() is False
    engine.dispose()


_OWN = "nextval('t_id_seq'::regclass)"


@pytest.mark.parametrize(
    ("column", "sequence", "expected"),
    [
        ({"name": "id", "default": _OWN}, "t_id_seq", True),
        (
            {"name": "id", "default": None, "identity": {"start": 1}},
            "t_id_seq",
            True,
        ),
        ({"name": "id", "default": None}, "t_id_seq", False),
        ({"name": "id", "default": "0"}, "t_id_seq", False),
        ({"name": "other", "default": _OWN}, "t_id_seq", False),
        ({"name": "id", "default": _OWN}, "u_id_seq", False),
        ({"name": "id", "default": _OWN}, None, False),
        (
            {"name": "id", "default": "nextval('t_id_seq'::regclass) + 1"},
            "t_id_seq",
            False,
        ),
    ],
    ids=[
        "own_sequence",
        "identity",
        "no_default",
        "constant",
        "other_column",
        "another_tables_sequence",
        "no_owned_sequence",
        "expression",
    ],
)
def test_postgres_id_needs_its_own_sequence_or_identity(
    column, sequence, expected
):
    assert _generates_ids([column], "id", sequence) is expected


def _watchlist_edited(path, old, new):
    _build(path, Base.metadata)
    engine = create_db_engine(f"sqlite:///{path}")
    watchlist = Base.metadata.tables["watchlist_items"]
    sql = str(CreateTable(watchlist).compile(dialect=engine.dialect))
    edited = sql.replace(old, new)
    assert edited != sql
    with engine.begin() as connection:
        connection.execute(text("DROP TABLE watchlist_items"))
        connection.execute(text(edited))
    engine.dispose()


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("\tid INTEGER NOT NULL, \n", "\tid INT NOT NULL, \n"),
        ("\tid INTEGER NOT NULL, \n", "\tid BIGINT NOT NULL, \n"),
        (")\n\n", ") WITHOUT ROWID\n\n"),
    ],
    ids=["int", "bigint", "without_rowid"],
)
def test_adoption_refuses_an_id_that_is_not_the_rowid(tmp_path, old, new):
    path = tmp_path / "not_rowid.db"
    _watchlist_edited(path, old, new)

    _assert_refused_and_unchanged(path)


def test_adoption_accepts_a_lowercase_integer_id(tmp_path):
    path = tmp_path / "lowercase.db"
    _watchlist_edited(
        path, "\tid INTEGER NOT NULL, \n", "\tid integer NOT NULL, \n"
    )
    engine = create_db_engine(f"sqlite:///{path}")

    init_db(bind=engine, adopt_existing=True)

    with engine.connect() as connection:
        version = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar()
    engine.dispose()
    assert version == script_head()


class _Scalar:
    def __init__(self, value):
        self.value = value

    def scalar(self):
        return self.value


class _Connection:
    def __init__(self):
        self.calls = []

    def execute(self, statement, parameters):
        self.calls.append((str(statement), parameters))
        return _Scalar("watchlist_items_id_seq")


def test_owned_sequence_asks_postgres_for_the_columns_sequence():
    connection = _Connection()

    sequence = _owned_sequence(connection, "watchlist_items", "id")

    assert sequence == "watchlist_items_id_seq"
    assert connection.calls == [
        (
            "SELECT pg_get_serial_sequence(:table, :column)::regclass::text",
            {"table": "watchlist_items", "column": "id"},
        )
    ]
