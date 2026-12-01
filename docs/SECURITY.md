# Security and privacy baseline

PFOS handles highly sensitive household financial data. Security is a release requirement, not a late-stage enhancement.

## Repository hygiene

Never commit real statements, transaction exports, databases, account identifiers, private reports, credentials, API tokens, or personally identifying financial data. Use synthetic fixtures only. Review `git status` and staged diffs before every commit.

The default local database path is `data/pfos.sqlite3`; local database and import/export paths are excluded by `.gitignore`. A gitignore rule is not a security boundary: verify the effective ignore rules and never place sensitive data in a public repository.

## Local storage

The current SQLite foundation does not yet encrypt the database. Treat the database file, WAL/SHM files, backups, and exported reports as sensitive. Store them on an encrypted device or encrypted volume and restrict filesystem permissions. Do not sync them to a third-party service without informed approval.

Encryption-at-rest, encrypted backup, restore validation, and key-management guidance are required before PFOS should be recommended for unattended storage of sensitive records.

## Agent and connector permissions

- Default agent access should be read-only.
- Do not send raw transactions or account identifiers to external LLMs unless the user explicitly approves the data flow.
- Do not request passwords, PINs, OTPs, CVVs, or banking credentials.
- No autonomous payments, transfers, trades, loan applications, or account changes.
- Any future write-capable agent tool must preview its exact changes and require explicit confirmation.
- Log material writes with actor, timestamp, reason, and before/after values.

## Incident handling

If private data is accidentally committed, removing the file in a later commit is insufficient. Revoke exposed credentials, assess exposure, and follow GitHub's sensitive-data removal guidance to purge affected history where appropriate. Notify affected parties when required.
