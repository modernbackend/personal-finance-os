# Contributing

1. Open an issue describing the problem or proposed change.
2. Keep calculations deterministic and covered by tests.
3. Store money as integer minor units; do not use float arithmetic for ledger values.
4. Preserve source provenance and auditability.
5. Use synthetic fixtures only.
6. Run `pytest` and `ruff check .` before submitting.
7. Update documentation and schemas when changing data contracts.

Never submit personal financial records, even as examples.
