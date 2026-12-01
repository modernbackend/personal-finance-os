"""CSV importer with strict parsing and balanced, auditable row accounting."""
from __future__ import annotations
import csv
import hashlib
import io
import json
import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sqlite3

from ..ledger import add_transaction, transaction_fingerprint
from ..money import currency_exponent, to_minor_units


@dataclass
class ImportPreview:
    total_rows: int
    valid_rows: int
    duplicate_rows: int
    rejected_rows: int
    errors: list[dict]
    rows: list[dict]


def _parse_date(raw: str) -> str:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?)?", raw):
        raise ValueError("date must be exact YYYY-MM-DD optionally followed by T and a valid time")
    try:
        if "T" in raw:
            datetime.fromisoformat(raw)
        else:
            date.fromisoformat(raw)
    except ValueError as exc:
        raise ValueError("date must be a valid calendar date and time") from exc
    return raw


def _parse_row(row: dict[str, str], row_number: int, default_currency: str,
               sign_convention: str | None = None) -> dict:
    norm = {str(k or "").strip().lower(): (v if v is not None else "") for k, v in row.items()}
    raw_date = (norm.get("date") or norm.get("transaction_date") or "").strip()
    raw_description = norm.get("description") if norm.get("description") != "" else norm.get("narration", "")
    description = raw_description.strip()
    if not raw_date or not description:
        raise ValueError("date and description are required")
    parsed_date = _parse_date(raw_date)
    currency = (norm.get("currency") or default_currency).strip().upper()
    exponent = currency_exponent(currency)

    debit = (norm.get("debit") or "").strip().replace(",", "")
    credit = (norm.get("credit") or "").strip().replace(",", "")
    raw_amount = (norm.get("amount") or "").strip().replace(",", "")
    direction_value = (norm.get("direction") or "").strip().lower()
    if raw_amount and re.search(r"[eE]", raw_amount):
        raise ValueError("scientific notation is not accepted for source amounts")
    if (debit and re.search(r"[eE]", debit)) or (credit and re.search(r"[eE]", credit)):
        raise ValueError("scientific notation is not accepted for source amounts")
    if debit or credit:
        if bool(debit) == bool(credit):
            raise ValueError("exactly one of debit or credit must be non-empty")
        raw_amount, direction = (debit, "debit") if debit else (credit, "credit")
    else:
        if not raw_amount:
            raise ValueError("amount is required")
        if direction_value:
            if direction_value not in {"debit", "credit"}:
                raise ValueError("direction must be debit or credit")
            direction = direction_value
        elif raw_amount.startswith("-"):
            direction = "debit"
        elif raw_amount.startswith("+"):
            if sign_convention != "credit-positive":
                raise ValueError("positive signed amount requires an explicit direction or --sign-convention credit-positive")
            direction = "credit"
        elif sign_convention == "credit-positive":
            direction = "credit"
        else:
            raise ValueError("unsigned amount requires a direction column or --sign-convention credit-positive")
    try:
        value = Decimal(raw_amount)
    except InvalidOperation as exc:
        raise ValueError("amount must be a valid decimal number") from exc
    if not value.is_finite() or value == 0:
        raise ValueError("amount must be finite and non-zero")
    if value < 0:
        if direction == "credit":
            raise ValueError("negative amount conflicts with credit direction")
        value = -value
    amount_minor = to_minor_units(value, exponent)
    return {"row_number": row_number, "transaction_date": parsed_date,
            "description": description, "original_description": raw_description,
            "amount_minor": amount_minor, "currency": currency, "direction": direction, "raw": row}


def preview_csv(source: str | Path | io.TextIOBase, db: sqlite3.Connection,
                account_id: int, default_currency: str = "INR",
                sign_convention: str | None = None) -> ImportPreview:
    close = False
    if hasattr(source, "read"):
        handle = source
    else:
        handle = open(source, newline="", encoding="utf-8-sig")
        close = True
    try:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV must include a header row")
        parsed, errors, duplicates = [], [], 0
        occurrences: dict[tuple, int] = {}
        total = 0
        for row_number, row in enumerate(reader, start=2):
            total += 1
            try:
                item = _parse_row(row, row_number, default_currency, sign_convention)
                key = (item["transaction_date"], " ".join(item["description"].casefold().split()),
                       item["amount_minor"], item["currency"], item["direction"])
                occurrence = occurrences.get(key, 0) + 1
                occurrences[key] = occurrence
                item["fingerprint"] = transaction_fingerprint(
                    account_id, item["transaction_date"], item["description"],
                    item["amount_minor"], item["currency"], item["direction"], occurrence)
                fingerprints = [item["fingerprint"]]
                if occurrence == 1:
                    fingerprints.append(transaction_fingerprint(
                        account_id, item["transaction_date"], item["description"],
                        item["amount_minor"], item["currency"], item["direction"]))
                placeholders = ",".join("?" for _ in fingerprints)
                existing = db.execute(
                    f"SELECT id FROM transactions WHERE account_id=? AND fingerprint IN ({placeholders}) ORDER BY id LIMIT 1",
                    (account_id, *fingerprints)).fetchone()
                if existing:
                    item["existing_transaction_id"] = int(existing["id"])
                    duplicates += 1
                parsed.append(item)
            except (ValueError, TypeError) as exc:
                errors.append({"row_number": row_number, "reason": str(exc), "raw": row})
        return ImportPreview(total, len(parsed) - duplicates, duplicates, len(errors), errors, parsed)
    finally:
        if close:
            handle.close()


def import_csv(source: str | Path, db: sqlite3.Connection, account_id: int,
               default_currency: str = "INR", sign_convention: str | None = None) -> dict:
    path = Path(source)
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    previous = db.execute("SELECT id,row_count FROM import_batches WHERE account_id=? AND file_sha256=?",
                          (account_id, digest)).fetchone()
    if previous:
        total = int(previous["row_count"])
        result = {"batch_id": int(previous["id"]), "total_rows": total, "inserted": 0,
                  "duplicate_candidates": 0, "duplicates": 0, "rejected": 0,
                  "already_imported": total, "already_imported_batch": True, "errors": []}
        assert result["total_rows"] == result["inserted"] + result["duplicate_candidates"] + result["rejected"] + result["already_imported"]
        return result
    preview = preview_csv(path, db, account_id, default_currency, sign_convention)
    cur = db.execute("INSERT INTO import_batches(account_id,source_name,file_sha256,row_count) VALUES(?,?,?,?)",
                     (account_id, path.name, digest, preview.total_rows))
    batch_id = int(cur.lastrowid)
    inserted = 0
    for item in preview.rows:
        if "existing_transaction_id" in item:
            continue
        add_transaction(db, account_id=account_id, transaction_date=item["transaction_date"],
            description=item["description"], original_description=item["original_description"],
            amount_minor=item["amount_minor"], currency=item["currency"], direction=item["direction"],
            import_batch_id=batch_id, source_row_number=item["row_number"],
            fingerprint_override=item["fingerprint"])
        inserted += 1
    for item in preview.errors:
        db.execute("INSERT INTO import_rejections(import_batch_id,row_number,raw_json,reason) VALUES(?,?,?,?)",
                   (batch_id, item["row_number"], json.dumps(item["raw"]), item["reason"]))
    for item in preview.rows:
        if "existing_transaction_id" in item:
            db.execute("""INSERT INTO duplicate_candidates
              (import_batch_id,account_id,source_row_number,existing_transaction_id,candidate_json)
              VALUES(?,?,?,?,?)""",
              (batch_id, account_id, item["row_number"], item["existing_transaction_id"], json.dumps(item["raw"])))
    candidates = preview.duplicate_rows
    db.execute("UPDATE import_batches SET inserted_count=?,duplicate_count=?,rejected_count=? WHERE id=?",
               (inserted, candidates, preview.rejected_rows, batch_id))
    result = {"batch_id": batch_id, "total_rows": preview.total_rows, "inserted": inserted,
              "duplicate_candidates": candidates, "duplicates": candidates, "rejected": preview.rejected_rows,
              "already_imported": 0, "already_imported_batch": False, "errors": preview.errors}
    assert result["total_rows"] == result["inserted"] + result["duplicate_candidates"] + result["rejected"] + result["already_imported"]
    return result
