# Finance rules and metric definitions

## Evidence hierarchy

Use the most relevant authoritative evidence for the question:
1. Official bank or card statement for posted transactions and balances.
2. Official lender statement for principal, interest, fees, and outstanding debt.
3. Official broker/custodian statement for investment transactions and holdings.
4. User-confirmed records and receipts.
5. Email or notification evidence, which may be incomplete or duplicated.
6. Estimates and forecasts, always labelled.

Different sources may cover different periods or purposes. Do not treat a source as authoritative outside its scope.

## Money representation

- Use integer minor currency units (paise for INR) or exact decimal arithmetic.
- Never use binary floating point for authoritative financial amounts.
- Store an ISO 4217 currency code.
- Currency minor-unit scales vary; do not assume every currency has two decimal places.
- Preserve original source amount and representation.

## Source transaction fields

At minimum retain:
- stable internal transaction ID
- account ID/alias
- transaction date and posted date when available
- original description and normalized description
- amount, currency, and debit/credit direction
- transaction status
- transaction type, category, and subcategory
- merchant/payee where evidenced
- payment method
- source/import ID and source row/reference
- classification status, rationale, and timestamps

## Essential distinctions

### Income
External income recognized under an explicitly stated policy. Borrowing, internal transfers, asset sales, and refunds are not ordinary earned income.

### Consumption expense
Cost of goods/services consumed in the period, plus fees, taxes, or interest where explicitly included in the reporting policy.

### Cash flow
Money moving into or out of defined accounts. Eliminate confirmed transfers between included owned accounts from consolidated cash flow, while retaining account-level movements.

### Operating surplus
Recognized income minus consumption expenses. This is not automatically the same as cash saved.

### Savings rate
Operating surplus / recognized income × 100, when recognized income is positive. State the definition. If income is zero or negative, do not calculate a misleading percentage.

### Debt
Outstanding debt is a liability balance, not the sum of historical EMI debits. Prefer lender-reported principal outstanding. A calculated amortization balance must be labelled calculated and include its assumptions.

### Investment
Investment purchases allocate cash to assets; they are not consumption expenses. Investment sale proceeds are not the same as capital gains. Gains require cost-basis and valuation evidence.

### Net worth
Supported asset values minus supported liability values at a stated valuation date. Avoid double-counting assets and disclose stale or estimated valuations.

## Calculation rules

- Define transaction date versus posted date.
- Define handling of pending, reversed, and cancelled transactions.
- Use consistent signs and currency conversion assumptions.
- Exclude confirmed internal transfers from consolidated income and consumption.
- Do not count card purchases and card settlement as two expenses.
- Separate loan principal from interest only when evidence supports the split.
- State rounding and FX rates/source/date when multiple currencies are involved.
- For averages, disclose number of months and treatment of partial periods.
- Keep actuals separate from projections.

## Data quality checks

Check for duplicates, missing fields, invalid dates/currencies, conflicting debit/credit indicators, statement-period mismatches, repeated balance rows, missing pages, sequence gaps, and unexplained balance differences.

## Forecasting

Forecasts are not facts. State horizon, assumptions, scheduled obligations, variable-spend assumptions, and uncertainty. Use scenarios when uncertainty is material. Never guarantee a future balance.
