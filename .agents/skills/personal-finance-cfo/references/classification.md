# Transaction classification

## Classification workflow

1. Preserve and inspect the original narration.
2. Determine amount, currency, direction, and transaction status.
3. Identify payment rail separately from economic purpose.
4. Check for known owned accounts, merchants, loans, cards, or recurring rules.
5. Assign transaction type.
6. Assign category/subcategory only when supported.
7. Record evidence, confidence, and review reason.
8. Ask the user when ambiguity materially changes the financial result.

## Confidence states

- confirmed: clear source evidence or user confirmation
- probable: strong but not conclusive evidence
- needs_review: ambiguous or conflicting evidence
- unclassified: insufficient evidence

Never upgrade a probable classification to confirmed merely to make reports appear complete.

## Transaction types and treatment

| Type | Treatment |
|---|---|
| income | Verified external income |
| expense | Consumption expense |
| internal_transfer | Movement between user's own accounts; eliminate in consolidated reports |
| loan_principal | Liability reduction; not consumption |
| loan_interest | Financing cost; expense |
| investment_purchase | Asset allocation; not consumption |
| investment_sale | Asset liquidation; not equivalent to gain |
| refund | Reversal/recovery of an expense |
| credit_card_settlement | Card liability settlement; not a second expense |
| cash_withdrawal | Bank-to-cash movement; classify cash use separately when known |
| fee | Bank/payment/service charge |
| tax | Tax payment; report separately or under an explicit policy |
| adjustment | Documented correction |
| unknown | Insufficient evidence |

## Suggested categories

### Income
Salary; business income; freelance/professional income; interest; dividends; rental income; reimbursements; other verified income.

### Household
Groceries; dining; utilities; internet/mobile; household supplies; rent; maintenance; domestic services.

### Transport
Fuel; public transport; taxi/rideshare; vehicle maintenance; parking; tolls.

### Family and personal
Childcare/education; medical/pharmacy; clothing/personal care; entertainment; gifts/donations; travel/accommodation.

### Financial obligations
Loan interest; bank fees; credit-card fees/interest; insurance; taxes.

### Assets and liabilities
Loan principal; investment contributions; investment withdrawals; internal transfers; credit-card settlement.

## Common classification traps

- UPI is a payment method, not a category.
- ATM cash withdrawal is not automatically an expense.
- Transfers between the user's own accounts are not spending.
- Credit-card bill payment is not a second expense when card purchases are already captured.
- An EMI is not entirely interest or entirely principal.
- FD creation is an asset movement, not consumption.
- Mutual fund or stock purchase is an investment allocation, not consumption.
- Refunds should be linked to the original expense when reliable; otherwise show separately.
- Payment aggregators and UPI handles may identify an intermediary, not the final merchant.
- Salary advances, reimbursements, borrowed money, and asset sales must not be silently classified as salary.
