from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PlainSerializer,
    field_validator,
)

from app.models.money_amount import UnreadableAmount
from app.models.statement_amount import (
    STATEMENT_COLUMNS,
    quantize_statement_amount,
    statement_amount_to_json,
)

STATEMENT_AMOUNT_MAX = Decimal("1e18")
_AMOUNT_RANGE = "amount must be from -1e18 to 1e18"
_AMOUNT_JSON = (
    " as a JSON string with 8 decimal places. A JSON number or a "
    "numeric string is accepted on input, from -1e18 to 1e18. "
    "Null when unknown."
)
StatementMoney = Annotated[
    Decimal,
    PlainSerializer(
        statement_amount_to_json, return_type=str, when_used="json"
    ),
]


class FinancialMetricsBase(BaseModel):
    """Base financial metrics model."""

    model_config = ConfigDict(allow_inf_nan=False)

    revenue: Optional[StatementMoney] = Field(
        None, description="Revenue" + _AMOUNT_JSON
    )
    net_income: Optional[StatementMoney] = Field(
        None, description="Net income" + _AMOUNT_JSON
    )
    total_assets: Optional[StatementMoney] = Field(
        None, description="Total assets" + _AMOUNT_JSON
    )
    total_liabilities: Optional[StatementMoney] = Field(
        None, description="Total liabilities" + _AMOUNT_JSON
    )
    total_equity: Optional[StatementMoney] = Field(
        None, description="Total equity" + _AMOUNT_JSON
    )

    # Profitability ratios
    roe: Optional[float] = Field(None, description="Return on Equity (ROE)")
    roa: Optional[float] = Field(None, description="Return on Assets (ROA)")
    gross_margin: Optional[float] = Field(None, description="Gross margin")
    net_margin: Optional[float] = Field(None, description="Net margin")

    # Liquidity ratios
    current_ratio: Optional[float] = Field(None, description="Current ratio")
    quick_ratio: Optional[float] = Field(None, description="Quick ratio")

    # Debt ratios
    debt_to_equity: Optional[float] = Field(
        None, description="Debt to equity ratio"
    )
    debt_to_assets: Optional[float] = Field(
        None, description="Debt to assets ratio"
    )

    # Efficiency ratios
    asset_turnover: Optional[float] = Field(None, description="Asset turnover")
    inventory_turnover: Optional[float] = Field(
        None, description="Inventory turnover"
    )

    # Growth ratios
    revenue_growth: Optional[float] = Field(
        None, description="Revenue growth (YoY)"
    )
    net_income_growth: Optional[float] = Field(
        None,
        description="Net income growth (YoY)",
    )

    # Valuation ratios
    pe_ratio: Optional[float] = Field(
        None,
        description="Price to Earnings (P/E) ratio",
    )
    pb_ratio: Optional[float] = Field(
        None, description="Price to Book (P/B) ratio"
    )
    ev_ebitda: Optional[float] = Field(None, description="EV/EBITDA ratio")

    @field_validator(*STATEMENT_COLUMNS, mode="before")
    @classmethod
    def _amount_in(cls, value):
        if value is None or isinstance(value, UnreadableAmount):
            return None
        if isinstance(value, bool):
            raise ValueError("boolean is not a number")
        if isinstance(value, float):
            return Decimal(str(value))
        if isinstance(value, int):
            return Decimal(value)
        if isinstance(value, str) and not value.isascii():
            raise ValueError("amount must use ASCII digits")
        if isinstance(value, str) and "_" in value:
            raise ValueError("amount is not a number")
        return value


class FinancialMetricsWrite(FinancialMetricsBase):
    """Fields a caller may send, with the statement-amount cap."""

    @field_validator(*STATEMENT_COLUMNS)
    @classmethod
    def _amount_fits(cls, value: Optional[Decimal]) -> Optional[Decimal]:
        if value is None:
            return None
        try:
            if value.copy_abs() > STATEMENT_AMOUNT_MAX:
                raise ValueError(_AMOUNT_RANGE)
            quantized = quantize_statement_amount(value)
        except ArithmeticError as exc:
            raise ValueError(_AMOUNT_RANGE) from exc
        if quantized == 0:
            return Decimal(0)
        return quantized


class FinancialMetricsCreate(FinancialMetricsWrite):
    """Model for creating new financial metrics."""

    company_id: int = Field(..., description="Company ID")
    period_end: datetime = Field(
        ..., description="End of reporting period date"
    )
    # financial_metrics.period_type is String(20). SQLite would store a
    # longer value and PostgreSQL would return 500.
    period_type: str = Field(
        ...,
        max_length=20,
        description="Period type (quarterly/annual)",
    )


class FinancialMetricsUpdate(FinancialMetricsWrite):
    """Partial update of financial metrics.

    ``period_end`` may be omitted. The repository then leaves the stored
    instant unchanged. The annotation is ``datetime``, so a JSON null is
    a validation error (HTTP 422) and does not clear the column.
    """

    # Field(None) is only the "client left this out" default. It is not
    # a stored value. json_schema_extra drops "default": null so the
    # OpenAPI document shows a date-time, not a nullable field.
    period_end: datetime = Field(
        None,
        json_schema_extra=lambda schema: schema.pop("default", None),
    )


class FinancialMetrics(FinancialMetricsBase):
    """Full financial metrics model with additional fields."""

    id: int = Field(..., description="Unique identifier")
    company_id: int = Field(..., description="Company ID")
    period_end: datetime = Field(
        ..., description="End of reporting period date"
    )
    # No max_length here. SQLite stores a longer value, and a limit
    # on this read model turns the company list into HTTP 500.
    # FinancialMetricsCreate still rejects anything over 20 characters.
    # FinancialMetricsUpdate does not set period_type.
    period_type: str = Field(
        ...,
        description="Period type (quarterly/annual)",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    # from_attributes reads SQLAlchemy rows. allow_inf_nan stays False
    # so this response model still rejects Infinity and NaN.
    model_config = ConfigDict(
        allow_inf_nan=False,
        from_attributes=True,
    )
