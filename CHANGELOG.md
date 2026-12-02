# Changelog

## Unreleased

### Added
- CFO optimisation layer: deterministic health-check formulas, action-priority framework, recurring/fee leakage, category trends, debt and goal scenarios, and 30/60/90-day cash forecasts.
- Local profile preview/approval workflow with sensitive-field rejection and prior-period metrics design.
- Separate optimisation report template; existing monthly audit template remains unchanged.
- Synthetic optimisation behavioural cases. No LLM evaluation results are recorded.

### Changed
- Personal Finance CFO skill metadata version is 0.3.0.
- Expanded India-first safety boundaries, first-run intake and evidence/impact/effort/reversibility/confirmation requirements.
- README now includes synthetic demo and Claude.ai / Claude Code quick starts.

### Limitations
- No real statements or personal financial data were used.
- Debt prepayment estimates assume constant APR/payment and exclude lender fees, rate resets and contractual restrictions.
- Forecasts include only supplied recurring items; variable spending and unlisted obligations are excluded.
- Behavioural evals are specifications only; no model runs are recorded.
- External host compatibility remains unverified.
