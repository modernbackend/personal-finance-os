# Personal Finance OS (PFOS)

A local-first personal finance manager with an AI CFO layer. PFOS is designed to make the everyday money workflow reliable first: capture transactions, review categories, reconcile accounts, manage budgets, and then produce CFO-grade analysis.

## Product direction

**PFOS is an expense manager and auditable household finance system first; the AI CFO is the analysis layer, not the database.**

Core workflow:

1. Import or enter transactions.
2. Validate, deduplicate, and preserve source provenance.
3. Categorize deterministically and send ambiguous items to review.
4. Reconcile accounts, transfers, and credit-card statements.
5. Track budgets and recurring commitments.
6. Generate cash-flow, debt, savings, and net-worth reports.
7. Let an AI assistant explain the numbers using read-only tools by default.

## Current implementation

The `feat/expense-manager-foundation` branch adds the first working local ledger foundation:

- SQLite schema with accounts, categories, import batches, transactions, rejected rows, budgets, and audit events.
- Integer minor-unit money helpers; amount magnitude and debit/credit direction are stored separately.
- Account creation and transaction CRUD primitives with duplicate fingerprints.
- Generic CSV preview/import with row validation, duplicate detection, and rejected-row retention.
- Conservative keyword categorization rules.
- Initial JSON-output CLI commands.
- Unit tests for money conversion, direction handling, duplicate prevention, and CSV validation.

This is an early foundation, not a finished finance application. Bank-specific parsers, a review UI, transfer/card reconciliation, budget workflows, backup encryption, MCP tools, and investment/tax modules remain future work. The branch has not yet been run in CI; do not treat tests as passing until a runner confirms them.

## Quick start

```bash
python -m pip install -e ".[dev]"
pfos init
pfos account add "Main Bank" --currency INR
pfos account list
pfos import-csv statement.csv --account-id 1 --currency INR
pfos transactions --limit 50
```

CSV headers expected by the generic importer: `date,description,amount`. Optional headers: `currency,direction`. Dates must be ISO `YYYY-MM-DD`. A negative amount is interpreted as a debit and a positive amount as a credit unless an explicit `direction` column is provided. Always inspect the source mapping before importing real statements.

Set `PFOS_DATABASE` or pass global `--database` to choose a database path. Default: `data/pfos.sqlite3`.

## Financial integrity

- Money is stored as integer minor units, never binary floating point.
- Amounts are non-negative magnitudes; `debit` or `credit` is an explicit separate field.
- Transfers between owned accounts are not income or consumption expenses.
- Credit-card purchases and card settlements must not be double-counted.
- Loan principal and interest are separated only when evidence supports the split.
- Imports preserve original descriptions, source batch, and row-level rejection details.
- Ambiguous classifications remain unclassified or require review.
- The LLM explains and assists; deterministic code owns authoritative arithmetic.
- No autonomous payments, transfers, trades, or account changes.

## Privacy and security

This is a public repository. Never commit real bank statements, transaction exports, SQLite databases, account identifiers, credentials, or private reports. Local data is excluded by `.gitignore`; verify exclusions before adding files. See [PRIVACY.md](PRIVACY.md) and [SECURITY.md](SECURITY.md).

## Project documents

- [Roadmap](docs/ROADMAP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Security](docs/SECURITY.md)
- [Personal Finance CFO skill](.agents/skills/personal-finance-cfo/SKILL.md)
- [Installation guidance](docs/INSTALLATION.md)

## Development

Python 3.11+. Run `pytest` and `ruff check .` before merging. Use synthetic data only in tests and public examples. The CLI is a local utility; no cloud sync or bank connectivity is implied.

## License

Apache License 2.0. See [LICENSE](LICENSE).
