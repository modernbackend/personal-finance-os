# Personal Finance OS (PFOS)

A local-first personal finance manager with an AI CFO layer. PFOS is designed to make the everyday money workflow reliable first: capture transactions, review categories, reconcile accounts, manage budgets, and then produce CFO-grade analysis.

## Portable Personal Finance CFO skill

The single maintained Agent Skill lives at `.agents/skills/personal-finance-cfo/`. Generated discovery copies are provided for Claude Code (`.claude/skills/`) and GitHub Copilot (`.github/skills/`). Install globally or into another project with:

```bash
python3 scripts/install_skill.py --agent all --scope user
```

See [distribution and release instructions](docs/DISTRIBUTION.md).

## Product direction

**PFOS is an expense manager and auditable household finance system first; the AI CFO is the analysis layer, not the database.**

1. Import or enter transactions.
2. Validate, deduplicate, and preserve provenance.
3. Categorize deterministically and send ambiguous items to review.
4. Reconcile accounts, transfers, and card statements.
5. Track budgets and recurring commitments.
6. Generate cash-flow, debt, savings, and net-worth reports.
7. Let an AI assistant explain numbers using read-only tools by default.

## Current implementation

The expense-manager foundation branch adds a SQLite schema, exact-money helpers, ledger primitives, generic CSV validation/import, deterministic starter categorization, a JSON CLI, and synthetic tests. These are early foundations, not a finished finance application. Bank-specific parsers, review UI, full reconciliation, budgets UX, MCP, dashboard, and encrypted backup/restore remain future work. Tests must pass in CI before the branch is merged.

## Financial integrity

- Money uses integer minor units, never binary floating point.
- Amount magnitude and debit/credit direction are separate.
- Internal transfers are not income or consumption expenses.
- Card purchases and settlements must not be double-counted.
- Loan principal and interest are separated only with evidence.
- Imports preserve source provenance and rejected rows.
- Ambiguous classifications remain unclassified or require review.
- No autonomous payments, transfers, trades, or account changes.

## Privacy and security

Never commit real statements, transaction exports, databases, account identifiers, credentials, or private reports. See [PRIVACY.md](PRIVACY.md) and [SECURITY.md](SECURITY.md). The skill package does not grant access to the local finance engine or bank accounts.

## Project documents

- [Roadmap](docs/ROADMAP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Security](docs/SECURITY.md)
- [Distribution](docs/DISTRIBUTION.md)
- [Contributing](CONTRIBUTING.md)


Platform discovery copies are generated from the canonical skill. Run `python3 scripts/sync_skills.py` after editing the source; CI verifies parity.
