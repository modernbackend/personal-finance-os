# Personal Finance OS (PFOS)

A local-first, privacy-first personal finance system with deterministic calculations, an auditable SQLite ledger, and portable AI-agent skills.

## Personal Finance CFO skill

The cross-LLM CFO skill is available at:

- [Personal Finance CFO — SKILL.md](.agents/skills/personal-finance-cfo/SKILL.md)
- [Finance rules and metric definitions](.agents/skills/personal-finance-cfo/references/finance-rules.md)
- [Transaction classification](.agents/skills/personal-finance-cfo/references/classification.md)
- [Reconciliation procedures](.agents/skills/personal-finance-cfo/references/reconciliation.md)
- [CFO reporting guide](.agents/skills/personal-finance-cfo/references/reporting.md)
- [Cross-LLM installation](docs/INSTALLATION.md)

An earlier general PFOS skill remains at `.agents/skills/personal-finance/` for compatibility.

## Principles

- Private financial data stays local by default.
- Money is stored as integer minor units or exact decimals, never binary floating point.
- Transfers between a user's own accounts are not income or consumption expenses.
- Credit-card purchases and card settlements are not double-counted.
- Loan principal and interest are separated only when evidence supports the split.
- Imports preserve provenance and flag duplicates for review.
- The LLM explains and assists; deterministic code owns authoritative arithmetic.
- Examples, fixtures, and public issues use synthetic data only.
- No autonomous payments, transfers, trades, or account changes.

## Current status

The repository contains the portable CFO skill, finance rules, classification and reconciliation policies, reporting guidance, installation instructions, and an initial Python money helper. The SQLite ledger, import pipeline, CLI, and automated tests are still under development. Do not assume those features are complete until implemented and tested.

## Planned finance engine

The target local database is SQLite. The intended engine will support:
- account and transaction ledger
- CSV/XLSX import with provenance and duplicate detection
- deterministic category and cash-flow calculations
- transfer and card reconciliation
- budgets, liabilities, and investments
- monthly CFO reports
- local backup and restore

## Privacy and security

This is a public repository. **Never commit real bank statements, transaction exports, SQLite databases, account identifiers, credentials, or private reports.** Keep personal financial data outside the repository. See [PRIVACY.md](PRIVACY.md) and [SECURITY.md](SECURITY.md).

## Installation

See [docs/INSTALLATION.md](docs/INSTALLATION.md). Skill discovery paths and tool permissions differ between ChatGPT/Codex, Claude, Gemini, Cursor, and other agents. The skill is portable Markdown; integrations are platform-specific.

## Development

The project targets Python 3.11+. See `pyproject.toml` for dependencies and scripts. The CLI entry point is planned and should not be considered usable until its implementation and tests are merged.

## License

Apache License 2.0. See [LICENSE](LICENSE).
