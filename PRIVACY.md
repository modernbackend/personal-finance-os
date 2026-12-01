# Privacy

PFOS is local-first. Financial statements, transaction exports, account identifiers, credentials, and live databases are private.

- Never commit statements, exports, account/card numbers, credentials, API keys, or a live database.
- Use synthetic data only in examples, fixtures, screenshots, and documentation.
- Keep the database on storage controlled by its owner. Cloud sync is an explicit choice, not a default.
- Do not send raw financial data to an external model or service without explicit informed approval.
- Prefer redacted aggregates over full statements when using an LLM.
- Backups are sensitive and require the same protection as the primary database.

Git ignore rules are not a security boundary: inspect staged files before every commit. Prefer reversal/correction entries over deleting ledger history.
