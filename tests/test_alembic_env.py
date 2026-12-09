"""Alembic uses the caller's connection and can render UTCDateTime."""

from pathlib import Path

from sqlalchemy import text

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from app.core.config import settings
from app.core.database import create_db_engine
from tests.company_migration import (
    LEGACY_COMPANIES,
    LEGACY_METRICS,
    upgrade_head,
    without_unreflectable_ticker_index,
)

ROOT = Path(__file__).resolve().parents[1]


def test_alembic_script_has_one_head():
    """One head: 0013 revises 0012.

    0013 stores the statement amounts as decimals. 0012 stores AUM
    as a decimal. 0011 is the weight-set table.
    0010 is the ETF and ETC attribute table. 0009 is the company
    and metric provenance columns. 0008 is the thesis closing date,
    0007 is the upper(ticker) index, 0006 is the price columns,
    0005 is notes and theses, 0004 is the watchlist, and 0003 is
    the unique ticker index. A second head would fork upgrades.
    """
    config = Config(str(ROOT / "alembic.ini"))
    script = ScriptDirectory.from_config(config)
    assert script.get_heads() == ["0013"]
    assert script.get_revision("0013").down_revision == "0012"
    assert script.get_revision("0012").down_revision == "0011"
    assert script.get_revision("0011").down_revision == "0010"
    assert script.get_revision("0010").down_revision == "0009"
    assert script.get_revision("0009").down_revision == "0008"
    assert script.get_revision("0008").down_revision == "0007"


def test_version_num_format_is_a_literal_percent():
    """A single percent in alembic.ini is ConfigParser interpolation.

    ``%%04d`` is the literal ``%04d`` Alembic uses for a new revision
    id. A single ``%`` raises ``InterpolationSyntaxError`` on every
    alembic command.
    """
    config = Config(str(ROOT / "alembic.ini"))
    assert config.get_main_option("version_num_format") == "%04d"


def test_supplied_connection_does_not_open_the_settings_url(
    tmp_path, monkeypatch
):
    """A closed port would fail the upgrade if settings were read."""
    monkeypatch.setattr(
        settings,
        "DATABASE_URL",
        "postgresql://postgres:postgres@127.0.0.1:1/not_used",
    )
    engine = create_db_engine(f"sqlite:///{tmp_path / 'linked.db'}")
    with engine.begin() as connection:
        connection.execute(text(LEGACY_COMPANIES))
        connection.execute(text(LEGACY_METRICS))
    with engine.connect() as connection:
        upgrade_head(connection)
        stored = connection.execute(
            text("SELECT instrument_type FROM companies")
        ).fetchall()
    assert stored == []
    engine.dispose()


def test_autogenerate_imports_utc_datetime(tmp_path):
    """An empty database makes autogenerate render the timestamp columns.

    The generated upgrade must import UTCDateTime. The fully qualified
    ``app.core.utc_datetime.UTCDateTime`` form raises NameError because
    the name ``app`` does not exist in that file.
    """
    engine = create_db_engine(f"sqlite:///{tmp_path / 'empty.db'}")
    config = Config(str(ROOT / "alembic.ini"))
    written = None
    try:
        with engine.connect() as connection:
            config.attributes["connection"] = connection
            # Stamp without creating tables. Autogenerate then renders
            # the model, including UTCDateTime, against an empty file.
            command.stamp(config, "head")
            with without_unreflectable_ticker_index():
                script = command.revision(
                    config,
                    message="render check",
                    autogenerate=True,
                    rev_id="9998",
                )
        written = Path(script.path)
        source = written.read_text()
    finally:
        if written is not None and written.exists():
            written.unlink()
        engine.dispose()

    assert "from app.core.utc_datetime import UTCDateTime" in source
    assert "UTCDateTime(timezone=True)" in source
    assert "app.core.utc_datetime.UTCDateTime" not in source
    # PriceAmount is not imported in a migration. The column is the
    # numeric type Alembic already knows how to render.
    assert "sa.Numeric(20, 8)" in source
    assert "sa.Numeric(24, 8)" in source
    assert "sa.Numeric(28, 8)" in source
    assert "PriceAmount" not in source
    assert "AumAmount" not in source
    assert "StatementAmount" not in source


def test_the_handoff_names_the_current_head():
    script = ScriptDirectory.from_config(Config(str(ROOT / "alembic.ini")))
    head = script.get_revision(script.get_heads()[0])
    handoff = " ".join((ROOT / "docs" / "HANDOFF.md").read_text().split())

    assert f"`0001` to `{head.revision}` in one chain" in handoff
    assert f"(`{Path(head.path).name}` is the head)" in handoff
