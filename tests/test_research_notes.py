"""Notes and theses on SQLite.

PostgreSQL runs the same cases in
``tests/integration/test_postgres_research_notes.py``.
"""

import pytest
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from alembic.config import Config
from alembic.script import ScriptDirectory
from app.core.database import Base, create_db_engine
from app.models.database_models import CompanyDB, NoteDB, ThesisDB
from app.repositories.note_repository import NoteRepository
from app.repositories.thesis_repository import ThesisRepository
from tests.research_cases import ResearchBehavior


class TestResearchNotesSqlite(ResearchBehavior):
    """The shared cases, against an in-memory SQLite database."""


@pytest.fixture
def session():
    engine = create_db_engine(
        "sqlite+pysqlite:///:memory:",
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    db = sessionmaker(bind=engine, autoflush=False, autocommit=False)()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_revision_0005_follows_0004_and_the_head_is_0013():
    """0005 sits on the watchlist revision. 0013 is the only head.

    The price revision 0006 revises 0005, 0007 revises 0006, the
    thesis closing date 0008 revises 0007, provenance 0009 revises
    0008, fund attributes 0010 revises 0009, score weights 0011
    revises 0010, AUM decimals 0012 revises 0011, and statement
    amount decimals 0013 revises 0012, so
    ``upgrade head`` has one place to go.
    ``get_current_head`` is empty when two heads exist, and the
    length check fails first.
    """
    script = ScriptDirectory.from_config(Config("alembic.ini"))
    heads = script.get_heads()
    assert len(heads) == 1
    assert heads[0] == "0013"
    notes = script.get_revision("0005")
    assert notes.down_revision == "0004"
    prices = script.get_revision("0006")
    assert prices.down_revision == "0005"
    upper = script.get_revision("0007")
    assert upper.down_revision == "0006"
    closed_at = script.get_revision("0008")
    assert closed_at.down_revision == "0007"
    provenance = script.get_revision("0009")
    assert provenance.down_revision == "0008"
    funds = script.get_revision("0010")
    assert funds.down_revision == "0009"
    weights = script.get_revision("0011")
    assert weights.down_revision == "0010"
    aum = script.get_revision("0012")
    assert aum.down_revision == "0011"
    amounts = script.get_revision("0013")
    assert amounts.down_revision == "0012"


def test_sqlite_loads_a_stored_row_the_write_models_would_reject(session):
    """Read models do not re-run write validation.

    SQLite will store a NUL and a title longer than 200 characters.
    PostgreSQL would reject both at insert time, so this case stays
    on the SQLite suite. ``list_for_company`` and ``get`` must return
    the row. One bad body must not fail the whole list.
    """
    company = CompanyDB(name="Acme", ticker="RAW")
    session.add(company)
    session.commit()
    session.add(NoteDB(company_id=company.id, body="bad\x00body"))
    session.add(
        ThesisDB(
            company_id=company.id,
            title="t" * 201,
            body="bad\x00body",
            thesis_breakers="",
            status="active",
        )
    )
    session.commit()

    notes = NoteRepository(session)
    listed_notes = notes.list_for_company(company.id)
    assert len(listed_notes) == 1
    assert listed_notes[0].body == "bad\x00body"
    assert notes.get(company.id, listed_notes[0].id).body == "bad\x00body"

    theses = ThesisRepository(session)
    listed = theses.list_for_company(company.id)
    assert len(listed) == 1
    assert listed[0].title == "t" * 201
    assert listed[0].body == "bad\x00body"
    loaded = theses.get(company.id, listed[0].id)
    assert loaded.title == "t" * 201
    assert loaded.body == "bad\x00body"


def test_sqlite_session_enforces_foreign_keys(session):
    from sqlalchemy import text

    assert session.execute(text("PRAGMA foreign_keys")).scalar() == 1
