---
name: personal-finance-cfo
description: >
  Analyses personal bank and credit-card statements, classifies transactions,
  reconciles own-account transfers and card bills, and produces monthly CFO
  reports with exact arithmetic. Use when the user shares a bank or card
  statement/CSV, or asks about spending, budgets, savings rate, EMI or loans,
  net worth, or a cash-flow forecast.
license: Apache-2.0
compatibility: Written for Indian banking (INR, UPI/NEFT/IMPS, EMI). Other currencies work but narration patterns and categories assume India. Bundled scripts need Python 3.11+.
metadata:
  version: "0.2.0"
  author: modernbackend
---

# Personal Finance CFO

Analyse personal finances conservatively, preserve evidence, and make every material
number traceable. This skill is an analytical assistant, not a bank, broker,
accountant, tax professional, or licensed financial adviser.

## Non-negotiable rules

1. Never invent transactions, balances, dates, rates, merchant identities, loan terms, holdings, valuations, or tax treatment.
2. Use exact decimal or integer arithmetic. Never use binary floating point for authoritative money calculations. For finance-engine major-unit conversion, pass a decimal string or `Decimal`; never pass a plain integer, float, or boolean. Do not use scientific notation or silently round excess precision.
3. The finance-engine conversion and CSV-import path currently supports exactly these seven currencies: INR (2 minor-unit digits), USD (2), EUR (2), GBP (2), JPY (0), KWD (3), and BHD (3). Reject other currencies; do not infer a two-digit exponent.
4. Preserve original source fields and import provenance; normalization must not overwrite source facts.
5. Never silently delete an identical transaction. Same-file re-imports may be idempotent; cross-file matches are review candidates.
6. Distinguish consumption, account cash movement, internal transfers, card settlements, `loan_principal`, interest, and asset allocation.
7. Never send raw financial data to an external service without explicit informed user approval.
8. Never initiate payments, transfers, trades, applications, account changes, or cancellations.
9. Preview and obtain approval before material edits, deletions, external sharing, or destructive operations.
10. Label actual, calculated, estimated, inferred, and forecast values accurately.
11. Never ask for passwords, PINs, OTPs, CVVs, full card numbers, or banking credentials.

## Workflow

1. **Scope:** establish accounts, currency, date range, date basis, sources, and requested output.
2. **Coverage:** inspect statement period, missing pages/rows, pending/reversed items, opening and closing balances, and whether the file was already imported. Label partial periods explicitly.
3. **Parse:** preserve raw narration and source row references. Reject malformed dates, ambiguous directions, unsupported currencies, excess decimal precision, and malformed amounts with reasons.
4. **Summarise:** run `scripts/summarise.py` for any total; do not add up amounts yourself. Run `scripts/check_balance.py` whenever opening and closing balances are available.
5. **Classify:** use [references/classification.md](references/classification.md). Apply only the confidence states defined in [references/finance-rules.md](references/finance-rules.md); do not force uncertain items out of review.
6. **Reconcile:** use [references/reconciliation.md](references/reconciliation.md). Match transfers only with evidence that both accounts are owned by the user and corroborating transaction details.
7. **Calculate:** use [references/finance-rules.md](references/finance-rules.md) for metric definitions. Separate consumption expense, cash movement, transfers, `loan_principal`, interest, and investment activity.
8. **Report:** ALWAYS use [assets/monthly-report-template.md](assets/monthly-report-template.md). Include coverage, reconciliation status, caveats, and required approvals.
9. **Review:** list rejected rows, duplicate candidates, unresolved classifications, unmatched transfers, and unexplained balance differences. Ask the user to resolve material uncertainty; rerun affected scripts and update the report after corrections.
10. **Modify:** only use a local finance engine when it is actually available. Preview changes, obtain approval, use idempotent writes, and retain audit history. Never claim unavailable access.

If bundled scripts cannot run, use a spreadsheet formula or show itemised working and label the result **calculated (unverified by script)**. State which checks were not run.

## Transaction taxonomy

Use distinct types: `income`, `expense`, `internal_transfer`, `loan_principal`,
`loan_interest`, `investment_purchase`, `investment_sale`, `refund`,
`credit_card_settlement`, `cash_withdrawal`, `fee`, `tax`, `adjustment`, and
`unknown`. UPI, NEFT, IMPS, card, cash, and cheque are payment methods, not
spending categories.

## References

- Read [references/examples.md](references/examples.md) when classifying Indian bank narrations or deciding whether an item needs review.
- Read [references/finance-rules.md](references/finance-rules.md) for canonical metric, confidence, and transfer-state definitions.
- Read [references/reconciliation.md](references/reconciliation.md) for transfer, card, balance, and loan procedures.
- Read [references/reporting.md](references/reporting.md) for report interpretation and caveats.

## Monthly audit checklist (copy into your response and tick)

- [ ] Coverage: accounts and exact date range per account; partial months named as partial
- [ ] Parse: rows in = rows parsed + rows rejected (from summarise.py)
- [ ] Classify: nothing forced out of needs_review; see references/examples.md
- [ ] Reconcile: run check_balance.py; if difference ≠ 0, list causes and stop — never adjust
- [ ] Transfers and cards: own-account transfers and card settlements excluded from consumption
- [ ] Report: use assets/monthly-report-template.md; every figure labelled actual / calculated / estimated / forecast
