import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / ".agents" / "skills" / "personal-finance-cfo" / "scripts"


def write_statement(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["date", "description", "amount", "direction", "type"]
        )
        writer.writeheader()
        writer.writerows(rows)


def run(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_check_balance_reconciled(tmp_path: Path):
    statement = tmp_path / "reconciled.csv"
    write_statement(
        statement,
        [
            {"date": "2026-01-02", "description": "Salary", "amount": "1000.00", "direction": "credit", "type": "income"},
            {"date": "2026-01-03", "description": "Groceries", "amount": "250.00", "direction": "debit", "type": "expense"},
        ],
    )
    result = run("check_balance.py", str(statement), "--opening", "500.00", "--closing", "1250.00")
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads(result.stdout)["status"] == "reconciled"


def test_check_balance_unreconciled_does_not_adjust(tmp_path: Path):
    statement = tmp_path / "unreconciled.csv"
    write_statement(
        statement,
        [{"date": "2026-01-02", "description": "Salary", "amount": "1000.00", "direction": "credit", "type": "income"}],
    )
    result = run("check_balance.py", str(statement), "--opening", "500.00", "--closing", "1400.00")
    assert result.returncode == 1, result.stdout + result.stderr
    output = json.loads(result.stdout)
    assert output["status"] == "unreconciled"
    assert output["difference"] == "100.00"
    assert output["expected_closing"] == "1500.00"


def test_summarise_malformed_row_is_reported(tmp_path: Path):
    statement = tmp_path / "malformed.csv"
    write_statement(
        statement,
        [{"date": "not-a-date", "description": "Bad row", "amount": "1e3", "direction": "debit", "type": "expense"}],
    )
    result = run("summarise.py", str(statement))
    assert result.returncode == 1, result.stdout + result.stderr
    output = json.loads(result.stdout)
    assert output["total_rows"] == 1
    assert output["rejected_rows"] == 1
    assert output["parsed_rows"] == 0
