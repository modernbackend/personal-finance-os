"""Shared exact-Decimal JSON CLI helpers for CFO optimisation scripts."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

CENT = Decimal("0.01")
# Conservative recurrence thresholds; documented in references/optimisation.md.
MONTHLY_INTERVAL_DAYS = (26, 35)
WEEKLY_INTERVAL_DAYS = (5, 9)
ANNUAL_INTERVAL_DAYS = (330, 400)
MIN_OCCURRENCES_CONFIDENT = 3
MIN_OCCURRENCES_LOW_CONFIDENCE = 2
MAX_AMOUNT_VARIATION_PERCENT = Decimal("15")
MIN_TREND_HISTORY_MONTHS = 2
DISPLAY_PERCENT_PLACES = Decimal("0.01")


def dec(value, label):
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError(f"{label} must be a decimal string or integer, never float/bool")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{label} must be numeric") from exc
    if not result.is_finite():
        raise ValueError(f"{label} must be finite")
    return result


def money(value, label="amount"):
    result = dec(value, label)
    return result


def display_money(value):
    return format(Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP), ".2f")


def display_percent(value):
    return format(Decimal(value).quantize(DISPLAY_PERCENT_PLACES, rounding=ROUND_HALF_UP), ".2f")


def load(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"), parse_float=lambda _: (_ for _ in ()).throw(ValueError("JSON decimals must be quoted strings")))
    except OSError as exc:
        raise ValueError(f"cannot read input: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("input JSON root must be an object")
    return data


def output(data):
    print(json.dumps(data, indent=2, sort_keys=True))


def run(kind, argv=None):
    parser = argparse.ArgumentParser(description=f"Exact-Decimal CFO {kind.replace('_', ' ')} analysis")
    parser.add_argument("input", help="UTF-8 JSON input file; money values must be quoted decimal strings")
    args = parser.parse_args(argv)
    try:
        data = load(args.input)
        result = ANALYSERS[kind](data)
        output({"status": "ok", "classification": "calculated", "result": result})
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def transactions(data):
    rows = data.get("transactions")
    if not isinstance(rows, list):
        raise ValueError("transactions must be a list")
    parsed = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"transactions[{index}] must be an object")
        amount = money(row.get("amount"), f"transactions[{index}].amount")
        when = date.fromisoformat(row.get("date", ""))
        parsed.append({**row, "amount_d": amount, "date_d": when})
    return parsed


def _frequency(days):
    if MONTHLY_INTERVAL_DAYS[0] <= days <= MONTHLY_INTERVAL_DAYS[1]:
        return "monthly", Decimal("12")
    if WEEKLY_INTERVAL_DAYS[0] <= days <= WEEKLY_INTERVAL_DAYS[1]:
        return "weekly", Decimal("365") / Decimal("7")
    if ANNUAL_INTERVAL_DAYS[0] <= days <= ANNUAL_INTERVAL_DAYS[1]:
        return "annual", Decimal("1")
    return None, None


def leaks(data):
    rows = transactions(data)
    groups = {}
    for row in rows:
        if row.get("direction", "debit") != "debit" or row.get("type") in ("internal_transfer", "credit_card_settlement"):
            continue
        key = str(row.get("merchant") or row.get("description") or "").strip().casefold()
        if key:
            groups.setdefault(key, []).append(row)

    found = []
    for key, items in groups.items():
        items.sort(key=lambda item: item["date_d"])
        if len(items) < MIN_OCCURRENCES_LOW_CONFIDENCE:
            continue
        intervals = [(items[i]["date_d"] - items[i - 1]["date_d"]).days for i in range(1, len(items))]
        classifications = [_frequency(days) for days in intervals]
        frequencies = [frequency for frequency, _ in classifications]
        if not frequencies[0] or any(frequency != frequencies[0] for frequency in frequencies):
            continue
        # Use median interval and stable base amount. Price changes are called out separately.
        amounts = [item["amount_d"] for item in items]
        baseline = sorted(amounts)[len(amounts) // 2]
        variance = max(abs(amount - baseline) for amount in amounts) / baseline * 100 if baseline else Decimal("0")
        monotonic = all(left <= right for left, right in zip(amounts, amounts[1:])) or all(
            left >= right for left, right in zip(amounts, amounts[1:])
        )
        if variance > MAX_AMOUNT_VARIATION_PERCENT or not monotonic:
            # Reject fluctuating variable spend; a stable or monotonic price change is still a candidate.
            continue
        low_confidence = len(items) < MIN_OCCURRENCES_CONFIDENT
        latest = amounts[-1]
        frequency = frequencies[0]
        annual_multiplier = Decimal("12") if frequency == "monthly" else (
            Decimal("365") / Decimal("7") if frequency == "weekly" else Decimal("1")
        )
        price_increase = max(Decimal("0"), latest - amounts[0])
        found.append({
            "merchant": items[-1].get("merchant") or items[-1].get("description"),
            "occurrences": len(items),
            "frequency": frequency,
            "interval_days": intervals,
            "latest_amount": display_money(latest),
            "baseline_amount": display_money(amounts[0]),
            "price_increase": display_money(price_increase),
            "price_increase_percent": display_percent(price_increase / amounts[0] * 100) if amounts[0] else "0.00",
            "annualised_latest_estimate": display_money(latest * annual_multiplier),
            "classification": "low_confidence" if low_confidence else "possible",
            "evidence_dates": [item["date"] for item in items],
            "amount_variation_percent": display_percent(variance),
        })
    found.sort(key=lambda item: Decimal(item["annualised_latest_estimate"]), reverse=True)
    return {
        "recurring_candidates": found,
        "thresholds": {
            "minimum_occurrences_confident": MIN_OCCURRENCES_CONFIDENT,
            "minimum_occurrences_low_confidence": MIN_OCCURRENCES_LOW_CONFIDENCE,
            "monthly_interval_days": list(MONTHLY_INTERVAL_DAYS),
            "weekly_interval_days": list(WEEKLY_INTERVAL_DAYS),
            "annual_interval_days": list(ANNUAL_INTERVAL_DAYS),
            "maximum_amount_variation_percent": display_percent(MAX_AMOUNT_VARIATION_PERCENT),
        },
        "note": "Candidates are not proof of a subscription or avoidability. Two observations are low-confidence only; irregular intervals or unstable amounts are not flagged. Annualisation uses detected frequency.",
    }


def fees(data):
    rows = transactions(data)
    kinds = ("bank_charge", "late_fee", "card_interest", "forex_markup", "atm_fee")
    totals = {kind: Decimal("0") for kind in kinds}
    evidence = []
    for row in rows:
        category = str(row.get("fee_type") or row.get("type") or "")
        if category in totals and row.get("direction", "debit") == "debit":
            totals[category] += row["amount_d"]
            evidence.append({"date": row["date"], "type": category, "amount": display_money(row["amount_d"])})
    return {
        "period_totals": {kind: display_money(amount) for kind, amount in totals.items()},
        "total": display_money(sum(totals.values(), Decimal("0"))),
        "evidence": evidence,
        "classification": "actual from supplied transactions",
    }


def trends(data):
    rows = transactions(data)
    monthly = {}
    for row in rows:
        if row.get("direction", "debit") != "debit" or row.get("type") in ("internal_transfer", "credit_card_settlement"):
            continue
        category = str(row.get("category") or "uncategorised")
        key = (row["date_d"].year, row["date_d"].month, category)
        monthly[key] = monthly.get(key, Decimal("0")) + row["amount_d"]

    present_months = sorted({(year, month) for year, month, _ in monthly})
    if not present_months:
        return {"status": "unavailable", "reason": "no dated transactions", "months_used": 0, "categories": {}}
    first_year, first_month = present_months[0]
    latest_year, latest_month = present_months[-1]
    first_index = first_year * 12 + first_month - 1
    current_index = latest_year * 12 + latest_month - 1
    calendar_months = [
        (index // 12, index % 12 + 1)
        for index in range(first_index, current_index + 1)
    ]
    if len(calendar_months) < MIN_TREND_HISTORY_MONTHS + 1:
        return {"status": "unavailable", "reason": "too little history", "months_used": len(calendar_months), "categories": {}}
    history_count = int(data.get("average_months", 3))
    if history_count <= 0:
        raise ValueError("average_months must be positive")
    history = calendar_months[:-1][-history_count:]
    if len(history) < MIN_TREND_HISTORY_MONTHS:
        return {"status": "unavailable", "reason": "too little history", "months_used": len(history), "categories": {}}

    categories = sorted({category for _, _, category in monthly})
    result = {}
    for category in categories:
        current = monthly.get((latest_year, latest_month, category), Decimal("0"))
        average = sum((monthly.get((year, month, category), Decimal("0")) for year, month in history), Decimal("0")) / Decimal(len(history))
        difference = current - average
        result[category] = {
            "current_month": display_money(current),
            "recent_average": display_money(average),
            "change": display_money(difference),
            "change_percent": None if average == 0 else display_percent(difference / average * 100),
        }
    periods = [f"{year:04d}-{month:02d}" for year, month in history]
    return {
        "status": "ok",
        "current_period": f"{latest_year:04d}-{latest_month:02d}",
        "comparison_months": periods,
        "months_used": len(periods),
        "categories": result,
    }


def amortise(balance, annual_rate, payment):
    if balance <= 0 or payment <= 0:
        raise ValueError("balance and payment must be positive")
    monthly_rate = annual_rate / Decimal("1200")
    interest_total = Decimal("0")
    months = 0
    while balance > 0 and months < 1200:
        interest = balance * monthly_rate
        principal = payment - interest
        if principal <= 0:
            raise ValueError("payment does not exceed monthly interest")
        interest_total += interest
        balance -= principal
        months += 1
    if balance > 0:
        raise ValueError("repayment term exceeds 1200 months")
    return months, interest_total


def _portfolio_simulation(debts, extra_budget, strategy):
    balances = {item["name"]: item["balance"] for item in debts}
    rates = {item["name"]: item["rate"] for item in debts}
    payments = {item["name"]: item["payment"] for item in debts}
    order_key = (lambda item: (-rates[item["name"]], item["name"])) if strategy == "highest_rate_first" else (
        lambda item: (balances[item["name"]], item["name"])
    )
    total_interest = Decimal("0")
    months = 0
    while any(balance > 0 for balance in balances.values()) and months < 1200:
        active = [item for item in debts if balances[item["name"]] > 0]
        for item in active:
            name = item["name"]
            interest = balances[name] * rates[name] / Decimal("1200")
            balances[name] += interest
            total_interest += interest
        budget = extra_budget
        # Pay contractual amounts first; amounts freed after payoff roll into the extra pool.
        for item in active:
            name = item["name"]
            due = min(payments[name], balances[name])
            balances[name] -= due
            freed = payments[name] - due
            budget += freed
        for item in sorted(active, key=order_key):
            name = item["name"]
            if balances[name] <= 0 or budget <= 0:
                continue
            applied = min(budget, balances[name])
            balances[name] -= applied
            budget -= applied
        months += 1
    if any(balance > Decimal("0.0000000001") for balance in balances.values()):
        raise ValueError("portfolio repayment term exceeds 1200 months")
    return {"payoff_months": months, "total_interest_estimate": display_money(total_interest), "classification": "estimated"}


def debt(data):
    debt_rows = data.get("debts")
    if not isinstance(debt_rows, list) or not debt_rows:
        raise ValueError("debts must be a non-empty list")
    parsed = []
    scenarios = []
    for index, item in enumerate(debt_rows):
        balance = money(item.get("balance"), f"debts[{index}].balance")
        rate = dec(item.get("annual_rate_percent"), f"debts[{index}].annual_rate_percent")
        payment = money(item.get("monthly_payment"), f"debts[{index}].monthly_payment")
        extra = money(item.get("extra_monthly_payment", "0"), f"debts[{index}].extra_monthly_payment")
        if balance <= 0 or rate < 0 or payment <= 0 or extra < 0:
            raise ValueError("balance/payment must be positive; rates and extra payment non-negative")
        base_months, base_interest = amortise(balance, rate, payment)
        parsed.append({"name": str(item.get("name", f"debt-{index + 1}")), "balance": balance, "rate": rate, "payment": payment})
        if extra > 0:
            accelerated_months, accelerated_interest = amortise(balance, rate, payment + extra)
            scenarios.append({
                "name": parsed[-1]["name"],
                "extra_monthly_payment": display_money(extra),
                "baseline_term_months": base_months,
                "accelerated_term_months": accelerated_months,
                "term_shortened_months": base_months - accelerated_months,
                "baseline_interest_estimate": display_money(base_interest),
                "accelerated_interest_estimate": display_money(accelerated_interest),
                "interest_saved_estimate": display_money(base_interest - accelerated_interest),
                "classification": "estimated",
            })
    extra_budget = money(data.get("shared_extra_monthly_budget", "0"), "shared_extra_monthly_budget")
    if extra_budget < 0:
        raise ValueError("shared_extra_monthly_budget must be non-negative")
    strategy_comparison = None
    if extra_budget > 0:
        strategy_comparison = {
            "shared_extra_monthly_budget": display_money(extra_budget),
            "highest_rate_first": _portfolio_simulation(parsed, extra_budget, "highest_rate_first"),
            "smallest_balance_first": _portfolio_simulation(parsed, extra_budget, "smallest_balance_first"),
            "note": "Both are estimates using one shared extra monthly budget; freed contractual payments roll into the extra pool. Neither strategy is selected.",
        }
    return {
        "highest_rate_first": [item["name"] for item in sorted(parsed, key=lambda item: item["rate"], reverse=True)],
        "smallest_balance_first": [item["name"] for item in sorted(parsed, key=lambda item: item["balance"])],
        "prepayment_scenarios": scenarios,
        "strategy_comparison": strategy_comparison,
        "decision": "No strategy is selected. Compare liquidity, contractual restrictions and the user's priorities before deciding.",
    }


def goal(data):
    target = money(data.get("target_amount"), "target_amount")
    current = money(data.get("current_amount", "0"), "current_amount")
    months = int(data.get("months", 0))
    if target < 0 or current < 0 or months <= 0:
        raise ValueError("target/current must be non-negative and months positive")
    gap = max(Decimal("0"), target - current)
    rate = dec(data.get("assumed_annual_return_percent", "0"), "assumed_annual_return_percent")
    if rate < 0:
        raise ValueError("assumed return must be non-negative")
    if rate == 0:
        monthly = gap / Decimal(months)
    else:
        monthly_rate = rate / Decimal("1200")
        factor = (Decimal("1") + monthly_rate) ** months
        monthly = gap * monthly_rate / (factor - 1)
    return {
        "gap": display_money(gap),
        "monthly_contribution": display_money(monthly),
        "assumed_annual_return_percent": display_percent(rate),
        "return_assumption": "0% default" if rate == 0 else "user-supplied estimate; not guaranteed",
        "classification": "estimated",
    }


def forecast(data):
    start = date.fromisoformat(data.get("start_date", ""))
    days = int(data.get("days", 90))
    if days not in (30, 60, 90):
        raise ValueError("days must be 30, 60, or 90")
    balance = money(data.get("opening_balance"), "opening_balance")
    threshold = money(data.get("low_balance_threshold", "0"), "low_balance_threshold")
    items = data.get("recurring_items")
    if not isinstance(items, list):
        raise ValueError("recurring_items must be a list")
    events = {}
    for index, item in enumerate(items):
        amount = money(item.get("amount"), f"recurring_items[{index}].amount")
        day = int(item.get("day_of_month", 1))
        if not 1 <= day <= 28:
            raise ValueError("day_of_month must be 1..28 for unambiguous monthly scheduling")
        direction = item.get("direction")
        if direction not in ("debit", "credit"):
            raise ValueError("recurring item direction must be debit or credit")
        event_date = date(start.year, start.month, day)
        while event_date < start:
            event_date = date(event_date.year + (event_date.month == 12), event_date.month % 12 + 1, day)
        while event_date <= start + timedelta(days=days):
            events.setdefault(event_date, []).append((amount if direction == "credit" else -amount, str(item.get("label", "scheduled item"))))
            event_date = date(event_date.year + (event_date.month == 12), event_date.month % 12 + 1, day)
    timeline = []
    low = []
    for event_date in sorted(events):
        for amount, label in events[event_date]:
            balance += amount
            timeline.append({"date": event_date.isoformat(), "item": label, "movement": display_money(amount), "balance": display_money(balance), "classification": "forecast"})
            if balance < threshold:
                low.append({"date": event_date.isoformat(), "projected_balance": display_money(balance), "threshold": display_money(threshold)})
    return {
        "horizon_days": days,
        "opening_balance": display_money(money(data.get("opening_balance"), "opening_balance")),
        "closing_forecast": display_money(balance),
        "events": timeline,
        "low_balance_dates": low,
        "classification": "forecast",
        "caveat": "Only supplied recurring items are included; variable spending and unlisted events are excluded.",
    }


ANALYSERS = {
    "leak_finder": leaks,
    "fee_leakage": fees,
    "category_trends": trends,
    "debt_whatifs": debt,
    "goal_funding": goal,
    "cash_forecast": forecast,
}
