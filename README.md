# Personal Finance OS (PFOS)

Local-first personal finance engine and AI CFO skill. The CFO now adds deterministic optimisation analysis to its existing careful import, classification, reconciliation and monthly audit workflow.

## Project status

The canonical Agent Skill source is .agents/skills/personal-finance-cfo/. Generated copies live in .claude/skills/ and .github/skills/. Skill version: 0.3.0.

The optimisation layer includes exact-Decimal JSON scripts for recurring leakage, posted fees, category trends, debt ordering and prepayment what-ifs, goal funding and scheduled cash forecasting; an explicitly approved local profile; an optimisation report template; and synthetic behavioural evaluations. The existing monthly audit template remains separate and unchanged.

## Synthetic demo

The following sample rows are fabricated. Identifiers, merchants and amounts are fictional; they are not bank data.

| Date | Description | Debit (INR) | Type |
|---|---|---:|---|
| 2026-01-05 | StreamFake subscription | 99.00 | expense |
| 2026-02-05 | StreamFake subscription | 109.00 | expense |
| 2026-02-07 | FakeBank monthly charge | 25.00 | bank_charge |
| 2026-02-10 | FakeCard interest | 180.00 | card_interest |

A possible subscription candidate has two monthly observations; latest observed annualisation is estimated at INR 1,308 (109 × 12), not guaranteed savings. Supplied posted fee entries total INR 205 actual for the sample period (INR 25 bank charge + INR 180 card interest). A user would confirm whether the subscription is needed and whether fees can be avoided.

Example optimisation report excerpt (illustrative, not a user assessment):

- Health scorecard: savings rate unavailable (income not supplied); emergency-fund months unavailable (liquid assets/essential spending not supplied).
- Priority action: verify the recurring StreamFake charge; possible annual impact INR 1,308 estimated; low effort; reversible; user confirmation required.
- Fee leakage: INR 205 actual posted charges in this synthetic sample.
- Goal progress: unavailable until target, funded amount and date are supplied.
- Changes since last period: unavailable without a comparable prior period/profile.

## Quick start

### Claude.ai upload (about 2 minutes)

1. Open Claude.ai and the Skills settings area.
2. Upload the skill package ZIP produced from .agents/skills/personal-finance-cfo/ (or package it with scripts/package_skill.py).
3. Enable the Personal Finance CFO skill for the conversation.
4. Start with a synthetic statement or ask for a financial health check. The skill asks a short intake when no approved local profile is available.
5. Review calculations, assumptions and profile previews. Do not upload real financial data unless you understand the service's data handling and explicitly approve it.

### Claude Code (about 2 minutes)

1. Clone the repository and open its root in Claude Code.
2. Ensure Python 3.11+ is available.
3. The generated discovery skill is in .claude/skills/personal-finance-cfo/.
4. Ask Claude Code to review a synthetic statement or run a named bundled script. Script input is JSON with quoted decimal money strings.
5. Review output and profile preview. Run profile_store.py with --approve only after reviewing the complete proposed JSON.

## Development and verification

Python 3.11+; no runtime dependencies. pytest and Ruff are development-only.

\`\`\`bash
python3 -m pip install -e ".[dev]"
python3 scripts/sync_skills.py
python3 scripts/validate_skill.py
python3 scripts/validate_evals.py
python3 -m pytest -q
ruff check .
\`\`\`

GitHub Actions checks the skill and finance engine. A passing workflow proves only the checks it runs, not real bank-format coverage or external agent compatibility.

## Financial integrity and safety

Use exact integer/Decimal money, preserve provenance, exclude confirmed own transfers from consumption, and do not double-count card purchases and settlements. No autonomous payments, transfers, trades, applications, cancellations or account changes. Tax-relevant items are flagged, not calculated. No specific securities, funds, insurance products or providers are named. For individual investment advice in India, consult a SEBI-registered investment adviser.

Never commit real statements, transaction exports, databases, account identifiers, credentials or private reports. See PRIVACY.md, SECURITY.md and DISCLAIMER.md.
