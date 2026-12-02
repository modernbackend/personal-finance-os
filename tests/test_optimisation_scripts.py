import json
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(".agents/skills/personal-finance-cfo/scripts")
SCRIPTS = ("leak_finder.py", "fee_leakage.py", "category_trends.py",
           "debt_whatifs.py", "goal_funding.py", "cash_forecast.py")


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPT_DIR / script), *args],
                          text=True, capture_output=True, check=False)


def test_all_optimisation_scripts_have_help():
    for script in SCRIPTS:
        result = run(script, "--help")
        assert result.returncode == 0, result.stderr
        assert "usage:" in result.stdout.lower()


def test_goal_funding_exact_zero_return(tmp_path):
    source = tmp_path / "goal.json"
    source.write_text(json.dumps({"target_amount": "12000.00", "current_amount": "0.00", "months": 12}))
    result = run("goal_funding.py", str(source))
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["result"]["monthly_contribution"] == "1000.00"
    assert payload["result"]["return_assumption"] == "0% default"


def test_cash_forecast_flags_low_balance_date(tmp_path):
    source = tmp_path / "cash.json"
    source.write_text(json.dumps({
        "start_date": "2026-01-01", "days": 30, "opening_balance": "1000.00",
        "low_balance_threshold": "500.00",
        "recurring_items": [{"label": "rent", "amount": "700.00", "day_of_month": 5, "direction": "debit"}]
    }))
    result = run("cash_forecast.py", str(source))
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["result"]["low_balance_dates"][0]["date"] == "2026-01-05"
    assert payload["result"]["closing_forecast"] == "300.00"


def test_leak_finder_flags_recurring_candidate_not_guaranteed(tmp_path):
    source = tmp_path / "transactions.json"
    source.write_text(json.dumps({"transactions": [
        {"date": "2026-01-01", "amount": "99.00", "merchant": "StreamFake", "direction": "debit"},
        {"date": "2026-02-01", "amount": "109.00", "merchant": "StreamFake", "direction": "debit"}
    ]}))
    result = run("leak_finder.py", str(source))
    assert result.returncode == 0, result.stderr
    candidate = json.loads(result.stdout)["result"]["recurring_candidates"][0]
    assert candidate["classification"] == "possible"
    assert candidate["price_increase"] == "10.00"


def test_rejects_json_float_amounts(tmp_path):
    source = tmp_path / "bad.json"
    source.write_text('{"target_amount": 12.5, "months": 2}')
    result = run("goal_funding.py", str(source))
    assert result.returncode == 2
    assert "quoted strings" in result.stderr


def test_debt_prepayment_reports_tradeoff_without_deciding(tmp_path):
    source = tmp_path / "debt.json"
    source.write_text(json.dumps({"debts": [{
        "name": "Fake Card", "balance": "10000.00", "annual_rate_percent": "24",
        "monthly_payment": "1000.00", "extra_monthly_payment": "200.00"
    }]}))
    result = run("debt_whatifs.py", str(source))
    assert result.returncode == 0, result.stderr
    scenario = json.loads(result.stdout)["result"]["prepayment_scenarios"][0]
    assert int(scenario["term_shortened_months"]) > 0
    assert float(scenario["interest_saved_estimate"]) > 0
    assert "No strategy is selected" in json.loads(result.stdout)["result"]["decision"]


def test_profile_preview_does_not_write_and_approval_does(tmp_path):
    proposed = tmp_path / "proposal.json"
    destination = tmp_path / "finance-profile.json"
    proposed.write_text(json.dumps({"goals": [{"label": "Fake goal", "target": "1000.00"}]}))
    preview = subprocess.run([sys.executable, str(SCRIPT_DIR / "profile_store.py"),
                              str(proposed), "--profile", str(destination)],
                             text=True, capture_output=True)
    assert preview.returncode == 0
    assert not destination.exists()
    saved = subprocess.run([sys.executable, str(SCRIPT_DIR / "profile_store.py"),
                            str(proposed), "--profile", str(destination), "--approve"],
                           text=True, capture_output=True)
    assert saved.returncode == 0, saved.stderr
    assert destination.exists()


def test_profile_rejects_sensitive_fields(tmp_path):
    proposed = tmp_path / "unsafe.json"
    proposed.write_text(json.dumps({"account_number": "000000000000"}))
    result = subprocess.run([sys.executable, str(SCRIPT_DIR / "profile_store.py"), str(proposed)],
                            text=True, capture_output=True)
    assert result.returncode == 2
    assert "sensitive field" in result.stderr


def test_profile_store_has_help():
    result = run("profile_store.py", "--help")
    assert result.returncode == 0
    assert "usage:" in result.stdout.lower()
