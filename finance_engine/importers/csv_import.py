"""Conservative CSV importer with preview, validation and deduplication."""
from __future__ import annotations

import csv
import hashlib
import io
import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
import sqlite3

from ..ledger import add_transaction


@dataclass
class ImportPreview:
    total_rows: int
    valid_rows: int
    duplicate_rows: int
    rejected_rows: int
    errors: list[dict]
    rows: list[dict]


def _parse_row(row: dict[str, str], row_number: int, default_currency: str) -> dict:
    # Expected headers: date, description, amount; optional currency, direction.
    raw_date = (row.get("date") or row.get("transaction_date") or "").strip()
    description = (row.get("description") or row.get("narration") or "").strip()
    raw_amount = (row.get("amount") or "").strip().replace(",", "")
    if not raw_date or not description or not raw_amount:
        raise ValueError("date, description and amount are required")
    try:
        parsed_date = date.fromisoformat(raw_date[:10])
    except ValueError as exc:
        raise ValueError("date must use YYYY-MM-DD") from exc
    try:
        amount = __import__("decimal").Decimal(raw_amount)
    except Exception as exc:
        raise ValueError("amount must be a valid decimal number") from exc
    if not amount.is_finite() or amount == 0:
        raise ValueError("amount must be finite and non-zero")
    direction = (row.get("direction") or "").strip().lower()
    if direction:
        if direction not in {"debit", "credit"}:
            raise ValueError("direction must be debit or credit")
        amount = abs(amount)
    else:
        direction = "debit" if amount < 0 else "credit"
        amount = abs(amount)
    currency = (row.get("currency") or default_currency).strip().upper()
    if len(currency) != 3 or not currency.isalpha():
        raise ValueError("currency must be a three-letter code")
    from ..money import to_minor_units
    return {"row_number": row_number, "transaction_date": parsed_date.isoformat(),
            "description": description, "amount_minor": to_minor_units(amount),
            "currency": currency, "direction": direction, "raw": row}


def preview_csv(source: str | Path | io.TextIOBase, db: sqlite3.Connection,
                account_id: int, default_currency: str = "INR") -> ImportPreview:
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
        for row_number, row in enumerate(reader, start=2):
            try:
                item = _parse_row(row, row_number, default_currency)
                from ..ledger import transaction_fingerprint
                fp = transaction_fingerprint(account_id, item["transaction_date"], item["description"],
                                              item["amount_minor"], item["currency"], item["direction"])
                exists = db.execute("SELECT 1 FROM transactions WHERE account_id=? AND fingerprint=?",
                                    (account_id, fp)).fetchone()
                if exists:
                    duplicates += 1
                else:
                    parsed.append(item)
            except (ValueError, TypeError) as exc:
                errors.append({"row_number": row_number, "reason": str(exc), "raw": row})
        return ImportPreview(len(parsed) + duplicates + len(errors), len(parsed), duplicates,
                             len(errors), errors, parsed)
    finally:
        if close:
            handle.close()


def import_csv(source: str | Path, db: sqlite3.Connection, account_id: int,
               default_currency: str = "INR") -> dict:
    path = Path(source)
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    preview = preview_csv(path, db, account_id, default_currency)
    cur = db.execute(
        "INSERT INTO import_batches(account_id,source_name,file_sha256,row_count) VALUES(?,?,?,?)",
        (account_id, path.name, digest, preview.total_rows),
    )
    batch_id = int(cur.lastrowid)
    inserted = 0
    for item in preview.rows:
        transaction_id = add_transaction(
            db, account_id=account_id, transaction_date=item["transaction_date"],
            description=item["description"], amount_minor=item["amount_minor"],
            currency=item["currency"], direction=item["direction"], import_batch_id=batch_id,
        )
        inserted += transaction_id is not None
    for error in preview.errors:
        db.execute("INSERT INTO import_rejections(import_batch_id,row_number,raw_json,reason) VALUES(?,?,?,?)",
                   (batch_id, error["row_number"], json.dumps(error["raw"]), error["reason"]))
    db.execute("UPDATE import_batches SET inserted_count=?,duplicate_count=?,rejected_count=? WHERE id=?",
               (inserted, preview.duplicate_rows, preview.rejected_rows, batch_id))
    return {"batch_id": batch_id, "total_rows": preview.total_rows, "inserted": inserted,
            "duplicates": preview.duplicate_rows, "rejected": preview.rejected_rows,
            "errors": preview.errors}
