# Architecture

PFOS is a local-first expense manager with an AI CFO layer. The database and deterministic Python engine are authoritative; an LLM may explain, query, and propose changes but must not silently rewrite financial history.

## Data flow

```text
Bank CSV / manual entry / wallet export
              |
        Import adapters
              |
   Normalize + validate + preview
              |
     Duplicate detection
              |
       SQLite ledger
              |
 Categorization + review queue
              |
 Reconciliation + budgets
              |
     Deterministic reports
              |
   Read-only CLI / MCP tools
              |
       AI CFO assistant
```

## Current implementation

- `finance_engine/db.py`: SQLite connection setup and schema v1.
- `finance_engine/ledger.py`: account creation, transaction insertion, stable fingerprints, and audit events.
- `finance_engine/importers/csv_import.py`: generic normalized CSV preview and import.
- `finance_engine/categorization.py`: deterministic starter keyword rules.
- `finance_engine/money.py`: exact decimal/minor-unit conversion.
- `finance_engine/cli.py`: initial JSON-output command line interface.

## Data model decisions

- Store monetary magnitude as a non-negative integer in the currency's minor unit.
- Store `debit` or `credit` separately; never overload sign to encode both value and transaction direction.
- Store ISO currency codes on accounts and transactions. Currency exponent must be explicit when adding currencies with non-two-decimal minor units.
- Preserve original descriptions alongside normalized descriptions.
- Store import batch provenance and rejected source rows.
- Use stable per-account transaction fingerprints for idempotent imports. Fingerprints are duplicate candidates, not proof that two real-world transactions are identical.
- Keep audit events for material writes.

## Next architecture steps

1. Add migrations beyond schema v1 and a tested backup/restore contract.
2. Add review/approval operations and transaction correction history.
3. Add bank-specific adapters with synthetic fixtures.
4. Add budget and recurring-bill services.
5. Expose narrowly scoped read-only JSON/MCP tools before permitting agent writes.
6. Add a local UI only after the import/review/reconciliation loop is reliable.

The monthly summary is a cash-flow view, not a formal accounting statement, bank balance certificate, investment valuation, or tax filing.
