# Reconciliation procedures

## Objectives

Verify completeness and consistency of transaction records against source statements. Similar amounts alone do not establish a match.

## Import idempotency and duplicate detection

For every import, retain source file fingerprint or stable import ID, source account, statement period, import timestamp, parser version, row count, and rejected-row count.

Use source transaction IDs when available. Otherwise create duplicate candidates using account, date, amount, direction, normalized narration, and source context. Identical recurring payments may be legitimate; do not silently delete candidates.

## Internal transfers

A confirmed internal transfer requires evidence that both accounts belong to the user and corroboration from amount, currency, date/time, reference/UTR, narration, or known account relationship. Allow for documented fees or split transfers.

Track status as matched, probable, unmatched, or excluded. Eliminate both sides from consolidated totals only when confirmed. Keep both account-level movements visible.

## Credit cards

- Record card purchases as expenses according to the purchase date.
- Record the bank payment to the card as a liability settlement.
- Match the settlement to the card account credit/payment.
- Do not count both purchases and settlement as consumption.
- Reconcile refunds, reversals, fees, interest, and cash advances separately.
- If purchase-level data is unavailable, disclose that a bill payment cannot be reliably categorized as itemized spending.

## Statement balances

Where opening balance, credits, debits, and closing balance are supplied, calculate expected closing balance using the statement's sign convention. Compare with reported closing balance.

Report opening balance, credits, debits, expected closing, reported closing, difference, and known timing/pending items. Never invent an adjustment to force a zero difference.

## Loans

Use lender statements for opening principal, principal repaid, interest, fees/penalties, disbursements, and closing principal. A bank debit equal to an EMI does not prove its principal/interest split. If lender evidence is missing, mark the split unknown or calculate from a verified schedule with assumptions disclosed.

## Reconciliation states

- reconciled: evidence and balances agree under documented rules
- partially_reconciled: some records/accounts remain unresolved
- unreconciled: material differences or missing evidence
- not_applicable: supplied data does not permit reconciliation

Always state exact accounts and date ranges checked, plus unmatched items and unresolved differences.
