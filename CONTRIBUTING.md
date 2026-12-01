# Contributing

Edit only the canonical source in `.agents/skills/personal-finance-cfo/`. Then run:

```bash
python3 scripts/sync_skills.py
python3 scripts/validate_skill.py
python3 -m pytest tests/test_skill_distribution.py -q
```

Never hand-edit generated copies under `.claude/skills/` or `.github/skills/`.

Use synthetic data only. Never commit bank statements, transaction exports, databases, account identifiers, credentials, or private reports. Do not add real names, account numbers, UTRs, phone numbers, or addresses to examples. New integrations must be opt-in and read-only by default.

Pull requests should explain purpose, compatibility impact, test evidence, and security implications. Do not claim a platform is supported unless discovery and invocation have been verified on a current version.
