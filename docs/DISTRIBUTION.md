# Skill distribution and releases

## Source of truth

The canonical Agent Skill source is `.agents/skills/personal-finance-cfo/`. Claude Code and GitHub Copilot discovery copies live in `.claude/skills/` and `.github/skills/`. Edit only the canonical source, then run:

```bash
python3 scripts/sync_skills.py
python3 scripts/validate_skill.py
```

CI checks exact file parity between the canonical source and generated copies. The repository's automated checks validate repository content; they do not test whether an external agent host discovers or correctly executes the skill.

## Install

Requires Python 3.11+ and a clone/download of this repository.

Preview the configured destinations:

```bash
python3 scripts/install_skill.py --agent all --scope user --dry-run
```

Install globally for all three configured targets:

```bash
python3 scripts/install_skill.py --agent all --scope user
```

Or install one target:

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

## Discovery locations and verification

| Agent target | Project location | User location | Verification status |
|---|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` | Installer mapping and script tests present; host loading not verified |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` | Installer mapping and script tests present; host loading not verified |
| GitHub Copilot | `.github/skills/` | `~/.copilot/skills/` | Installer mapping and script tests present; host loading not verified |

Vendor documentation can change. Confirm current support, required settings, and discovery rules for the exact product/version before relying on deployment:
- [VS Code Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference)
- [Codex skills](https://developers.openai.com/codex/skills/)
- [Claude Code skills](https://docs.anthropic.com/en/docs/claude-code/skills)

## ZIP package

Build a standalone skill archive (the CFO skill and repository license, not the finance engine or a user database):

```bash
python3 scripts/package_skill.py --version 0.1.0
```

This writes a ZIP and SHA-256 checksum to `dist/`. The packaging script is present and covered by repository workflow checks where configured; an external marketplace publication or vendor upload is not implied by building the archive.

## Automated release workflow

GitHub Actions publishes the skill archive when a tag matching `skill-v*` is pushed, for example:

```bash
git tag skill-v0.1.0
git push origin skill-v0.1.0
```

The workflow definition is present in `.github/workflows/skill-release.yml`. A release is **not verified/published** until the tag-triggered workflow has actually run successfully and the resulting release assets have been checked. Review the tag and release contents before publishing.

## What the skill package does not contain

The package contains CFO workflows, classification, reconciliation, reporting definitions, and safety constraints. It does not install or run the Python finance engine, create a database, connect to banks, or grant filesystem/database permissions. Those integrations are separate and must be explicitly configured. Keep agent access read-only by default.

## Claude.ai web app

Claude.ai skill upload is distinct from Claude Code's local skill directory. If the Skills feature is available to your account, build the ZIP and upload it through Claude's Skills settings. Account availability and successful activation are not verified by this repository.
