# Transaction classification

## Workflow
1. Preserve and inspect original narration.
2. Determine amount, currency, direction, and status.
3. Identify payment rail separately from economic purpose.
4. Check known owned accounts, merchants, loans, cards, or recurring rules.
5. Assign transaction type and category only when supported.
6. Record evidence, confidence, and review reason.
7. Ask the user when ambiguity materially changes the financial result.

## Confidence states
- confirmed: clear source evidence or user confirmation
- probable: strong but not conclusive evidence
- needs_review: ambiguous or conflicting evidence
- unclassified: insufficient evidence

Never upgrade probable to confirmed merely to make reports appear complete.

## Transaction types
| Type | Treatment |
|---|---|
| income | Verified external income |
| expense | Consumption expense |
| internal_transfer | Movement between owned accounts; eliminate in consolidated reports |
| loan_principal | Liability reduction; not consumption |
| loan_interest | Financing cost; expense |
| investment_purchase | Asset allocation; not consumption |
| investment_sale | Asset liquidation; not equivalent to gain |
| refund | Reversal/recovery of an expense |
| credit_card_settlement | Card liability settlement; not a second expense |
| cash_withdrawal | Bank-to-cash movement; classify cash use separately when known |
| fee | Bank/payment/service charge |
| tax | Tax payment; report separately or under explicit policy |
| adjustment | Documented correction |
| unknown | Insufficient evidence |

## Common traps
UPI is a payment method, not a category. ATM withdrawal is not automatically an expense. Own-account transfers are not spending. Card bill payment is not a second expense if purchases are captured. EMI is not entirely interest or principal. FD creation and investment purchases are asset movements, not consumption. Refunds should be linked to the original expense when reliable. Payment aggregators may identify an intermediary rather than final merchant. Borrowed money, reimbursements, and asset sales are not silently classified as salary.
