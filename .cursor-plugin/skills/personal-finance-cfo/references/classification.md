# Transaction classification

## Workflow
1. Preserve and inspect the original narration.
2. Determine amount, currency, direction, and transaction status.
3. Identify the payment rail separately from economic purpose.
4. Check known owned accounts, merchants, loans, cards, and recurring rules.
5. Assign transaction type and category only when supported.
6. Record evidence, confidence, and review reason.
7. Ask the user when ambiguity materially changes the financial result.

Use only the classification confidence states defined in
[finance-rules.md](finance-rules.md). Never upgrade an uncertain item merely to
make a report appear complete.

## Transaction types

| Type | Treatment |
|---|---|
| income | Recognized income under the selected policy |
| expense | Consumption expense |
| internal_transfer | Movement between owned accounts; eliminate in consolidated reports only when ownership and match are confirmed |
| loan_principal | Liability reduction; not consumption |
| loan_interest | Financing cost; expense |
| investment_purchase | Asset allocation; not consumption |
| investment_sale | Asset liquidation; not equivalent to gain |
| refund | Reversal or recovery of an expense |
| credit_card_settlement | Card liability settlement; not a second expense |
| cash_withdrawal | Bank-to-cash movement; classify cash use separately when known |
| fee | Bank, payment, or service charge |
| tax | Tax payment; report separately or under an explicit policy |
| adjustment | Documented correction |
| unknown | Insufficient evidence |

## Common traps

UPI is a payment method, not a category. ATM withdrawal is not automatically
consumption. Own-account transfers are not income or spending. A card bill
payment is not a second expense when card purchases are captured. An EMI is not
entirely interest or principal. FD creation and investment purchases are asset
movements, not consumption. Link refunds to the original expense when reliable.
Payment aggregators may identify an intermediary rather than the final
merchant. Borrowed money, reimbursements, and asset sales are not silently
classified as salary.
