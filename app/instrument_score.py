"""Load the stored figures a score needs.

The arithmetic lives in ``app.scoring``. This module reads rows that
are already in the database and, in ``compute_score``, hands them to
``score_instrument``. It does not call a market-data provider and it
does not fill a missing figure with zero.

A synthetic instrument stays synthetic after a person edits one of
its rows. The edit sets that row's source to ``manual``, so for a
synthetic company, and for a synthetic fund-attribute row, every
figure is reported with the source ``demo``. That is the one label
``/ui`` shows for synthetic data. A metric row has no synthetic
column of its own, so the company's flag decides. The score as a
whole is synthetic when the company or its fund-attribute row is.
"""

import math
from dataclasses import dataclass
from datetime import date, datetime, timezone

from app.core.utc_datetime import as_utc
from app.models.database_models import RECORD_SOURCE_DEMO, FinancialMetricsDB
from app.price_metrics import metrics_from_bars
from app.repositories.fund_attributes_repository import (
    FundAttributesRepository,
)
from app.repositories.price_bar_repository import PriceBarRepository
from app.repositories.score_weights_repository import ScoreWeightsRepository
from app.scoring import Figure, ScoreResult, figure_names, score_instrument

# When an annual row and another row end on the same instant, the
# annual row is the one the score uses. A later period still wins.
# The forms store ``period_type`` as typed, so it is compared after
# ``strip`` and ``casefold``, the way ``app/ui/view_models.py`` sorts
# annual and quarterly rows.
_PERIOD_RANK = {"annual": 2, "quarterly": 1}


def is_synthetic(company):
    """True only for a stored ``True``, the rule ``/ui`` uses."""
    return getattr(company, "is_synthetic", False) is True


def _shown_source(source, synthetic):
    """``demo`` for synthetic data. A figure with no source keeps None."""
    if synthetic and source is not None:
        return RECORD_SOURCE_DEMO
    return source


@dataclass(frozen=True)
class ScoreInputs:
    """The figures for one score, and whether any of them is synthetic."""

    figures: dict
    is_synthetic: bool


def load_score_inputs(db, company, price_metrics=None):
    """The ``ScoreInputs`` for this instrument's type.

    ``figures`` is ``{figure name: Figure}``. A stock reads the newest
    stored metric that actually has each ratio. An ETF or an ETC reads
    TER, AUM with its currency, and the price-derived volatility and
    maximum drawdown with the start of their window. A missing row is
    a missing figure, not a zero. ``is_synthetic`` is true when the
    company or its fund-attribute row is synthetic.

    ``price_metrics`` is the ``metrics_from_bars`` result of this
    company's default price series when the caller already has it
    (the ``/ui`` detail page computes it for its price block). None
    reads the bars here. Either way the figures are the same.
    """
    names = figure_names(company.instrument_type)
    synthetic = is_synthetic(company)
    if company.instrument_type == "STOCK":
        found = _stock_figures(db, company.id, synthetic)
    else:
        found, fund_row_synthetic = _fund_figures(
            db, company.id, synthetic, price_metrics
        )
        synthetic = synthetic or fund_row_synthetic
    figures = {
        name: found.get(name, Figure(None, None, None)) for name in names
    }
    return ScoreInputs(figures=figures, is_synthetic=synthetic)


@dataclass(frozen=True)
class ComputedScore:
    """One score and the weight set and day it was computed from.

    ``result`` is what ``score_instrument`` returned. ``version`` is
    the weight-set version that total used, and ``stored`` is False
    when that version is the built-in equal set. ``on_date`` is the
    day the caller asked for. ``is_synthetic`` follows the loaded
    figures: the company, or its fund-attribute row.
    """

    result: ScoreResult
    is_synthetic: bool
    version: int
    stored: bool
    on_date: date


def utc_today():
    """Today's date in UTC. ``compute_score`` uses this when no day is passed.

    The JSON route and the page share this one clock. A test that
    calls ``compute_score`` for one company passes ``on_date``. A test
    of an HTTP route replaces this function with the day it wants.
    """
    return datetime.now(timezone.utc).date()


def compute_score(db, company, *, on_date=None, price_metrics=None):
    """Load the weights and the stored figures, then score them.

    This is the shared call the JSON route and the ``/ui`` page both
    make. ``on_date`` None means ``utc_today``, so both callers share
    one clock. A test that scores one stored company passes the day.
    ``price_metrics`` is the page's ``metrics_from_bars`` result when
    the page already computed it. None reads the bars here, which is
    what the JSON route does. A stock never reads them: its figures
    come from stored ratios.

    A weight row that is not a weight set raises
    ``ScoreWeightsReadError``. The route answers 500. The page shows
    the instrument without numbers. This function does not catch it.
    """
    if on_date is None:
        on_date = utc_today()
    weights, version, stored = ScoreWeightsRepository(db).load(
        company.instrument_type
    )
    loaded = load_score_inputs(db, company, price_metrics=price_metrics)
    result = score_instrument(
        company.instrument_type, loaded.figures, weights, on_date
    )
    return ComputedScore(
        result=result,
        is_synthetic=loaded.is_synthetic,
        version=version,
        stored=stored,
        on_date=on_date,
    )


def _period_rank(period_type):
    kind = period_type.strip().casefold() if period_type else ""
    return _PERIOD_RANK.get(kind, 0)


def _stock_figures(db, company_id, synthetic):
    rows = (
        db.query(FinancialMetricsDB)
        .filter(FinancialMetricsDB.company_id == company_id)
        .order_by(FinancialMetricsDB.id.asc())
        .all()
    )
    chosen = {}
    for row in rows:
        period = as_utc(row.period_end)
        rank = (period, _period_rank(row.period_type), row.id or 0)
        source = _shown_source(row.source, synthetic)
        for name in figure_names("STOCK"):
            value = getattr(row, name)
            if not _finite_number(value):
                continue
            previous = chosen.get(name)
            if previous is None or rank > previous[0]:
                chosen[name] = (rank, Figure(value, source, period.date()))
    return {name: figure for name, (_rank, figure) in chosen.items()}


def _fund_figures(db, company_id, synthetic, derived=None):
    """``(figures, row_is_synthetic)`` for an ETF or an ETC."""
    row = FundAttributesRepository(db).get_by_company(company_id)
    figures = {}
    row_synthetic = row is not None and row.is_synthetic is True
    if row is not None:
        source = _shown_source(row.source, synthetic or row_synthetic)
        figures["ter"] = Figure(row.ter, source, row.as_of)
        # AUM is dated by its own date only. The snapshot ``as_of``
        # says when the row was checked, not when the fund had this
        # size, so an undated AUM is no data.
        figures["aum"] = Figure(
            row.aum, source, row.aum_as_of, currency=row.aum_currency
        )
    if derived is None:
        derived = price_metrics_for(db, company_id)
    figures["volatility"] = _derived(derived.volatility, synthetic)
    figures["max_drawdown"] = _derived(derived.max_drawdown, synthetic)
    return figures, row_synthetic


def price_metrics_for(db, company_id):
    """``metrics_from_bars`` on the company's default price series."""
    return metrics_from_bars(PriceBarRepository(db).get_range(company_id))


def _derived(metric, synthetic):
    """A computed metric with its window start, or no value.

    ``start`` is the first close of the window. The score uses it to
    refuse a "one-year" figure whose window began years earlier.
    """
    source = _shown_source(metric.source, synthetic)
    return Figure(metric.value, source, metric.as_of, start=metric.start)


def _finite_number(value):
    if value is None or isinstance(value, bool):
        return False
    if isinstance(value, float) and not math.isfinite(value):
        return False
    return isinstance(value, (int, float))
