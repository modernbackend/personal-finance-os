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

## Conservative recurring-charge thresholds

The leak finder groups posted debits by exact merchant/description identity. Named constants in `scripts/_optimise.py` define the complete gates:

- At least **3 occurrences** are required for a normal `possible` candidate. Exactly 2 may be shown only as `low_confidence`.
- Monthly intervals must each be **26–35 days**, weekly intervals **5–9 days**, or annual intervals **330–400 days**. All consecutive intervals must map to the same frequency. Irregular gaps are not recurring evidence.
- Amount variation is capped at **15%** from the median baseline. The sequence must be stable or monotonic (non-decreasing or non-increasing); fluctuating variable spend is rejected. A monotonic price step is reported separately. Amounts are never silently averaged.
- Annualisation uses the detected frequency: monthly × 12, weekly × 365/7, annual × 1. Results are estimated, not guaranteed savings.
- These thresholds intentionally prefer missed candidates over false positives. A two-row candidate remains low confidence even when its dates and amount appear regular.

## Script inputs and output

Each script accepts one JSON object file and prints JSON. Use quoted strings for money. Transaction entries have ISO date, decimal-string amount, direction (debit/credit), and relevant merchant/category/type/fee_type. Exclude internal transfers and card settlements from consumption.

- leak_finder.py: recurrence candidates with frequency, observed intervals, confidence and separately reported price increases.
- fee_leakage.py: fee types bank_charge, late_fee, card_interest, forex_markup, atm_fee.
- category_trends.py: current category spending against continuous calendar-month averages; zero-spend months count as zero. It reports months used and returns unavailable where fewer than 3 calendar months (2 comparison months plus current month) exist.
- debt_whatifs.py: debts with name, balance, annual_rate_percent and monthly_payment; optional `shared_extra_monthly_budget` applies the same extra budget to both strategies. Contractual payments continue and any freed contractual payment rolls into the shared extra pool. Results include estimated payoff months and total interest for highest-rate-first and smallest-balance-first; neither is selected.
- goal_funding.py: target_amount, current_amount, months, optional assumed_annual_return_percent (default 0).
- cash_forecast.py: start_date, days (30/60/90), opening_balance, low_balance_threshold, recurring_items with amount, day_of_month (1–28), direction and label.

Money is retained as exact Decimal through calculations. Currency outputs are rounded to the minor unit and percentages to two places using ROUND_HALF_UP only at presentation time. No intermediate rounding is performed.

Portfolio simulations are estimates, not lender payoff quotations. They assume monthly accrual at the supplied APR and fixed contractual payment, exclude fees/rate changes/contractual restrictions and do not model lender-specific daily-interest rules. Cash forecasts include only supplied recurring items.

## Reporting

Show up to three ranked actions. Label each savings opportunity possible or guaranteed with evidence and annual impact. Compare periods only when formula, currency, coverage and period basis are comparable. Missing history is unavailable, not zero.
