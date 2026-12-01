import io
import sqlite3
from finance_engine.db import connect, initialize
from finance_engine.ledger import create_account, add_transaction
from finance_engine.importers.csv_import import import_csv, preview_csv


def database(tmp_path):
    path = tmp_path / "test.sqlite3"
    initialize(path)
    return connect(path)


def test_direction_is_separate_and_direct_duplicates_are_idempotent(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main", "INR")
    args = dict(account_id=account, transaction_date="2026-01-01", description="Coffee",
                amount_minor=12500, direction="debit")
    assert add_transaction(db, **args) is not None
    assert add_transaction(db, **args) is None
    assert db.execute("SELECT direction,amount_minor FROM transactions").fetchone()[:] == ("debit", 12500)


def test_preview_validates_rows(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    data = io.StringIO("date,description,amount\n2026-01-01,Coffee,-125.00\nwrong,,x\n")
    result = preview_csv(data, db, account)
    assert result.valid_rows == 1
    assert result.rejected_rows == 1
    assert result.rows[0]["direction"] == "debit"
    assert result.rows[0]["amount_minor"] == 12500


def write_csv(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text)
    return path


def test_four_row_reproduction_balances_and_rejects_bad_date_and_scientific(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    path = write_csv(tmp_path, "repro.csv", "date,description,amount\n"
        "2026-01-01,UPI CHAI,-20\n2026-01-01,UPI CHAI,-20\n"
        "2026-01-01junk,X,-1\n2026-01-02,Big,1e3\n")
    result = import_csv(path, db, account)
    assert (result["total_rows"], result["inserted"], result["duplicate_candidates"], result["rejected"]) == (4, 2, 0, 2)
    assert result["total_rows"] == result["inserted"] + result["duplicate_candidates"] + result["rejected"] + result["already_imported"]
    assert db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 2
    assert {r["reason"].split()[0] for r in db.execute("SELECT reason FROM import_rejections")} == {"date", "scientific"}


def test_same_file_reimport_is_idempotent(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    path = write_csv(tmp_path, "same.csv", "date,description,amount\n2026-01-01,Tea,-20\n")
    first = import_csv(path, db, account)
    second = import_csv(path, db, account)
    assert first["inserted"] == 1
    assert second["inserted"] == 0 and second["already_imported"] == 1
    assert second["already_imported_batch"] is True
    assert db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 1


def test_cross_file_match_becomes_review_candidate(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    one = write_csv(tmp_path, "one.csv", "date,description,amount\n2026-01-01,Tea,-20\n")
    two = write_csv(tmp_path, "two.csv", "date,description,amount,memo\n2026-01-01,Tea,-20,second-export\n")
    assert import_csv(one, db, account)["inserted"] == 1
    result = import_csv(two, db, account)
    assert result["duplicate_candidates"] == 1
    assert result["inserted"] == 0
    assert db.execute("SELECT status FROM duplicate_candidates").fetchone()[0] == "pending"


def test_occurrence_index_matches_only_corresponding_prior_occurrences(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    one = write_csv(tmp_path, "one.csv", "date,description,amount\n2026-01-01,Tea,-20\n")
    two = write_csv(tmp_path, "two.csv", "date,description,amount,memo\n"
        "2026-01-01,Tea,-20,first\n2026-01-01,Tea,-20,second\n")
    assert import_csv(one, db, account)["inserted"] == 1
    result = import_csv(two, db, account)
    assert result["duplicate_candidates"] == 1
    assert result["inserted"] == 1
    assert db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 2


def test_occurrence_index_matches_only_corresponding_prior_occurrences(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    one = write_csv(tmp_path, "one.csv", "date,description,amount\\n2026-01-01,Tea,-20\\n")
    two = write_csv(tmp_path, "two.csv", "date,description,amount,memo\\n"
        "2026-01-01,Tea,-20,first\\n2026-01-01,Tea,-20,second\\n")
    assert import_csv(one, db, account)["inserted"] == 1
    result = import_csv(two, db, account)
    assert result["duplicate_candidates"] == 1
    assert result["inserted"] == 1
    assert db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 2


def test_exact_raw_description_and_source_row_number_preserved(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    path = write_csv(tmp_path, "raw.csv", 'date,description,amount\n2026-01-01,"  UPI Tea  ",-20\n')
    import_csv(path, db, account)
    row = db.execute("SELECT description,original_description,source_row_number FROM transactions").fetchone()
    assert tuple(row) == ("UPI Tea", "  UPI Tea  ", 2)


def test_unsigned_amount_rejected_unless_explicit_convention(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    path = write_csv(tmp_path, "unsigned.csv", "date,description,amount\n2026-01-01,Salary,100\n")
    result = import_csv(path, db, account)
    assert result["rejected"] == 1
    path2 = write_csv(tmp_path, "explicit.csv", "date,description,amount,direction\n2026-01-01,Salary,100,\n")
    result2 = import_csv(path2, db, account, sign_convention="credit-positive")
    assert result2["inserted"] == 1


def test_direction_column_and_debit_credit_layouts(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    direction = io.StringIO("date,description,amount,direction\n2026-01-01,Salary,100,credit\n")
    assert preview_csv(direction, db, account).rows[0]["direction"] == "credit"
    split = io.StringIO("date,description,debit,credit\n2026-01-01,Tea,20,\n")
    assert preview_csv(split, db, account).rows[0]["direction"] == "debit"
    invalid = io.StringIO("date,description,debit,credit\n2026-01-01,Tea,20,20\n")
    assert preview_csv(invalid, db, account).rejected_rows == 1


def test_currency_precision_is_used(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic JPY", "JPY")
    data = io.StringIO("date,description,amount,currency\n2026-01-01,Purchase,-100,JPY\n")
    result = preview_csv(data, db, account)
    assert result.rows[0]["amount_minor"] == 100
    bad = io.StringIO("date,description,amount,currency\n2026-01-01,Purchase,-1,XYZ\n")
    assert preview_csv(bad, db, account).rejected_rows == 1


def test_date_accepts_valid_time_and_rejects_invalid_time(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Synthetic Main")
    valid = io.StringIO("date,description,amount,direction\n2026-01-01T10:30:00,Tea,20,debit\n")
    assert preview_csv(valid, db, account).valid_rows == 1
    invalid = io.StringIO("date,description,amount,direction\n2026-01-01T29:30:00,Tea,20,debit\n")
    assert preview_csv(invalid, db, account).rejected_rows == 1


def test_v1_database_migrates_without_losing_transaction(tmp_path):
    path = tmp_path / "v1.sqlite3"
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE accounts(id INTEGER PRIMARY KEY,name TEXT NOT NULL,institution TEXT,
      account_type TEXT NOT NULL DEFAULT 'bank',currency TEXT NOT NULL,created_at TEXT,archived_at TEXT);
    INSERT INTO accounts(id,name,currency) VALUES(1,'Synthetic Main','INR');
    CREATE TABLE import_batches(id INTEGER PRIMARY KEY,account_id INTEGER NOT NULL,source_name TEXT NOT NULL,
      file_sha256 TEXT,imported_at TEXT,row_count INTEGER NOT NULL DEFAULT 0,inserted_count INTEGER NOT NULL DEFAULT 0,
      duplicate_count INTEGER NOT NULL DEFAULT 0,rejected_count INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE categories(id INTEGER PRIMARY KEY,name TEXT UNIQUE,category_type TEXT);
    CREATE TABLE transactions(id INTEGER PRIMARY KEY,account_id INTEGER NOT NULL,import_batch_id INTEGER,
      transaction_date TEXT NOT NULL,posted_date TEXT,description TEXT NOT NULL,original_description TEXT NOT NULL,
      amount_minor INTEGER NOT NULL,currency TEXT NOT NULL,direction TEXT NOT NULL,transaction_type TEXT NOT NULL DEFAULT 'unknown',
      category_id INTEGER,category_status TEXT NOT NULL DEFAULT 'unclassified',merchant TEXT,external_id TEXT,
      fingerprint TEXT NOT NULL,notes TEXT,created_at TEXT);
    INSERT INTO transactions(id,account_id,transaction_date,description,original_description,amount_minor,
      currency,direction,fingerprint) VALUES(7,1,'2026-01-01','Tea','Tea',2000,'INR','debit','old-fingerprint');
    PRAGMA user_version=1;
    """)
    db.commit()
    db.close()
    initialize(path)
    migrated = connect(path)
    assert migrated.execute("PRAGMA user_version").fetchone()[0] == 2
    row = migrated.execute("SELECT id,description,amount_minor,source_row_number FROM transactions").fetchone()
    assert tuple(row) == (7, "Tea", 2000, None)
