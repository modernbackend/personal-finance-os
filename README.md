# Personal Finance OS (PFOS)

A local-first personal finance manager with an AI CFO layer. PFOS prioritizes reliable transaction capture, review, reconciliation, and auditable reporting before advanced automation.

## Project status

PFOS is an early-stage foundation, not a finished personal finance application. The repository currently contains a Python/SQLite finance-engine foundation and a portable Personal Finance CFO Agent Skill.

**Implemented in the repository**
- SQLite schema and ledger primitives, exact-money helpers, generic CSV validation/import, duplicate-candidate detection, source provenance, and a JSON CLI foundation.
- A canonical Personal Finance CFO skill with classification, reconciliation, reporting guidance, examples, scripts, and a monthly report template.
- Skill validation, mirror synchronization, Python tests, and GitHub Actions workflows for the skill and finance engine.
- Installation and ZIP-packaging scripts for the skill.
- Seven synthetic behavioural evaluation cases with fixtures, manual execution guidance, and schema/fixture validation; no LLM evaluation results have been recorded.

**Not yet implemented or independently verified**
- Bank-specific adapters, interactive transaction review, complete account reconciliation, budgets UX, dashboards, MCP integrations, and encrypted backup/restore.
- End-to-end compatibility/discovery on every listed AI assistant, vendor account tier, editor, or version. Repository paths and installer behaviour are documented; successful discovery by each host is not guaranteed.
- Production readiness for real financial records. Use synthetic fixtures for development and test data.

## Portable Personal Finance CFO skill

The single maintained Agent Skill source is `.agents/skills/personal-finance-cfo/`. Generated discovery copies are maintained at `.claude/skills/` and `.github/skills/`.

Preview installation for all configured agents:

```bash
python3 scripts/install_skill.py --agent all --scope user --dry-run
```

Install globally (user scope) or into the current project:

```bash
python3 scripts/install_skill.py --agent all --scope user
python3 scripts/install_skill.py --agent all --scope project
```

See [installation](docs/INSTALLATION.md) and [distribution/release guidance](docs/DISTRIBUTION.md) for destination mappings and compatibility caveats.

## Product direction

**PFOS is an expense manager and auditable household finance system first; the AI CFO is the analysis layer, not the database.**

1. Import or enter transactions.
2. Validate, deduplicate, and preserve provenance.
3. Categorize deterministically and send ambiguous items to review.
4. Reconcile accounts, transfers, and card statements.
5. Track budgets and recurring commitments.
6. Generate cash-flow, debt, savings, and net-worth reports.
7. Let an AI assistant explain numbers using read-only tools by default.

## Financial integrity

- Money uses integer minor units, never binary floating point.
- Major-unit conversion accepts decimal strings or `Decimal` values only; plain integers, floats, booleans, scientific notation, and excess decimal precision are rejected rather than guessed or rounded.
- The finance-engine conversion helper and CSV importer currently support seven currencies: INR (2 minor-unit digits), USD (2), EUR (2), GBP (2), JPY (0), KWD (3), and BHD (3). This is a deliberately limited implementation list, not a claim of support for every ISO 4217 currency.
- Amount magnitude and debit/credit direction are separate.
- Internal transfers are not income or consumption expenses.
- Card purchases and settlements must not be double-counted.
- Loan principal and interest are separated only with evidence.
- Imports preserve source provenance and rejected rows.
- Ambiguous classifications remain unclassified or require review.
- No autonomous payments, transfers, trades, or account changes.

## Development and verification

Requires Python 3.11+. Install development tools and run the local checks:

```bash
python3 -m pip install -e ".[dev]"
python3 scripts/sync_skills.py
python3 scripts/validate_skill.py
python3 -m pytest -q
ruff check .
```

GitHub Actions defines a Python 3.11/3.12/3.13 finance-engine test/lint matrix and a separate skill validation/test workflow. A green workflow verifies the repository checks on that commit; it does not prove bank-format coverage, production readiness, or third-party agent compatibility.

## Privacy, security, and disclaimer

Never commit real statements, transaction exports, databases, account identifiers, credentials, or private reports. See [Privacy](PRIVACY.md), [Security](SECURITY.md), and the [Disclaimer](DISCLAIMER.md). The skill package does not grant access to the local finance engine or bank accounts.

## Project documents

- [Roadmap](docs/ROADMAP.md)
- [Changelog](CHANGELOG.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Installation](docs/INSTALLATION.md)
- [Distribution](docs/DISTRIBUTION.md)
- [Security](docs/SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [License](LICENSE)
