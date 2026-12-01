"""SQLite connection management and versioned, non-destructive migrations."""
from __future__ import annotations
import sqlite3
from pathlib import Path

SCHEMA_VERSION = 2

_SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, institution TEXT,
 account_type TEXT NOT NULL DEFAULT 'bank', currency TEXT NOT NULL CHECK(length(currency)=3),
 created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')), archived_at TEXT
);
CREATE TABLE IF NOT EXISTS categories (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE,
 category_type TEXT NOT NULL CHECK(category_type IN ('income','expense','transfer','other'))
);
CREATE TABLE IF NOT EXISTS import_batches (
 id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES accounts(id),
 source_name TEXT NOT NULL, file_sha256 TEXT,
 imported_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 row_count INTEGER NOT NULL DEFAULT 0, inserted_count INTEGER NOT NULL DEFAULT 0,
 duplicate_count INTEGER NOT NULL DEFAULT 0, rejected_count INTEGER NOT NULL DEFAULT 0,
 already_imported_count INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS audit_events (
 id INTEGER PRIMARY KEY, entity_type TEXT NOT NULL, entity_id INTEGER NOT NULL,
 action TEXT NOT NULL, before_json TEXT, after_json TEXT, reason TEXT,
 actor TEXT NOT NULL DEFAULT 'local-user',
 created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);
CREATE TABLE IF NOT EXISTS budgets (
 id INTEGER PRIMARY KEY, category_id INTEGER NOT NULL REFERENCES categories(id),
 period_start TEXT NOT NULL, period_end TEXT NOT NULL, amount_minor INTEGER NOT NULL CHECK(amount_minor>=0),
 currency TEXT NOT NULL CHECK(length(currency)=3),
 UNIQUE(category_id,period_start,period_end,currency)
);
CREATE TABLE IF NOT EXISTS import_rejections (
 id INTEGER PRIMARY KEY, import_batch_id INTEGER NOT NULL REFERENCES import_batches(id),
 row_number INTEGER NOT NULL, raw_json TEXT NOT NULL, reason TEXT NOT NULL
);
"""


def connect(database: str | Path) -> sqlite3.Connection:
    path = str(database)
    if path != ":memory:":
        Path(path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    return connection


def _create_transactions(db: sqlite3.Connection) -> None:
    db.execute("""CREATE TABLE transactions (
      id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES accounts(id),
      import_batch_id INTEGER REFERENCES import_batches(id), transaction_date TEXT NOT NULL,
      posted_date TEXT, description TEXT NOT NULL, original_description TEXT NOT NULL,
      amount_minor INTEGER NOT NULL CHECK(amount_minor>=0), currency TEXT NOT NULL CHECK(length(currency)=3),
      direction TEXT NOT NULL CHECK(direction IN ('debit','credit')), transaction_type TEXT NOT NULL DEFAULT 'unknown',
      category_id INTEGER REFERENCES categories(id),
      category_status TEXT NOT NULL DEFAULT 'unclassified'
        CHECK(category_status IN ('confirmed','probable','needs_review','unclassified')),
      merchant TEXT, external_id TEXT, fingerprint TEXT NOT NULL, source_row_number INTEGER,
      notes TEXT, created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
    )""")


def initialize(database: str | Path) -> None:
    with connect(database) as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise RuntimeError(f"Database schema {version} is newer than supported {SCHEMA_VERSION}")
        db.executescript(_SCHEMA)
        if version == 0:
            _create_transactions(db)
        elif version == 1:
            before = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
            for name in ("idx_transactions_date", "idx_transactions_account_date", "idx_transactions_category"):
                db.execute(f"DROP INDEX IF EXISTS {name}")
            db.execute("ALTER TABLE transactions RENAME TO transactions_v1_backup")
            _create_transactions(db)
            db.execute("""INSERT INTO transactions
              (id,account_id,import_batch_id,transaction_date,posted_date,description,original_description,
               amount_minor,currency,direction,transaction_type,category_id,category_status,merchant,
               external_id,fingerprint,notes,created_at)
              SELECT id,account_id,import_batch_id,transaction_date,posted_date,description,original_description,
               amount_minor,currency,direction,transaction_type,category_id,category_status,merchant,
               external_id,fingerprint,notes,COALESCE(created_at,strftime('%Y-%m-%dT%H:%M:%fZ','now')) FROM transactions_v1_backup""")
            after = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
            if before != after:
                raise RuntimeError(f"Migration row-count mismatch: before={before}, after={after}")
            db.execute("DROP TABLE transactions_v1_backup")
            db.execute("ALTER TABLE import_batches ADD COLUMN already_imported_count INTEGER NOT NULL DEFAULT 0")
        db.execute("""CREATE TABLE IF NOT EXISTS duplicate_candidates (
          id INTEGER PRIMARY KEY, import_batch_id INTEGER NOT NULL REFERENCES import_batches(id),
          account_id INTEGER NOT NULL REFERENCES accounts(id), source_row_number INTEGER NOT NULL,
          existing_transaction_id INTEGER NOT NULL REFERENCES transactions(id), candidate_json TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','confirmed_duplicate','not_duplicate')),
          created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')))""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_transactions_account_date ON transactions(account_id,transaction_date)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category_id,transaction_date)")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_import_batch_file ON import_batches(account_id,file_sha256) WHERE file_sha256 IS NOT NULL")
        db.execute("PRAGMA user_version = 2")
