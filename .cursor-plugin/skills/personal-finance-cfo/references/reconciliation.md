# Reconciliation procedures

## Imports and duplicate detection

Retain source file fingerprint or stable import ID, source account, statement
period, import timestamp, parser version, row count, and rejected-row count.
Use source transaction IDs when available. Otherwise create duplicate
candidates using account, date, amount, direction, normalized narration, and
source context. Identical recurring payments may be legitimate; do not silently
delete candidates.

## Internal transfers

A confirmed transfer requires evidence that both accounts belong to the user
and corroboration from amount, currency, date/time, reference/UTR, narration,
or known relationship. Use only the transfer match states defined in
[finance-rules.md](finance-rules.md). Eliminate both sides from consolidated
totals only when the transfer is matched. Keep account-level movements visible.

## Credit cards

Record card purchases as expenses on purchase date; bank payment to card as
liability settlement. Match settlement to card credit/payment. Do not count
both purchases and settlement as consumption. Reconcile refunds, reversals,
fees, interest, and cash advances separately. If purchase-level data is
unavailable, disclose that bill payment cannot reliably be categorized as
itemised spending.

## Statement balances

Where opening balance, credits, debits, and closing balance are supplied,
calculate expected closing using the statement sign convention. Report
opening, credits, debits, expected closing, reported closing, difference, and
known timing/pending items. Never invent an adjustment to force zero
difference.

## Loans

Use lender statements for opening principal, principal repaid, interest,
fees/penalties, disbursements, and closing principal. A bank debit equal to an
EMI does not prove its split. Without lender evidence, mark the split unknown
or calculate from a verified schedule with assumptions disclosed.

## Reconciliation states

- `reconciled`: evidence and balances agree under documented rules.
- `partially_reconciled`: some records/accounts remain unresolved.
- `unreconciled`: material differences or missing evidence.
- `not_applicable`: supplied data does not permit reconciliation.

State exact accounts/date ranges checked, unmatched items, and unresolved
differences.
