# Changelog

Notable repository changes are recorded here. This project is in early development; entries describe repository changes, not a claim of production readiness.

## Unreleased

### Added
- Seven synthetic behavioural evaluation cases, fixtures, manual host instructions, and a schema/fixture validator. No model runs are recorded yet.
- Regression coverage ensuring Python bytecode is excluded from skill synchronization, ZIP packaging, and installation.

### Changed
- Require decimal strings or `Decimal` values for major-unit conversion; reject plain integers, floats, booleans, scientific notation, and excess precision.
- Document the seven currencies currently supported by the finance-engine conversion and CSV-import path: INR, USD, EUR, GBP, JPY, KWD, and BHD.
- Align release validation gates with skill CI.

### Documentation
- Align README and roadmap with the implemented finance-engine, Agent Skill, validation, and CI scope.
- Document configured installer destinations separately from verified third-party host discovery.
- Clarify that tag-based packaging workflow presence is not evidence of a published release.

## 0.1.0 — Initial foundation

### Added
- Local-first Python/SQLite finance-engine foundation with exact-money helpers, ledger primitives, generic CSV validation/import, provenance, and a JSON CLI foundation.
- Portable Personal Finance CFO Agent Skill with canonical source, generated discovery copies, references, examples, helper scripts, and monthly report template.
- Skill validator, mirror synchronization, automated tests, and GitHub Actions workflows.
- Skill installation and ZIP packaging scripts.
- Project privacy, security, contribution, licensing, and financial disclaimer documentation.

### Limitations
- Bank-specific statement adapters, complete reconciliation workflows, interactive review UX, budgets UI, MCP integration, dashboard, and encrypted backup/restore remain future work.
- External agent discovery/behaviour, vendor account eligibility, marketplace publication, and real-world bank statement compatibility require separate verification.
