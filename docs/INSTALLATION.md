# Installing Personal Finance CFO

## Fast path

Clone/download this repository and run Python 3.11+:

```bash
python3 scripts/install_skill.py --agent all --scope user
```

Install only one assistant with `--agent claude`, `--agent codex`, or `--agent copilot`. Use `--scope project` to install in the current project, `--dry-run` to preview, and `--force` to update an existing installation.

The installer never overwrites an existing skill without `--force`. Forced updates copy current files while preserving unrelated extra files.

## Discovery paths

| Agent | Project | Personal |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot | `.github/skills/` | `~/.copilot/skills/` |

Consult the current vendor documentation: [VS Code Agent Skills](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference), [Codex skills](https://developers.openai.com/codex/skills/), and [Claude Code skills](https://docs.anthropic.com/en/docs/claude-code/skills). Copilot Agent Skills support may require enabling the feature in VS Code.

## Manual install

Copy the complete `personal-finance-cfo` directory, including `SKILL.md` and `references/`, into the appropriate discovery directory above. Restart or refresh the assistant if required.

## Hosted Claude

Claude.ai skill upload is separate from Claude Code's local directory. Build a ZIP using `python3 scripts/package_skill.py --version 0.1.0` and upload it through Claude's Skills settings if available to your account.

## Important boundaries

The skill provides CFO instructions and reference material only. It does not install/run the Python finance engine, create a database, connect to a bank, or grant filesystem/database permissions. Keep financial data local and agent integration read-only by default. Never share passwords, PINs, OTPs, CVVs, or online-banking credentials.
