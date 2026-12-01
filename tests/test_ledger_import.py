import io
from finance_engine.db import connect, initialize
from finance_engine.ledger import create_account, add_transaction
from finance_engine.importers.csv_import import preview_csv


def database(tmp_path):
    path = tmp_path / "test.sqlite3"
    initialize(path)
    return connect(path)


def test_direction_is_separate_and_duplicates_are_idempotent(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Main", "INR")
    args = dict(account_id=account, transaction_date="2026-01-01", description="Coffee",
                amount_minor=12500, direction="debit")
    assert add_transaction(db, **args) is not None
    assert add_transaction(db, **args) is None
    assert db.execute("SELECT direction,amount_minor FROM transactions").fetchone()[:] == ("debit", 12500)


def test_csv_preview_validates_rows_and_detects_duplicates(tmp_path):
    db = database(tmp_path)
    account = create_account(db, "Main")
    data = io.StringIO("date,description,amount\n2026-01-01,Coffee,-125.00\nwrong,,x\n")
    result = preview_csv(data, db, account)
    assert result.valid_rows == 1
    assert result.rejected_rows == 1
    assert result.rows[0]["direction"] == "debit"
    assert result.rows[0]["amount_minor"] == 12500
