# Personal Finance OS (PFOS)

A local-first personal finance system with deterministic calculations, an auditable SQLite ledger, and a portable AI-agent skill.

## Principles
- Private financial data stays local by default.
- Money is stored as integer minor units (paise for INR), never binary floating point.
- Transfers between a user's own accounts are not income or expenses.
- Imports preserve provenance and detect duplicates.
- The LLM explains and assists; the deterministic engine owns arithmetic.
- Examples and tests use synthetic data only.

## MVP status
This repository starts with the portable skill, SQLite ledger, exact money helpers, CLI, and tests. Bank-specific PDF parsers, full transfer/card reconciliation, budgets, loans, investments, and dashboards are planned extensions.

## Quick start
Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pfos init
pfos account "Primary Bank"
pfos add --date 2026-12-01 --account "Primary Bank" --type expense --amount 1250.50 --category groceries --description "Groceries"
pfos summary --month 2026-12
pytest
```

Default database: `./data/pfos.sqlite3`. Set `PFOS_DB=/path/to/private.sqlite3` to choose another location.

Read [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md), and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) before importing real data.
