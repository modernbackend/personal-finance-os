# Skill distribution and releases

The canonical Agent Skill source is `.agents/skills/personal-finance-cfo/`. Claude Code and GitHub Copilot discovery copies live in `.claude/skills/` and `.github/skills/`. Edit only the canonical source, then run:

```bash
python3 scripts/sync_skills.py
python3 scripts/validate_skill.py
```

CI checks exact file parity between the canonical source and generated copies.

## Install

Requires Python 3.11+ and a clone/download of this repository.

Install globally for all three assistants:

```bash
python3 scripts/install_skill.py --agent all --scope user
```

Or install one assistant:

```bash
python3 scripts/install_skill.py --agent claude --scope user
python3 scripts/install_skill.py --agent codex --scope user
python3 scripts/install_skill.py --agent copilot --scope user
```

Install into the current project instead:

```bash
python3 scripts/install_skill.py --agent all --scope project
```

Preview without writing: append `--dry-run`. The installer does not overwrite an existing skill unless `--force` is supplied. Forced updates copy current source files while preserving unrelated extra files in the destination. Review local edits before updating.

## Discovery locations

| Agent | Project | Personal |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` |
| GitHub Copilot | `.github/skills/` | `~/.copilot/skills/` |

Consult current vendor docs before enterprise rollout: [VS Code Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference), [Codex skills](https://developers.openai.com/codex/skills/), and [Claude Code skills](https://docs.anthropic.com/en/docs/claude-code/skills). Copilot Agent Skills support may require enabling the feature in VS Code settings.

## ZIP package and release

Build a standalone skill archive (no finance database or Python engine):

```bash
python3 scripts/package_skill.py --version 0.1.0
```

This writes a ZIP and SHA-256 checksum to `dist/`. GitHub Actions publishes them when a tag matching `skill-v*` is pushed, for example:

```bash
git tag skill-v0.1.0
git push origin skill-v0.1.0
```

Validate and review the tag before publishing.

## What the skill does not install

The package contains CFO workflows, classification, reconciliation, reporting definitions, and safety constraints. It does not install or run the Python finance engine, create a database, connect to banks, or grant filesystem/database permissions. Those integrations are separate and must be explicitly configured. Keep agent access read-only by default.

## Claude.ai web app

Claude.ai skill upload is distinct from Claude Code's local skill directory. If the Skills feature is available to your account, build the ZIP and upload it through Claude's Skills settings.
