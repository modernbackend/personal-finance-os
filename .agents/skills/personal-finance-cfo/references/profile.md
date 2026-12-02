# Local profile and month-to-month continuity

Use finance-profile.json in the user's chosen private working directory. It is optional local state, not cloud storage. It may contain goals (label, target, date, funded amount), budgets (category, limit, currency), owned-account rules using aliases only, editable thresholds, and prior-period metrics (period, coverage, formula version, value, currency, source status).

Never store statements, raw transaction rows, passwords, PINs, OTPs, CVVs, full card/account numbers, UPI IDs or credentials. Use synthetic aliases.

## Preview, approval and write

1. Read only from the user-selected local path.
2. Prepare the complete proposed JSON and show its diff/preview.
3. Obtain explicit approval to save. Analysis/report approval is not profile-write approval.
4. Validate schema and reject sensitive-looking keys and values: credential-related keys, long digit runs of 8 or more digits, and UPI-style handles such as `name@bank`. These checks apply recursively to every profile string. Do not store real account, card or UPI identifiers; benign aliases remain allowed.
5. Write atomically to a temporary file in the same directory and preserve a prior copy before replacement.
6. Confirm only local path and save result. Never claim remote persistence.

If approval is absent, do not write. Keep the proposal in the current conversation only.

## Period comparison

Compare only when formula, currency, account coverage and period basis match. Show absolute and percentage changes where defined and explain coverage changes. Goal progress = funded amount / target × 100 for positive target; show remaining amount and target date. Do not infer funding from unsupported transfers.
