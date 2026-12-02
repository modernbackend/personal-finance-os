# Optimisation workflow

## First-run intake

Ask briefly, without account identifiers:
1. Is income stable, variable, seasonal or changing?
2. How many dependants and major near-term obligations?
3. What are the main goals, target amounts and dates?
4. What insurance coverage exists? Ask for type and broad adequacy, never policy numbers.
5. What debts exist (type, approximate balance, APR, minimum payment, remaining term)? Request lender statements for precise modelling.
6. What starter-buffer amount feels comfortable, and what minimum balance should not be crossed?

Do not block a factual statement audit if the user declines. Mark personalisation as limited.

## Action ranking

Use the priority order in finance-rules.md. Within a tier, rank by evidenced annual impact relative to effort, while showing reversibility and confirmation needs. Each action includes evidence (source/date/period/reference/confidence), annual impact and label, effort, reversibility, and confirmation required. "Possible" savings are unconfirmed. "Guaranteed" is reserved for contractual fees already avoided or completed evidenced reductions; a cancellation opportunity is never guaranteed.

## Script inputs

Each script accepts one JSON object file and prints JSON. Use quoted strings for money. Transaction entries have ISO date, decimal-string amount, direction (debit/credit), and relevant merchant/category/type/fee_type. Exclude internal transfers and card settlements from consumption.

- leak_finder.py: recurring merchant/description patterns and amount changes.
- fee_leakage.py: fee types bank_charge, late_fee, card_interest, forex_markup, atm_fee.
- category_trends.py: average_months (default 3) and category transactions over at least two months.
- debt_whatifs.py: debts with name, balance, annual_rate_percent and monthly_payment.
- goal_funding.py: target_amount, current_amount, months, optional assumed_annual_return_percent (default 0).
- cash_forecast.py: start_date, days (30/60/90), opening_balance, low_balance_threshold, recurring_items with amount, day_of_month (1–28), direction and label.

Cash forecasts include only supplied recurring items. The debt tool returns priority order and baseline estimates, not a consolidated lender amortisation schedule. Exact prepayment savings/term effects remain unavailable unless lender terms and assumptions support them.

## Reporting

Show up to three ranked actions. Label each savings opportunity possible or guaranteed with evidence and annual impact. Compare periods only when formula, currency, coverage and period basis are comparable. Missing history is unavailable, not zero.
