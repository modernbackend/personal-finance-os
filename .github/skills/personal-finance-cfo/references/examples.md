# Synthetic Indian bank narration examples

All identifiers, names, and amounts below are fictional. These examples show
conservative handling; narration alone does not establish facts that require
user confirmation.

| narration | type | category | status | reason |
|---|---|---|---|---|
| `UPI-SWIGGY-ORDER-8841@YBL` | `expense` | food_delivery | `probable` | Merchant-style VPA and narration indicate a food-order payment; confirm merchant mapping if the statement is ambiguous. |
| `UPI-RAHULK-7788@OKAXIS` | `unknown` | unclassified | `needs_review` | A person's VPA does not prove whether this is a purchase, gift, reimbursement, or transfer. |
| `NEFT/SELF/XXXX1234/UTR000001` | `internal_transfer` | own_account_transfer | `needs_review` | Do not eliminate from consolidated totals until both source and destination accounts are confirmed as owned. |
| `CC PAYMENT XXXX1234` | `credit_card_settlement` | card_liability_payment | `confirmed` | Treat as liability settlement, not a second consumption expense; match to the card account where available. |
| `ATM WDL 000123 PUNE` | `cash_withdrawal` | cash_withdrawal | `probable` | This is a bank-to-cash movement; final cash spending is unknown until supported by cash records. |
| `ACH/HOME LOAN EMI/LN00123` | `unknown` | loan_repayment_unallocated | `needs_review` | The EMI debit alone does not support a `loan_principal` and interest split; obtain the lender statement. |
| `SALARY CREDIT/ACME SAMPLE LTD` | `income` | salary | `probable` | Salary-like narration supports the classification, but verify payer and period before treating it as recognized income. |
| `UPI-REFUND-SWIGGY-ORDER-8841` | `refund` | linked_purchase_refund | `probable` | Link to the earlier purchase only when amount, merchant, reference, and timing support the relationship. |
| `FD BOOKING/XXXX5678` | `investment_purchase` | fixed_deposit | `probable` | FD creation moves cash into a deposit asset; do not classify it as consumption. |
| `NACH RTN CHG/BANK FEE` | `fee` | bank_charges | `probable` | Narration indicates a bank charge; verify the charge type and whether it was reversed. |
