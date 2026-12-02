# Roadmap

PFOS prioritizes a dependable daily expense-management loop before advanced CFO analytics. The AI skill is a user interface to the finance system, never its source of truth.

Status labels distinguish repository implementation from externally verified compatibility:
- **Implemented**: code or documentation is present in this repository.
- **CI-verified**: the relevant automated checks have passed in GitHub Actions on a recorded commit.
- **Not verified**: requires live testing, broader fixtures, or validation in an external host environment.

## v0.1 — Portable CFO skill

- [x] Local-first architecture and privacy principles
- [x] Dedicated Personal Finance CFO skill and reference material
- [x] Financial integrity, classification, reconciliation, and reporting policies
- [x] Cross-agent installer and skill ZIP packager
- [x] Canonical skill source with generated Claude Code and GitHub Copilot discovery copies
- [x] Skill frontmatter/content validator and mirror-parity check
- [x] Synthetic tests for validator and helper scripts
- [x] Seven synthetic behavioural evaluation cases, fixture/schema validator, and manual evaluation instructions
- [x] Bytecode exclusion in synchronization, packaging, and installation, with regression test
- [x] GitHub Actions skill validation/test workflow
- [x] Release workflow runs the skill validation and test gates before packaging
- [ ] Validate discovery and behaviour on each supported agent, editor, account tier, and version (**not verified**)

## v0.2 — Local expense manager foundation

- [x] SQLite schema for accounts, transactions, imports, categories, budgets, and audit events
- [x] Version marker for database schema
- [x] Exact money helper and explicit debit/credit direction
- [x] Strict major-unit conversion contract (decimal string or Decimal only; no scientific notation, implicit integer major units, or rounding)
- [x] Seven-currency conversion/import support documented: INR, USD, EUR, GBP, JPY, KWD, BHD
- [x] Account creation and transaction insertion primitives
- [x] CSV validation, preview function, deduplication, and rejected-row retention
- [x] JSON-output CLI foundation
- [x] Synthetic unit tests for money, ledger, and CSV import
- [x] GitHub Actions test matrix for Python 3.11, 3.12, and 3.13
- [x] Ruff correctness checks in CI (E9/F rule families)
- [ ] Add interactive import preview/approval and transaction review commands
- [ ] Add manual transaction entry/edit with immutable audit history
- [ ] Add merchant aliases, editable rules, splits, tags, and notes
- [ ] Add bank-specific CSV adapters, starting with Indian bank statement formats
- [ ] Add PhonePe/UPI and cash/wallet account workflows

## v0.3 — Everyday money management

- [ ] Monthly/category budgets, rollovers, and utilization
- [ ] Recurring payment detection and bill calendar
- [ ] Internal transfer matching and unmatched queue
- [ ] Credit-card accounts, statement cycles, due dates, and payment reconciliation
- [ ] Refund linking and charge/fee tracking
- [ ] Opening/closing balance reconciliation
- [ ] Household/shared expense allocation and settlement tracking
- [ ] Optional local dashboard/API for daily capture and review

## v0.4 — Household balance sheet

- [ ] Evidence-based EMI principal/interest split and loan schedules
- [ ] Liability balances, rates, fees, and outstanding principal
- [ ] Investment transactions, holdings, valuation snapshots, and XIRR
- [ ] Net-worth snapshots and goals/sinking funds
- [ ] Multi-currency balances and exchange-rate provenance

## v0.5 — CFO intelligence and integrations

- [ ] Monthly CFO audit report and cash-flow forecast
- [ ] Spending patterns, anomaly analysis, and scenario planning
- [ ] Read-only JSON tool interface and MCP server
- [ ] Optional local LLM integration; no raw financial data sent externally by default
- [ ] Backup, restore, encryption-at-rest, and recovery drills
- [ ] Indian tax planning support: 80C/80D, TDS, advance tax, and capital gains (with explicit limitations)
- [ ] Compatibility tests for ChatGPT/Codex, Claude, Gemini, Cursor, and other Agent Skills consumers

## Release acceptance principles

A feature is not complete because its specification exists. It is complete only when code, tests, documentation, and security implications are reviewed. Imports must be repeatable without duplicate transactions; rejected rows must remain inspectable; calculations must be deterministic; and every material correction must be auditable.

A passing CI run is evidence only for the checks it executes. It does not imply external platform compatibility, coverage of real bank statements, security certification, or production readiness.
