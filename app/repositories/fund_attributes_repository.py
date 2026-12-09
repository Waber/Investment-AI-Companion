"""Read and write the one fund-attribute row of an instrument.

Only an ETF or an ETC may have that row. A stock is rejected. The
public write payload cannot carry ``source`` or ``is_synthetic``.
Those are arguments of ``create`` and ``upsert_collected`` (the
collector's row), and an update always records ``manual`` without
changing the synthetic flag. ``delete`` removes
the row and does not take a source: the company, its prices, and
its notes stay.
"""

import math
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation

from sqlalchemy.exc import IntegrityError

from app.models.aum_amount import quantize_aum
from app.models.company import normalize_currency
from app.models.database_models import (
    RECORD_SOURCE_MANUAL,
    CompanyDB,
    FundAttributesDB,
    require_record_source,
)
from app.models.fund_attributes import AUM_MAX, TER_MAX
from app.repositories.company_errors import CompanyNotFoundError
from app.repositories.financial_metrics_repository import CollectedRowConflict

_FUND_TYPES = frozenset({"ETF", "ETC"})
_TEXT_FIELDS = (
    "issuer",
    "underlying",
    "domicile",
    "replication_method",
    "distribution_policy",
)
_DATE_FIELDS = ("aum_as_of", "as_of")
_FACT_FIELDS = _TEXT_FIELDS + ("ter", "aum", "aum_currency") + _DATE_FIELDS
_AUM_NEEDS = "aum requires a currency and an as-of date"
_AUM_EXTRA = "aum currency and aum_as_of require aum"
_DELETE_CONSTRAINT = "Delete failed due to constraint violation"


class FundAttributesDeleteError(RuntimeError):
    """The delete commit failed and the session was rolled back.

    The message is fixed. It does not include driver text, which
    differs between SQLite and PostgreSQL. This is a ``RuntimeError``,
    not a ``ValueError``. The route catches this class and returns
    one fixed 400 sentence. An ``except ValueError`` that copies
    ``str(error)`` into the response does not see this error, so a
    later ``ValueError`` cannot be echoed from this path.
    """

    def __init__(self) -> None:
        super().__init__(_DELETE_CONSTRAINT)


class FundAttributesRepository:
    """The one attributes row for a company, or none."""

    def __init__(self, db):
        self.db = db

    def get_by_company(self, company_id):
        """The row for this company, or None."""
        return (
            self.db.query(FundAttributesDB)
            .filter(FundAttributesDB.company_id == company_id)
            .first()
        )

    def create(
        self,
        company_id,
        attributes,
        *,
        record_source=RECORD_SOURCE_MANUAL,
        is_synthetic=False,
    ):
        """Insert the row. A second row for the same company is an error.

        ``attributes`` is a dict or a write model. Date values may be
        ``date`` objects or ISO strings. ``eur`` is stored as ``EUR``.
        """
        company = self._company(company_id)
        self._require_fund(company)
        if self.get_by_company(company_id) is not None:
            raise ValueError(
                "Fund attributes for this instrument already exist"
            )
        if not isinstance(is_synthetic, bool):
            raise ValueError("is_synthetic must be true or false")
        source = require_record_source(record_source)
        data = _fields(attributes)
        if data.get("as_of") is None:
            raise ValueError("as_of is required")
        _check_numbers(data)
        _check_aum(data)
        row = FundAttributesDB(
            company_id=company_id,
            source=source,
            is_synthetic=is_synthetic,
            **data,
        )
        self.db.add(row)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ValueError("Failed to create fund attributes")
        self.db.refresh(row)
        return row

    def upsert_collected(
        self, company_id, attributes, *, record_source, is_synthetic
    ):
        """Insert or refresh the row a collector owns.

        Every fact column is written. A fact missing from
        ``attributes`` becomes None, so a refresh cannot keep a value
        the provider no longer reports. A row from another source (for
        example ``manual``) raises ``CollectedRowConflict`` and is left
        as it is.

        Returns:
            (row, created): created is True for a new row.
        """
        source = require_record_source(record_source)
        if not isinstance(is_synthetic, bool):
            raise ValueError("is_synthetic must be true or false")
        self._require_fund(self._company(company_id))
        data = dict.fromkeys(_FACT_FIELDS)
        data.update(_fields(attributes))
        if data["as_of"] is None:
            raise ValueError("as_of is required")
        _check_numbers(data)
        _check_aum(data)
        # populate_existing reloads the row from the database. The
        # caller may have loaded it before a slow provider call, and the
        # session would otherwise hand back that old copy, so a manual
        # save made during the call would pass the source check.
        row = (
            self.db.query(FundAttributesDB)
            .filter(FundAttributesDB.company_id == company_id)
            .populate_existing()
            .first()
        )
        if row is not None and row.source != source:
            raise CollectedRowConflict(
                f"A {row.source} row already exists for this instrument"
            )
        created = row is None
        if created:
            row = FundAttributesDB(company_id=company_id, source=source)
            self.db.add(row)
        else:
            row.updated_at = datetime.now(timezone.utc)
        row.is_synthetic = is_synthetic
        for field, value in data.items():
            setattr(row, field, value)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ValueError("Failed to save collected fund attributes")
        self.db.refresh(row)
        return row, created

    def update(self, company_id, attributes):
        """Change the fields that were sent.

        ``aum`` set to None also clears ``aum_currency`` and
        ``aum_as_of`` (``_check_aum``). ``as_of`` cannot be set to
        None, the same rule as ``create``. Returns None when this company
        has no attribute row. The company must still be an ETF or an
        ETC. ``source`` becomes
        ``manual``. ``is_synthetic`` is left as stored. A ``source``
        key in ``attributes`` is ignored.
        """
        company = self._company(company_id)
        self._require_fund(company)
        row = self.get_by_company(company_id)
        if row is None:
            return None
        data = _fields(attributes)
        data.pop("source", None)
        data.pop("is_synthetic", None)
        if "as_of" in data and data["as_of"] is None:
            raise ValueError("as_of is required")
        _check_numbers(data)
        _check_aum(data, partial=True)
        for field, value in data.items():
            setattr(row, field, value)
        row.source = RECORD_SOURCE_MANUAL
        row.updated_at = datetime.now(timezone.utc)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise ValueError("Update failed due to constraint violation")
        self.db.refresh(row)
        return row

    def delete(self, company_id):
        """Remove the attribute row. Everything else stays.

        Returns True when a row was deleted, and False when this
        company has no row. A stock is that second case: it has no
        attributes, so this method returns False and leaves the
        stock in place. A missing company raises
        ``CompanyNotFoundError``, the same split ``update`` uses, so
        the route can name the instrument or the attributes in the
        404.

        ``self.db.delete`` removes this child row only. The company
        relationship cascades the other way: deleting the company
        deletes the attributes, not the reverse. A commit that raises
        ``IntegrityError`` is rolled back and reported as
        ``FundAttributesDeleteError``, so the row is still stored
        afterwards. The typed error is raised after the handler.
        Raised inside it, the driver error would stay on
        ``__context__``. ``OperationalError`` is not caught here.
        ``create`` and ``update`` do not catch it either. The request
        session is closed by ``get_db``, which rolls the connection
        back, and the client sees Starlette's plain 500.
        """
        self._company(company_id)
        row = self.get_by_company(company_id)
        if row is None:
            return False
        self.db.delete(row)
        failed = False
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            failed = True
        if failed:
            raise FundAttributesDeleteError()
        return True

    def _company(self, company_id):
        company = self.db.get(CompanyDB, company_id)
        if company is None:
            raise CompanyNotFoundError(company_id)
        return company

    @staticmethod
    def _require_fund(company):
        if company.instrument_type not in _FUND_TYPES:
            raise ValueError(
                "fund attributes are only stored for an ETF or an ETC"
            )


def _mapping(attributes):
    if hasattr(attributes, "model_dump"):
        return attributes.model_dump(exclude_unset=True)
    return dict(attributes)


def _fields(attributes):
    """The fact columns, with blanks and provenance removed."""
    raw = _mapping(attributes)
    data = {}
    for field in _TEXT_FIELDS:
        if field not in raw:
            continue
        value = raw[field]
        if isinstance(value, str):
            value = value.strip() or None
        data[field] = value
    for field in ("ter", "aum"):
        if field in raw:
            data[field] = raw[field]
    if "aum_currency" in raw:
        data["aum_currency"] = _currency(raw["aum_currency"])
    for field in _DATE_FIELDS:
        if field in raw:
            data[field] = _date(raw[field])
    return data


def _currency(value):
    if value is None:
        return None
    if isinstance(value, str) and not value.strip():
        return None
    return normalize_currency(value)


def _date(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        raise ValueError("as_of must be a date")
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError as error:
            raise ValueError("as_of must be a date") from error
    raise ValueError("as_of must be a date")


def _check_numbers(data):
    """TER stays a float. AUM is a ``Decimal`` and is never ``float()``."""
    if "ter" in data and data["ter"] is not None:
        value = data["ter"]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("ter must be a number")
        if not math.isfinite(float(value)) or float(value) < 0:
            raise ValueError("ter must not be negative")
        if float(value) > TER_MAX:
            raise ValueError("ter is a fraction from 0 to 1; 1 is 100 percent")
        data["ter"] = float(value)
    if "aum" in data:
        data["aum"] = _aum_amount(data["aum"])


def _aum_amount(value):
    """The stored AUM, or None. No ``float()`` on this path.

    An ``int`` is exact. A ``float`` is turned into ``Decimal`` through
    ``str``, so ``0.1`` stays ``0.1``. The result is quantized to the
    column scale. Above ``1e15`` is rejected with the same sentence
    the write model uses.
    """
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError("aum must be a number")
    try:
        if isinstance(value, Decimal):
            number = value
        elif isinstance(value, int):
            number = Decimal(value)
        elif isinstance(value, float):
            if not math.isfinite(value):
                raise ValueError("aum must be finite")
            number = Decimal(str(value))
        elif isinstance(value, str) and value.isascii() and "_" not in value:
            number = Decimal(value)
        else:
            raise ValueError("aum must be a number")
    except InvalidOperation as exc:
        raise ValueError("aum must be a number") from exc
    if not number.is_finite():
        raise ValueError("aum must be finite")
    if number < 0:
        raise ValueError("aum must not be negative")
    if number == 0:
        number = Decimal(0)
    # Before quantizing, for the reason given in
    # ``FundAttributesWrite._quantize_aum``.
    if number > AUM_MAX:
        raise ValueError("aum must not be greater than 1e15")
    quantized = quantize_aum(number)
    if quantized == 0:
        quantized = Decimal(0)
    return quantized


def _check_aum(data, partial=False):
    """AUM, its currency, and its as-of date travel together.

    On a partial update, a request that does not mention any of the
    three leaves the stored trio alone. Sending an amount requires
    the currency and the date in the same request. Sending a currency
    or a date without an amount is rejected, even as null: the key
    counts, not its value. Clearing the amount clears the other two.
    """
    if partial and "aum" not in data:
        if "aum_currency" in data or "aum_as_of" in data:
            raise ValueError(_AUM_EXTRA)
        return
    amount = data.get("aum")
    if amount is None:
        if (
            data.get("aum_currency") is not None
            or data.get("aum_as_of") is not None
        ):
            raise ValueError(_AUM_EXTRA)
        data["aum_currency"] = None
        data["aum_as_of"] = None
        return
    if data.get("aum_currency") is None or data.get("aum_as_of") is None:
        raise ValueError(_AUM_NEEDS)
