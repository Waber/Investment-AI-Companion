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

from app.core.database import Base, create_db_engine
from app.core.init_db import init_db
from app.core.migrations import SchemaMismatchError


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
    ],
    ids=["missing", "raw_column", "not_unique"],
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
