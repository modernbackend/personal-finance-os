import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

SCRIPT_DIR = Path(".agents/skills/personal-finance-cfo/scripts")
SCRIPTS = ("leak_finder.py", "fee_leakage.py", "category_trends.py", "debt_whatifs.py", "goal_funding.py", "cash_forecast.py")


def run(script, *args):
    return subprocess.run([sys.executable, str(SCRIPT_DIR / script), *args], text=True, capture_output=True, check=False)


def run_json(tmp_path, script, payload):
    source = tmp_path / "input.json"
    source.write_text(json.dumps(payload), encoding="utf-8")
    result = run(script, str(source))
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)["result"]


def test_all_optimisation_scripts_have_help():
    for script in (*SCRIPTS, "profile_store.py"):
        result = run(script, "--help")
        assert result.returncode == 0, result.stderr
        assert "usage:" in result.stdout.lower()


def test_goal_funding_exact_zero_return(tmp_path):
    result = run_json(tmp_path, "goal_funding.py", {"target_amount": "12000.00", "current_amount": "0.00", "months": 12})
    assert result["monthly_contribution"] == "1000.00"
    assert result["return_assumption"] == "0% default"


def test_cash_forecast_flags_low_balance_date(tmp_path):
    result = run_json(tmp_path, "cash_forecast.py", {
        "start_date": "2026-01-01", "days": 30, "opening_balance": "1000.00",
        "low_balance_threshold": "500.00",
        "recurring_items": [{"label": "rent", "amount": "700.00", "day_of_month": 5, "direction": "debit"}],
    })
    assert result["low_balance_dates"][0]["date"] == "2026-01-05"
    assert result["closing_forecast"] == "300.00"


def test_flights_and_grocery_are_not_recurring(tmp_path):
    rows = [
        {"date": "2026-01-10", "amount": "1200.00", "merchant": "Synthetic Air", "direction": "debit"},
        {"date": "2026-03-28", "amount": "9800.00", "merchant": "Synthetic Air", "direction": "debit"},
        {"date": "2026-01-03", "amount": "3500.00", "merchant": "Synthetic Grocery", "direction": "debit"},
        {"date": "2026-02-04", "amount": "4200.00", "merchant": "Synthetic Grocery", "direction": "debit"},
        {"date": "2026-03-07", "amount": "3875.00", "merchant": "Synthetic Grocery", "direction": "debit"},
    ]
    result = run_json(tmp_path, "leak_finder.py", {"transactions": rows})
    assert result["recurring_candidates"] == []


def test_monthly_streaming_price_increase_is_reported(tmp_path):
    rows = [
        {"date": "2026-01-01", "amount": "99.00", "merchant": "StreamFake", "direction": "debit"},
        {"date": "2026-02-01", "amount": "99.00", "merchant": "StreamFake", "direction": "debit"},
        {"date": "2026-03-01", "amount": "109.00", "merchant": "StreamFake", "direction": "debit"},
    ]
    result = run_json(tmp_path, "leak_finder.py", {"transactions": rows})
    candidate = result["recurring_candidates"][0]
    assert candidate["frequency"] == "monthly"
    assert candidate["classification"] == "possible"
    assert candidate["price_increase"] == "10.00"
    assert candidate["annualised_latest_estimate"] == "1308.00"


def test_two_month_pattern_is_low_confidence(tmp_path):
    rows = [
        {"date": "2026-01-01", "amount": "99.00", "merchant": "StreamFake", "direction": "debit"},
        {"date": "2026-02-01", "amount": "99.00", "merchant": "StreamFake", "direction": "debit"},
    ]
    result = run_json(tmp_path, "leak_finder.py", {"transactions": rows})
    assert result["recurring_candidates"][0]["classification"] == "low_confidence"


def test_category_trends_include_zero_spend_month(tmp_path):
    rows = [
        {"date": "2026-01-10", "amount": "100.00", "merchant": "A", "category": "food", "direction": "debit"},
        {"date": "2026-03-10", "amount": "200.00", "merchant": "B", "category": "food", "direction": "debit"},
    ]
    result = run_json(tmp_path, "category_trends.py", {"transactions": rows, "average_months": 2})
    assert result["months_used"] == 2
    assert result["comparison_months"] == ["2026-01", "2026-02"]
    assert result["categories"]["food"]["recent_average"] == "50.00"
    assert result["categories"]["food"]["change_percent"] == "300.00"


def test_category_trends_mark_short_history_unavailable(tmp_path):
    result = run_json(tmp_path, "category_trends.py", {"transactions": [
        {"date": "2026-01-10", "amount": "100.00", "category": "food", "direction": "debit"},
        {"date": "2026-02-10", "amount": "200.00", "category": "food", "direction": "debit"},
    ]})
    assert result["status"] == "unavailable"


def test_display_rounding_uses_half_up(tmp_path):
    result = run_json(tmp_path, "fee_leakage.py", {"transactions": [
        {"date": "2026-01-01", "amount": "1.005", "type": "bank_charge", "direction": "debit"},
    ]})
    assert result["total"] == "1.01"


def test_rejects_json_float_amounts(tmp_path):
    source = tmp_path / "bad.json"
    source.write_text('{"target_amount": 12.5, "months": 2}', encoding="utf-8")
    result = run("goal_funding.py", str(source))
    assert result.returncode == 2
    assert "quoted strings" in result.stderr


def test_debt_portfolio_strategies_match_hand_checked_case(tmp_path):
    # Both debts are zero-interest and require a combined six monthly payments.
    payload = {"shared_extra_monthly_budget": "100.00", "debts": [
        {"name": "Fake Small", "balance": "100.00", "annual_rate_percent": "0", "monthly_payment": "50.00"},
        {"name": "Fake Large", "balance": "200.00", "annual_rate_percent": "0", "monthly_payment": "50.00"},
    ]}
    result = run_json(tmp_path, "debt_whatifs.py", payload)["strategy_comparison"]
    assert result["highest_rate_first"]["payoff_months"] == 2
    assert result["smallest_balance_first"]["payoff_months"] == 2
    assert result["highest_rate_first"]["total_interest_estimate"] == "0.00"
    assert result["smallest_balance_first"]["total_interest_estimate"] == "0.00"


def test_debt_outputs_are_display_rounded(tmp_path):
    result = run_json(tmp_path, "debt_whatifs.py", {"debts": [
        {"name": "Fake Loan", "balance": "10000.00", "annual_rate_percent": "24", "monthly_payment": "1000.00", "extra_monthly_payment": "200.00"},
    ]})
    assert result["prepayment_scenarios"][0]["interest_saved_estimate"].count(".") == 1
    assert len(result["prepayment_scenarios"][0]["interest_saved_estimate"].split(".")[1]) == 2
    assert isinstance(result["prepayment_scenarios"][0]["interest_saved_estimate"], str)


def test_profile_preview_does_not_write_and_approval_does(tmp_path):
    proposed = tmp_path / "proposal.json"
    destination = tmp_path / "finance-profile.json"
    proposed.write_text(json.dumps({"goals": [{"label": "Fake goal", "target": "1000.00"}]}), encoding="utf-8")
    preview = subprocess.run([sys.executable, str(SCRIPT_DIR / "profile_store.py"), str(proposed), "--profile", str(destination)], text=True, capture_output=True)
    assert preview.returncode == 0
    assert not destination.exists()
    saved = subprocess.run([sys.executable, str(SCRIPT_DIR / "profile_store.py"), str(proposed), "--profile", str(destination), "--approve"], text=True, capture_output=True)
    assert saved.returncode == 0, saved.stderr
    assert destination.exists()


def test_profile_rejects_sensitive_keys_and_values(tmp_path):
    for value in ({"account_number": "synthetic"}, {"alias": "HDFC 50100123456789"}, {"alias": "name@okaxis"}):
        proposed = tmp_path / "unsafe.json"
        proposed.write_text(json.dumps(value), encoding="utf-8")
        result = subprocess.run([sys.executable, str(SCRIPT_DIR / "profile_store.py"), str(proposed)], text=True, capture_output=True)
        assert result.returncode == 2
        assert "not allowed" in result.stderr or "long digit run" in result.stderr or "UPI-style" in result.stderr


def test_profile_allows_safe_alias(tmp_path):
    proposed = tmp_path / "safe.json"
    proposed.write_text(json.dumps({"owned_account_aliases": ["Synthetic HDFC Main", "FakeCard-01"]}), encoding="utf-8")
    result = subprocess.run([sys.executable, str(SCRIPT_DIR / "profile_store.py"), str(proposed)], text=True, capture_output=True)
    assert result.returncode == 0, result.stderr


def test_validator_rejects_readme_only_fixture_and_answer_leaking_query(tmp_path):
    import importlib.util

    validator_path = Path("scripts/validate_evals.py")
    spec = importlib.util.spec_from_file_location("validate_evals", validator_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    case = {"query": "Find the recurring StreamFake subscription candidate and mark it possible.", "files": ["README.md"], "expected_behavior": "Report a candidate.", "must_not": ["invent data"]}
    case_path = tmp_path / "bad.json"
    case_path.write_text(json.dumps(case), encoding="utf-8")
    fixture = tmp_path / "README.md"
    fixture.write_text("# only docs", encoding="utf-8")
    original_evals = module.EVALS
    module.EVALS = tmp_path
    try:
        (tmp_path / "bad.json").write_text(json.dumps(case), encoding="utf-8")
        assert module.validate() == 1
    finally:
        module.EVALS = original_evals
