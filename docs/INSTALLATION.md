# Installing Personal Finance CFO

## Requirements

- Python 3.11 or newer.
- A local clone or downloaded copy of this repository.
- Access to the target assistant/editor's configured skill discovery mechanism.

The installer uses the Python standard library; it does not install the finance engine or connect to any account.

## Preview first

Preview the destinations for all configured agents without writing files:

```bash
python3 scripts/install_skill.py --agent all --scope user --dry-run
```

Install globally for the current operating-system user:

```bash
python3 scripts/install_skill.py --agent all --scope user
```

Or install into the current project:

```bash
python3 scripts/install_skill.py --agent all --scope project
```

Choose one target with `--agent claude`, `--agent codex`, or `--agent copilot`. Use `--project-dir PATH` with project scope to select a different project directory.

The installer does not overwrite an existing skill folder unless `--force` is supplied. Forced updates copy source files into the destination and preserve unrelated extra files. Review local modifications before forcing an update.

## Configured discovery destinations

These are the destinations encoded in `scripts/install_skill.py`; their presence in the installer is **repository-verified**. Successful discovery by a specific vendor product/version/account is **not independently verified**.

| Agent target | Project scope | User scope |
|---|---|---|
| Claude Code | `.claude/skills/personal-finance-cfo/` | `~/.claude/skills/personal-finance-cfo/` |
| OpenAI Codex | `.agents/skills/personal-finance-cfo/` | `~/.agents/skills/personal-finance-cfo/` |
| GitHub Copilot | `.github/skills/personal-finance-cfo/` | `~/.copilot/skills/personal-finance-cfo/` |

The repository includes automated dry-run and no-overwrite tests for the installer. These tests verify the script's destination mapping and overwrite guard; they do not launch Claude Code, Codex, or Copilot to confirm that each host loads the skill.

Consult the current vendor documentation before rollout:
- [VS Code Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)
- [Codex skills](https://developers.openai.com/codex/skills/)
- [Claude Code skills](https://docs.anthropic.com/en/docs/claude-code/skills)

Feature availability and discovery behaviour can vary by product, editor, version, and account settings. In particular, confirm Copilot Agent Skills support and enablement in the target VS Code environment.

## Manual install

Copy the complete `personal-finance-cfo` directory, including `SKILL.md`, `references/`, `scripts/`, and `assets/`, into the applicable discovery directory. Restart or refresh the assistant if its host requires it. This manual procedure is documented guidance; host-specific loading has not been tested by this repository's CI.

## Claude.ai web app

Claude.ai skill upload is separate from Claude Code's local directory. If Skills are available to your account, build the ZIP and upload it through Claude's Skills settings. Availability and successful upload/activation are account-dependent and **not verified** here.

## What installation does not do

The skill provides CFO instructions and reference material only. It does not install or run the Python finance engine, create a database, connect to a bank, or grant filesystem/database permissions. Keep financial data local and agent integration read-only by default. Never share passwords, PINs, OTPs, CVVs, or online-banking credentials.
