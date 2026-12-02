# Changelog

## Unreleased

### Added
- Native Claude Code, Codex and Cursor plugin packaging with a canonical skill source and generated mirrors.
- Standard-library plugin manifest validation and fixture-backed positive/negative tests.
- Codex skill metadata and host-specific installation/update/removal guidance.

### Changed
- Personal Finance CFO skill metadata version is 0.3.2; plugin versions are validated against this single source.
- Skill synchronization now generates the Cursor plugin mirror and includes `agents/openai.yaml` in all mirrors.
- Claude Code strict plugin validation is added to CI; live host installation remains a manual verification step.


### Fixed
- Rebuilt the eight optimisation behavioural cases as runnable, fixture-backed evals using the baseline schema; removed the duplicate secondary eval set.
- Tightened recurring-charge detection with named interval, occurrence and amount-stability thresholds; irregular purchases no longer become annualised subscription candidates.
- Included zero-spend months in category averages and made insufficient history explicitly unavailable.
- Rounded displayed currency and percentage values with ROUND_HALF_UP while retaining full Decimal precision internally.
- Added shared-extra-budget portfolio simulations for avalanche and snowball debt strategies, with freed payments rolled forward and no strategy recommendation.
- Screened profile string values for long digit runs and UPI-style handles; corrected the card-bank fixture to contain only the settlement.

### Changed
- Personal Finance CFO skill metadata version is 0.3.1.
- Updated the synthetic README example to three monthly rows with a separately reported price increase.
- Documented recurrence thresholds and display rounding.

### Limitations
- All fixtures and identifiers are synthetic; no real statements or personal financial data were used.
- Portfolio estimates assume monthly interest accrual and supplied fixed payments/APRs; they exclude fees, rate changes, contractual restrictions and lender-specific calculation conventions.
- Cash forecasts include only supplied recurring items; variable spending and unlisted obligations are excluded.
- Behavioural eval definitions are runnable but no LLM evaluation run is claimed.
