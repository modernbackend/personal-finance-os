# Finance rules and canonical definitions

## Evidence and money

Prefer posted bank/card statements, lender statements, custodian statements, user-confirmed records, then incomplete notifications. Preserve source rows and provenance. Use integer minor units or exact Decimal; never binary float, silent rounding or guessed FX. India/INR is the default. Existing supported currencies remain INR, USD, EUR, GBP, JPY, KWD and BHD. Preserve exact decimal precision internally; round only for display.

Keep full Decimal precision internally and round only for display. Use ROUND_HALF_UP to round currency to that currency's minor unit and percentages to two decimal places. Never feed display-rounded values back into calculations.

Label every figure actual, calculated, estimated or forecast. Do not mix periods/currencies without disclosed conversion source and date. Internal transfers, card settlements, refunds, principal repayments and investment allocations are not ordinary consumption.

## Canonical health-check formulas

Use these definitions consistently.

1. **Savings rate** = (recognised income − consumption expenditure) / recognised income × 100. Use positive, period-matched recognised income. Exclude confirmed own-account transfers, borrowing and asset-sale proceeds. Zero/missing income means unavailable.
2. **Emergency-fund months** = eligible liquid assets / essential monthly spending. Liquid assets are accessible cash/savings net of restricted or pledged amounts. Essential monthly spending is a recent representative monthly average or user-confirmed budget; state which. Zero/missing denominator means unavailable.
3. **Loan-payment share of income** = monthly contractual loan payments / monthly net income × 100. State whether principal and interest are included. Non-positive/missing income means unavailable.
4. **Fixed-cost ratio** = monthly recurring essential and committed fixed costs / monthly net income × 100. Do not double-count loan payments if already in fixed costs; disclose taxonomy. Non-positive/missing income means unavailable.
5. **Credit-card interest and fees paid** = sum of posted card-interest entries and posted card-fee entries in the period. Report separately as actuals. Do not infer charges from APR or outstanding balance.
6. **Net worth** = supported assets at a stated valuation date minus supported liabilities at that date. **Net-worth trend** = current net worth minus previous-period net worth; percentage change is unavailable if previous net worth is zero or negative. Disclose coverage and valuation basis.

Rule-of-thumb benchmarks (for example, a 3–6 month emergency reserve) are editable context, not verdicts.

## Priority for the next unit of money

1. Essentials and minimum contractual payments.
2. Starter cash buffer.
3. High-interest debt.
4. Emergency fund.
5. Material insurance coverage gaps.
6. Tax-advantaged accounts and employer schemes.
7. User-defined goals.
8. Low-interest debt prepayment versus investing: show scenarios, liquidity effects, uncertainty, fees/tax flags and opportunity costs. Do not decide.

Each recommended action states evidence/source and period, annual impact and its label, effort, reversibility, and whether confirmation is required. Rank no more than three using transparent impact/effort reasoning. Never imply estimated savings are guaranteed.

## Script contracts

Run scripts; do not calculate mentally. Each accepts JSON, emits JSON, sends errors to stderr with non-zero exit, and supports --help. Monetary inputs are quoted decimal strings; retain supplied decimal precision and round only for display.

- leak_finder.py: conservative recurring debit candidates with named interval, occurrence and amount-stability thresholds. Frequency-specific annualisation is estimated.
- fee_leakage.py: posted bank charges, late fees, card interest, forex markup and ATM fees.
- category_trends.py: current category spending against continuous monthly averages; zero-spend months count as zero and too little history is unavailable.
- debt_whatifs.py: highest-rate-first and smallest-balance-first shared-budget simulations, with estimated payoff months and total interest. Never select a strategy or infer lender terms.
- goal_funding.py: monthly amount from target less current funding over months; 0% return default. Non-zero return is a user-supplied estimate, not guaranteed.
- cash_forecast.py: 30/60/90-day supplied recurring credits/bills/loan payments; flag dates below user's threshold. Variable spending/unlisted events are excluded.

Reject malformed dates and invalid/non-finite amounts. Do not round intermediate values or discard supplied decimal precision. Forecasts are not guarantees. Separate principal from interest only with lender evidence.

## Safety and consent

General education and trade-offs only. Never shame, push products or take financial actions. Never initiate payments, transfers, trades, applications, policy changes or cancellations. Never request credentials or full account numbers. Local profile changes require preview and explicit approval before writing. Profiles exclude credentials/full account numbers. Flag tax-relevant questions; do not calculate tax. Do not name securities, funds, insurance products or providers. For individual investment advice in India, refer to a SEBI-registered investment adviser.
