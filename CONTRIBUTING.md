# Contributing

Thank you for helping improve Personal Finance OS. Contributions should preserve financial integrity, privacy, and reproducibility.

## Before opening an issue or pull request

- Search existing issues and pull requests.
- Use synthetic data only. Never commit bank statements, transaction exports, databases, account identifiers, credentials, or private reports.
- Do not add real names, account numbers, UTRs, phone numbers, addresses, or other personal data to examples or fixtures.
- Describe security concerns privately; do not publish exploit details or sensitive financial data.
- Keep changes focused and include tests for behaviour changes.

## Development workflow

Edit only the canonical Agent Skill source in `.agents/skills/personal-finance-cfo/`. Then run:

```bash
python3 scripts/sync_skills.py
python3 scripts/validate_skill.py
python3 -m pytest -q
ruff check .
```

Never hand-edit generated copies under `.claude/skills/` or `.github/skills/`.

## Pull request expectations

Pull requests should explain purpose, scope, compatibility impact, test evidence, and security/privacy implications. Include before/after behaviour where useful. Mark checks that were not run as not run; do not claim unverified platform support. Avoid unrelated formatting or generated-file churn.

New integrations must be opt-in and read-only by default. Any write-capable workflow must preview exact changes and require explicit user confirmation.

## Code of Conduct

Participation is governed by the [Code of Conduct](CODE_OF_CONDUCT.md). Report conduct concerns privately to the project maintainers rather than posting sensitive details publicly.
