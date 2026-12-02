# Personal Finance OS (PFOS)

Local-first personal finance engine and AI CFO skill. The CFO now adds deterministic optimisation analysis to its careful import, classification, reconciliation and monthly audit workflow.

## Project status

The canonical Agent Skill source is `.agents/skills/personal-finance-cfo/`. Generated copies live in `.claude/skills/`, `.github/skills/`, and `.cursor-plugin/skills/`. Skill version: **0.3.2**.

The optimisation layer includes exact-Decimal JSON scripts for conservative recurring-charge detection, posted fees, continuous monthly category trends, shared-budget debt strategy estimates, goal funding and scheduled cash forecasting; a screened local profile workflow; an optimisation report template; and runnable synthetic behavioural eval fixtures. No runtime dependencies are added.

## Synthetic demo

The following rows are fabricated and use a fictional merchant.

| Date | Description | Debit (INR) | Type |
|---|---|---:|---|
| 2026-01-05 | StreamFake | 99.00 | expense |
| 2026-02-05 | StreamFake | 99.00 | expense |
| 2026-03-05 | StreamFake | 109.00 | expense |
| 2026-02-07 | FakeBank monthly charge | 25.00 | bank_charge |
| 2026-02-10 | FakeCard interest | 180.00 | card_interest |

The recurring candidate is **low confidence** (three observations are required for normal confidence; two can only be low confidence). Its detected monthly latest-price annualisation is estimated at INR 1,308 (109 × 12). The INR 10.00 increase from the earlier INR 99.00 charge is reported separately; annualisation is not guaranteed savings. Posted fee entries total INR 205.00 actual for the supplied period (INR 25 bank charge + INR 180 card interest).

## Quick start

### Claude.ai

1. Open Claude.ai and the Skills settings area.
2. Upload the package ZIP produced from `.agents/skills/personal-finance-cfo/` (or package it with `scripts/package_skill.py`).
3. Enable the Personal Finance CFO skill.
4. Start with a synthetic statement or ask for a financial health check.
5. Review assumptions, report calculations and profile previews. Do not provide sensitive credentials or identifiers.

### Claude Code

1. Clone the repository and open its root in Claude Code.
2. Ensure Python 3.11+ is available.
3. Use the generated discovery skill at `.claude/skills/personal-finance-cfo/`.
4. Ask it to review a synthetic statement or run a bundled script. Script inputs are JSON with quoted decimal money strings.
5. Review the complete profile preview; pass `--approve` only after explicit approval.

## Native plugin installation

### Claude Code (recommended)

```text
/plugin marketplace add https://github.com/modernbackend/personal-finance-os
/plugin install personal-finance-cfo@modernbackend
```

The native path installs the skill. If you choose it, stop there. Do not also run `scripts/install_skill.py` for Claude Code, or the skill will load twice.

Update: `/plugin marketplace update modernbackend`

Uninstall: `/plugin uninstall personal-finance-cfo@modernbackend`

### OpenAI Codex

Add the Git-backed marketplace:

```bash
codex plugin marketplace add modernbackend/personal-finance-os
```

Then open the plugin browser with `/plugins`, select marketplace `modernbackend`, and install **Personal Finance CFO**. The current Codex guide documents marketplace add/list/upgrade/remove commands; plugin selection and installation are performed through the plugin browser, not a separate `codex plugin install` command.

Update: `codex plugin marketplace upgrade modernbackend`

Remove marketplace: `codex plugin marketplace remove modernbackend`

### Cursor

The repository includes a Cursor plugin manifest and a generated skill mirror. For Teams or Enterprise, an administrator can import this GitHub repository as a team marketplace from **Dashboard → Plugins & MCPs → New marketplace → Import from a repository**, then add/review the plugin and make it available to the team.

For an individual local smoke test, copy the repository root to `~/.cursor/plugins/local/personal-finance-cfo`, restart Cursor or run **Developer: Reload Window**, then confirm the skill under **Customize → Plugins**. Manage or uninstall it from Customize. Cursor's plugin manifest format is documented; runtime installation from this repository remains unverified.

### GitHub Copilot and other manual Agent Skill hosts

Use the existing installer:

```bash
python3 scripts/install_skill.py --agent copilot --scope user
```

Do not run both native and manual installation for the same host.

## Development and verification

Python 3.11+; standard library at runtime. pytest and Ruff are development-only.

```bash
python3 -m pip install -e ".[dev]"
python3 scripts/sync_skills.py
python3 scripts/validate_skill.py
python3 scripts/validate_evals.py
python3 -m pytest -q
ruff check .
```

Money arithmetic retains full `Decimal` precision internally. Displayed currency amounts are rounded to the currency's minor unit, and percentages to two decimal places, using `ROUND_HALF_UP`. Intermediate values are never rounded for calculation.

## Financial integrity and safety

Use exact integer/Decimal money, preserve provenance, exclude confirmed own transfers from consumption, and do not double-count card purchases and settlements. No autonomous payments, transfers, trades, applications, cancellations or account changes. Tax-relevant items are flagged, not calculated. No specific securities, funds, insurance products or providers are named. For individual investment advice in India, consult a SEBI-registered investment adviser.

Never commit real statements, transaction exports, databases, account identifiers, credentials or private reports. See PRIVACY.md, SECURITY.md and DISCLAIMER.md.
