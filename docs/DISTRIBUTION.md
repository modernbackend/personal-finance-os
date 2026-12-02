# Skill distribution and releases

## Canonical source and generated mirrors

The canonical Agent Skill is `.agents/skills/personal-finance-cfo/`. Edit only that directory, then run:

```bash
python3 scripts/sync_skills.py
python3 scripts/validate_skill.py
```

The synchronizer generates:
- `.claude/skills/personal-finance-cfo/` for legacy/manual Claude discovery.
- `.github/skills/personal-finance-cfo/` for Copilot discovery.
- `.cursor-plugin/skills/personal-finance-cfo/` for the Cursor plugin payload.

All mirrors include `agents/openai.yaml` and are checked for exact parity. The Claude plugin declares only `./.agents/skills/`; its plugin cache does not scan the generated `.claude/skills/` or `.github/skills/` folders as plugin components. Do not install the native Claude plugin and manual Claude copy together.

## Claude Code — docs verified, runtime untested (2026-12-02)

```text
/plugin marketplace add https://github.com/modernbackend/personal-finance-os
/plugin install personal-finance-cfo@modernbackend
```

Update: `/plugin marketplace update modernbackend`

Uninstall: `/plugin uninstall personal-finance-cfo@modernbackend`

The native path installs the skill. If you choose it, stop there. Do not also run `scripts/install_skill.py` for Claude Code, or the skill will load twice.

The plugin manifest declares `skills: ["./.agents/skills/"]`. The marketplace entry intentionally omits `skills` and `strict: false`, following the current strict marketplace rules. The generated `.claude/skills/` and `.github/skills/` folders are not declared plugin components.

## OpenAI Codex — docs verified, runtime untested (2026-12-02)

The repo includes `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`. Add the Git-backed marketplace:

```bash
codex plugin marketplace add modernbackend/personal-finance-os
```

Open `/plugins`, select marketplace `modernbackend`, and install Personal Finance CFO. The official CLI documents marketplace add/list/upgrade/remove; plugin selection and installation are through the plugin browser. The current guide does not document a standalone `codex plugin install <name>` command.

Update: `codex plugin marketplace upgrade modernbackend`

Remove: `codex plugin marketplace remove modernbackend`

## Cursor — format documented, runtime untested (2026-12-02)

The repo includes `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json` and a generated skill mirror at `.cursor-plugin/skills/`. In Cursor, use **Customize → Plugins → From GitHub Repository**, enter `https://github.com/modernbackend/personal-finance-os`, then install the plugin.

For local testing, place or symlink the plugin root under `~/.cursor/plugins/local/personal-finance-cfo` and reload Cursor. Live installation from this repository has not been tested.

## GitHub Copilot and other hosts

Use the existing installer:

```bash
python3 scripts/install_skill.py --agent copilot --scope user
```

For other Agent Skill-compatible hosts, copy the canonical skill directory to the host's documented discovery directory. No host is described as runtime-verified without a real test.

## Versioning and validation

`.agents/skills/personal-finance-cfo/SKILL.md` `metadata.version` is the single version source. Every plugin manifest version and versioned marketplace entry must match it. The standard-library validator checks JSON syntax, kebab-case/reserved names, component path safety/existence, marketplace/plugin identity and version parity.

## Pre-release verification

Run:

```bash
python3 scripts/validate_skill.py
python3 scripts/validate_evals.py
python3 -m pytest -q
ruff check .
python3 scripts/sync_skills.py --check
claude plugin validate . --strict
```

CI installs Claude Code CLI only for validation. Real `/plugin install` testing still requires a user-controlled Claude Code session. Codex and Cursor require manual host testing.

## Existing manual installer

The native plugin path is additive. The existing installer remains available:

```bash
python3 scripts/install_skill.py --agent all --scope user --dry-run
python3 scripts/install_skill.py --agent all --scope user
```

Do not use both native and manual installation for the same host unless separate copies are intentional.

## Privacy

Use synthetic data for repository tests. Never commit real statements, transaction exports, databases, account identifiers, credentials or private reports.
