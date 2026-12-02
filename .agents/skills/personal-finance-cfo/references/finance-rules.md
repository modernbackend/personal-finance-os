# Finance rules and canonical definitions

## Evidence hierarchy

1. Official bank/card statement for posted transactions and balances.
2. Official lender statement for principal, interest, fees, and outstanding debt.
3. Official broker/custodian statement for investment transactions and holdings.
4. User-confirmed records and receipts.
5. Email or notification evidence, which may be incomplete or duplicated.
6. Estimates and forecasts, always labelled.

## Canonical terminology

- **Recognized income:** external income accepted under the selected reporting
  policy and supported by source evidence. Borrowing, internal transfers,
  asset-sale proceeds, and refunds are not ordinary earned income.
- **`loan_principal`:** the portion of a loan repayment that reduces the
  outstanding liability. It is not a consumption expense.
- **Classification confidence:** use exactly `confirmed`, `probable`,
  `needs_review`, or `unclassified`. `probable` describes classification
  confidence only.
- **Transfer match state:** use exactly `matched`, `candidate`, `unmatched`, or
  `excluded`. These states describe transfer matching, not classification
  confidence.
- **Consumption expense:** the cost of goods or services consumed under an
  explicit reporting policy.
- **Cash flow:** movement into or out of defined accounts. Eliminate confirmed
  transfers between included owned accounts from consolidated cash flow while
  retaining account-level movements.

## Money representation

Use integer minor currency units or exact decimal arithmetic; never binary
floating point for authoritative amounts. Store an ISO 4217 currency code,
preserve the original source representation, and do not assume every currency
has two decimal places. Reject unsupported currencies and excess decimal
precision rather than silently rounding.

## Metric rules

- Operating surplus = recognized income − consumption expenses. It is not
  automatically the same as cash saved.
- Savings rate = operating surplus / recognized income × 100, only when
  recognized income is positive.
- Debt is a liability balance, not the sum of historical EMI debits. Prefer
  lender-reported outstanding principal.
- Investment purchases allocate cash to assets; they are not consumption
  expenses. Investment sale proceeds are not capital gains.
- Net worth = supported asset values − supported liability values at a stated
  valuation date.

## Calculation and data-quality rules

Define transaction date vs posted date and treatment of pending, reversed, and
cancelled transactions. Use consistent signs and FX assumptions. Exclude
confirmed internal transfers from consolidated income and consumption. Do not
count card purchases and card settlement as two expenses. Separate
`loan_principal` from interest only with evidence. State rounding and FX
source/date. Keep actuals separate from projections.

Check duplicates, missing fields, invalid dates/currencies, conflicting
debit/credit indicators, period mismatches, repeated balance rows, missing
pages, sequence gaps, and unexplained balance differences. Forecasts are not
facts: state horizon, assumptions, scheduled obligations, variable-spend
assumptions, and uncertainty. Never guarantee a future balance.
