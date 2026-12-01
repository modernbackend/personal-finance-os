# Architecture

PFOS separates the portable agent skill from deterministic Python finance logic and local SQLite storage.

Data flow: statement → parser → normalized rows → duplicate checks → ledger → reconciliation → reports → agent explanation.

The model is not the system of record. Amounts are integer minor units; INR uses paise. The MVP monthly summary is a provisional cash-flow view, not a formal accounting or tax statement.

Planned adapters include bank-specific CSV/XLSX/PDF parsers, transfer matching, credit-card reconciliation, budgets, loan schedules, investment valuations, backup/restore, API, and optional dashboard.
