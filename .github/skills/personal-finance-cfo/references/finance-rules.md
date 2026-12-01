# Finance rules and metric definitions

## Evidence hierarchy
1. Official bank/card statement for posted transactions and balances.
2. Official lender statement for principal, interest, fees, and outstanding debt.
3. Official broker/custodian statement for investment transactions and holdings.
4. User-confirmed records and receipts.
5. Email or notification evidence, which may be incomplete or duplicated.
6. Estimates and forecasts, always labelled.

## Money representation
Use integer minor currency units or exact decimal arithmetic; never binary floating point for authoritative amounts. Store an ISO 4217 currency code, preserve original source representation, and do not assume every currency has two decimal places.

## Essential distinctions
- Recognized income is verified external income. Borrowing, internal transfers, asset sales, and refunds are not ordinary earned income.
- Consumption expense is the cost of goods/services consumed under an explicit policy.
- Cash flow is movement into or out of defined accounts. Eliminate confirmed transfers between included owned accounts from consolidated cash flow, while retaining account-level movements.
- Operating surplus = recognized income − consumption expenses. This is not automatically the same as cash saved.
- Savings rate = operating surplus / recognized income × 100, only when recognized income is positive.
- Debt is a liability balance, not the sum of historical EMI debits. Prefer lender-reported principal outstanding.
- Investment purchases allocate cash to assets; they are not consumption expenses. Investment sale proceeds are not capital gains.
- Net worth = supported asset values − supported liability values at a stated valuation date.

## Calculation and data-quality rules
Define transaction date vs posted date and treatment of pending/reversed/cancelled transactions. Use consistent signs and FX assumptions. Exclude confirmed internal transfers from consolidated income and consumption. Do not count card purchases and card settlement as two expenses. Separate loan principal from interest only with evidence. State rounding and FX source/date. Keep actuals separate from projections. Check duplicates, missing fields, invalid dates/currencies, conflicting debit/credit indicators, period mismatches, repeated balance rows, missing pages, sequence gaps, and unexplained balance differences.

Forecasts are not facts. State horizon, assumptions, scheduled obligations, variable-spend assumptions, and uncertainty. Never guarantee a future balance.
