"""Shared strict CSV parsing for bundled CFO scripts (standard library only)."""
import csv
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

CURRENCY_EXPONENTS = {"INR": 2, "USD": 2, "EUR": 2, "GBP": 2, "JPY": 0, "KWD": 3, "BHD": 3}


def parse_decimal(raw, label="amount", allow_negative=False):
    text = str(raw).strip()
    if not text:
        raise ValueError(f"{label} is required")
    if re.search(r"[eE]", text):
        raise ValueError(f"{label}: scientific notation is not accepted")
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise ValueError(f"{label}: invalid decimal value {text!r}") from exc
    if not value.is_finite():
        raise ValueError(f"{label}: value must be finite")
    if not allow_negative and value < 0:
        raise ValueError(f"{label}: negative values are not accepted here")
    return value


def validate_currency(currency):
    code = str(currency).strip().upper()
    if code not in CURRENCY_EXPONENTS:
        raise ValueError(f"unsupported currency {code!r}")
    return code


def validate_precision(value, currency):
    exponent = CURRENCY_EXPONENTS[validate_currency(currency)]
    scaled = value.scaleb(exponent)
    if scaled != scaled.to_integral_value():
        raise ValueError(f"amount has more than {exponent} decimal places for {currency}")


def validate_date(raw):
    value = str(raw or "").strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?)?", value):
        raise ValueError("date must be exact YYYY-MM-DD optionally followed by a valid time")
    try:
        datetime.fromisoformat(value) if "T" in value else date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("date is not a valid calendar date/time") from exc
    return value


def parse_row(row, default_currency):
    lowered = {str(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
    raw_date = lowered.get("date") or lowered.get("transaction_date")
    parsed_date = validate_date(raw_date)
    currency = validate_currency(lowered.get("currency") or default_currency)
    if currency != default_currency:
        raise ValueError(f"row currency {currency} differs from requested currency {default_currency}")

    debit = lowered.get("debit", "").replace(",", "")
    credit = lowered.get("credit", "").replace(",", "")
    amount = lowered.get("amount", "").replace(",", "")
    direction = lowered.get("direction", "").lower()
    if debit or credit:
        if bool(debit) == bool(credit):
            raise ValueError("exactly one of debit or credit must be non-empty")
        raw = debit or credit
        value = parse_decimal(raw, "amount")
        direction = "debit" if debit else "credit"
    else:
        if not amount:
            raise ValueError("amount is required")
        if direction and direction not in {"debit", "credit"}:
            raise ValueError("direction must be debit or credit")
        value = parse_decimal(amount, "amount", allow_negative=True)
        if value < 0:
            if direction == "credit":
                raise ValueError("negative amount conflicts with credit direction")
            direction = "debit"
            value = -value
        elif not direction:
            raise ValueError("positive amount requires a direction column")
    if value == 0:
        raise ValueError("amount must be non-zero")
    validate_precision(value, currency)
    transaction_type = lowered.get("type") or lowered.get("transaction_type") or "unknown"
    return {"date": parsed_date, "amount": value, "direction": direction,
            "type": transaction_type, "currency": currency}


def read_rows(csv_path, currency):
    currency = validate_currency(currency)
    total = parsed = 0
    rejected = []
    rows = []
    dates = []
    with open(csv_path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV must include a header row")
        for line_number, row in enumerate(reader, start=2):
            total += 1
            try:
                item = parse_row(row, currency)
                rows.append(item)
                dates.append(item["date"])
                parsed += 1
            except ValueError as exc:
                rejected.append({"row_number": line_number, "reason": str(exc)})
    return {"currency": currency, "total_rows": total, "parsed_rows": parsed,
            "rejected_rows": len(rejected), "rejections": rejected, "rows": rows,
            "date_range": {"start": min(dates) if dates else None,
                           "end": max(dates) if dates else None}}
