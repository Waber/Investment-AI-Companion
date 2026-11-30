"""The instrument score as the detail page renders it.

The numbers come from the same three calls the JSON route
``GET /api/v1/instruments/{id}/score`` makes: the weight set from
``ScoreWeightsRepository.load``, the stored figures from
``load_score_inputs``, and the arithmetic from ``score_instrument``.
The page does not call the API over HTTP and does not redo any of
the arithmetic. This module only reshapes the result for the
template: catalog keys for names and reasons, the share as a percent,
and a source the page can show.

The detail page already computes the price metrics for its price
block. It hands them in, so the bars are read once per page, and the
reason a price figure is missing (too short a series, no prices) is
the one the price block shows.

Two source rules match the rest of the page. A synthetic instrument
already reports ``demo`` (``app.instrument_score``). A manual row's
id ``manual`` is not shown; the template prints the catalog text for
"entered by hand" instead.
"""

from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal

from app.instrument_score import load_score_inputs, price_metrics_for
from app.models.database_models import RECORD_SOURCE_MANUAL
from app.repositories.score_weights_repository import (
    ScoreWeightsReadError,
    ScoreWeightsRepository,
)
from app.scoring import (
    FUND_FRESH_DAYS,
    PRICE_FRESH_DAYS,
    PRICE_WINDOW_MAX_DAYS,
    SIZE_CURRENCIES,
    STATEMENT_FRESH_DAYS,
    score_instrument,
)
from app.ui.view_models import catalog_instrument_type

_SCORED_TYPES = frozenset({"STOCK", "ETF", "ETC"})
# The stock ratios reuse the metric-table names (``metric.roe`` and so
# on). The fund figures reuse the names of the fund and price blocks
# on the same page, so one figure has one name everywhere.
_INPUT_LABELS = {
    "ter": "fund.ter",
    "aum": "fund.aum",
    "volatility": "price.volatility",
    "max_drawdown": "price.drawdown",
}
# How the template prints a stored value, in the unit
# docs/scoring.md gives it. ``percent`` is a fraction times 100, the
# price block's form: ROE ``0.15`` is 15%. ``stored_percent`` is
# already a percent: debt-to-equity ``45`` is 45% of equity. ``ter``
# is the fund block's exact percent. ``money`` adds the currency.
# ``number`` (P/E, P/B, current ratio) is the plain stored figure.
_INPUT_FORMATS = {
    "roe": "percent",
    "net_margin": "percent",
    "revenue_growth": "percent",
    "debt_to_equity": "stored_percent",
    "ter": "ter",
    "aum": "money",
    "volatility": "percent",
    "max_drawdown": "percent",
}
_PRICE_INPUTS = ("volatility", "max_drawdown")
_HUNDRED = Decimal(100)
_CENT = Decimal("0.01")


def utc_today():
    """Today's UTC date, the API's score date. Tests replace this."""
    return datetime.now(timezone.utc).date()


@dataclass(frozen=True)
class ScoreInputView:
    """One stored figure behind a component.

    ``value`` is a float for the shared number formatters, or None.
    ``normalized`` is the 0–100 score of this figure, or None with
    ``status`` naming why it was not used. ``source`` is None for a
    missing source and for a manual row; ``manual`` tells them apart.
    ``reason`` is the price metrics' reason for a missing price
    figure (``no_prices``, ``insufficient_history``), else None.
    ``window_days`` is the days from ``start`` to ``as_of``, the
    length the score compares with its price-window limit.
    """

    name: str
    label_key: str
    value: float | None
    value_format: str
    currency: str | None
    normalized: Decimal | None
    status: str
    source: str | None
    manual: bool
    as_of: date | None
    start: date | None
    reason: str | None = None
    window_days: int | None = None


@dataclass(frozen=True)
class ScoreComponentView:
    """One part of the total, including a part that was left out.

    ``share_percent`` is the effective weight times 100, two places.
    ``mixed_source`` is true when the used figures name different
    sources, so the page points at the figure rows.
    """

    name: str
    status: str
    normalized: Decimal | None
    weight: Decimal
    share_percent: Decimal | None
    contribution: Decimal | None
    source: str | None
    manual: bool
    mixed_source: bool
    as_of: date | None
    inputs: tuple


@dataclass(frozen=True)
class ScoreView:
    """The whole section. ``available`` is False when the weights failed.

    With ``available`` False the template shows one sentence and no
    numbers. ``instrument_type`` is the catalog id (``stock``, ``etf``,
    ``etc``).
    """

    available: bool
    instrument_type: str
    status: str | None = None
    total: Decimal | None = None
    coverage_available: int = 0
    coverage_total: int = 0
    weight_set_version: int | None = None
    weight_set_stored: bool = False
    scored_on: date | None = None
    oldest_input_date: date | None = None
    is_synthetic: bool = False
    components: tuple = ()
    statement_fresh_days: int = STATEMENT_FRESH_DAYS
    fund_fresh_days: int = FUND_FRESH_DAYS
    price_fresh_days: int = PRICE_FRESH_DAYS
    price_window_days: int = PRICE_WINDOW_MAX_DAYS
    size_currencies: str = ", ".join(SIZE_CURRENCIES)

    @property
    def is_fund(self):
        return self.instrument_type in ("etf", "etc")

    @property
    def contributions(self):
        """The contributions that add up to the total, in table order."""
        return [
            item.contribution
            for item in self.components
            if item.contribution is not None
        ]


def _float(value):
    return None if value is None else float(value)


def _source(source):
    """``(shown source, is manual)``."""
    if source == RECORD_SOURCE_MANUAL:
        return None, True
    return source, False


def _window_days(item):
    if isinstance(item.start, date) and isinstance(item.as_of, date):
        return (item.as_of - item.start).days
    return None


def _input_view(item, reasons):
    source, manual = _source(item.source)
    return ScoreInputView(
        name=item.name,
        label_key=_INPUT_LABELS.get(item.name, f"metric.{item.name}"),
        value=_float(item.value),
        value_format=_INPUT_FORMATS.get(item.name, "number"),
        currency=item.currency,
        normalized=item.normalized,
        status=item.status,
        source=source,
        manual=manual,
        as_of=item.as_of,
        start=item.start,
        reason=reasons.get(item.name) if item.value is None else None,
        window_days=_window_days(item),
    )


def _component_view(component, reasons):
    source, manual = _source(component.source)
    share = None
    if component.effective_weight is not None:
        # Four places times 100 is two places, so this is exact.
        share = (component.effective_weight * _HUNDRED).quantize(_CENT)
    used = component.status in ("scored", "unused")
    return ScoreComponentView(
        name=component.name,
        status=component.status,
        normalized=component.normalized,
        weight=component.weight,
        share_percent=share,
        contribution=component.contribution,
        source=source,
        manual=manual,
        mixed_source=used and component.source is None,
        as_of=component.as_of,
        inputs=tuple(_input_view(item, reasons) for item in component.inputs),
    )


def _price_reasons(price_metrics):
    """``{figure name: reason}`` for the two price figures, or empty."""
    if price_metrics is None:
        return {}
    return {
        name: getattr(price_metrics, name).reason for name in _PRICE_INPUTS
    }


def build(db, company, price_metrics=None):
    """The score section for one company row, or None for another type.

    ``price_metrics`` is the ``metrics_from_bars`` result the page
    already has for this company, or None to compute it here. A stock
    does not use it.

    A weight row that cannot be read is a section that says so. The
    JSON route answers 500 there; the page keeps the rest of the
    instrument visible.
    """
    instrument_type = getattr(company, "instrument_type", None)
    if instrument_type not in _SCORED_TYPES:
        return None
    catalog_type = catalog_instrument_type(instrument_type)
    on_date = utc_today()
    try:
        weights, version, stored = ScoreWeightsRepository(db).load(
            instrument_type
        )
    except ScoreWeightsReadError:
        return ScoreView(available=False, instrument_type=catalog_type)
    if instrument_type == "STOCK":
        price_metrics = None
    elif price_metrics is None:
        price_metrics = price_metrics_for(db, company.id)
    loaded = load_score_inputs(db, company, price_metrics=price_metrics)
    reasons = _price_reasons(price_metrics)
    result = score_instrument(
        instrument_type, loaded.figures, weights, on_date
    )
    return ScoreView(
        available=True,
        instrument_type=catalog_type,
        status=result.status,
        total=result.total,
        coverage_available=result.coverage_available,
        coverage_total=result.coverage_total,
        weight_set_version=version,
        weight_set_stored=stored,
        scored_on=on_date,
        oldest_input_date=result.oldest_input_date,
        is_synthetic=loaded.is_synthetic,
        components=tuple(
            _component_view(item, reasons) for item in result.components
        ),
    )
