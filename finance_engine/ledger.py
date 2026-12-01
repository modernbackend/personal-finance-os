"""Auditable account and transaction operations."""
from __future__ import annotations
import hashlib
import json
import sqlite3
from typing import Any


def create_account(db: sqlite3.Connection, name: str, currency: str = "INR",
                   account_type: str = "bank", institution: str | None = None) -> int:
    if not name.strip():
        raise ValueError("Account name is required")
    currency = currency.upper()
    if len(currency) != 3 or not currency.isalpha():
        raise ValueError("Currency must be a three-letter code")
    cur = db.execute("INSERT INTO accounts(name,institution,account_type,currency) VALUES(?,?,?,?)",
                     (name.strip(), institution, account_type, currency))
    account_id = int(cur.lastrowid)
    db.execute("INSERT INTO audit_events(entity_type,entity_id,action,after_json) VALUES(?,?,?,?)",
               ("account", account_id, "created", json.dumps({"name": name.strip(), "currency": currency})))
    return account_id


def transaction_fingerprint(account_id: int, date: str, description: str, amount_minor: int,
                            currency: str, direction: str, occurrence_index: int | None = None) -> str:
    parts = (str(account_id), date, " ".join(description.casefold().split()),
             str(amount_minor), currency.upper(), direction)
    if occurrence_index is not None:
        parts += (str(occurrence_index),)
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()


def add_transaction(db: sqlite3.Connection, *, account_id: int, transaction_date: str,
                    description: str, amount_minor: int, currency: str = "INR",
                    direction: str, transaction_type: str = "unknown",
                    category_id: int | None = None, category_status: str = "unclassified",
                    import_batch_id: int | None = None, external_id: str | None = None,
                    merchant: str | None = None, notes: str | None = None,
                    original_description: str | None = None, source_row_number: int | None = None,
                    fingerprint_override: str | None = None) -> int | None:
    if direction not in {"debit", "credit"}:
        raise ValueError("direction must be debit or credit")
    if isinstance(amount_minor, bool) or not isinstance(amount_minor, int) or amount_minor < 0:
        raise ValueError("amount_minor must be a non-negative integer")
    if not description.strip():
        raise ValueError("description is required")
    currency = currency.upper()
    fingerprint = fingerprint_override or transaction_fingerprint(
        account_id, transaction_date, description, amount_minor, currency, direction)
    if fingerprint_override is None and db.execute(
        "SELECT 1 FROM transactions WHERE account_id=? AND fingerprint=?", (account_id, fingerprint)
    ).fetchone():
        return None
    cur = db.execute("""INSERT INTO transactions
      (account_id,import_batch_id,transaction_date,description,original_description,amount_minor,currency,
       direction,transaction_type,category_id,category_status,merchant,external_id,notes,fingerprint,source_row_number)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (account_id, import_batch_id, transaction_date, description.strip(),
       description if original_description is None else original_description, amount_minor, currency,
       direction, transaction_type, category_id, category_status, merchant, external_id, notes,
       fingerprint, source_row_number))
    transaction_id = int(cur.lastrowid)
    db.execute("INSERT INTO audit_events(entity_type,entity_id,action,after_json) VALUES(?,?,?,?)",
               ("transaction", transaction_id, "created",
                json.dumps({"date": transaction_date, "amount_minor": amount_minor,
                            "currency": currency, "direction": direction})))
    return transaction_id


def list_accounts(db: sqlite3.Connection) -> list[dict[str, Any]]:
    return [dict(row) for row in db.execute(
        "SELECT id,name,institution,account_type,currency FROM accounts WHERE archived_at IS NULL ORDER BY id")]


def list_transactions(db: sqlite3.Connection, limit: int = 100) -> list[dict[str, Any]]:
    return [dict(row) for row in db.execute(
        """SELECT t.*, c.name AS category_name FROM transactions t
        LEFT JOIN categories c ON c.id=t.category_id
        ORDER BY t.transaction_date DESC,t.id DESC LIMIT ?""", (limit,))]
