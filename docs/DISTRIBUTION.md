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

## Claude Code — runtime unverified (official docs reviewed 2026-12-02)

```text
/plugin marketplace add https://github.com/modernbackend/personal-finance-os
/plugin install personal-finance-cfo@modernbackend
```

Update: `/plugin marketplace update modernbackend`

Uninstall: `/plugin uninstall personal-finance-cfo@modernbackend`

The native path installs the skill. If you choose it, stop there. Do not also run `scripts/install_skill.py` for Claude Code, or the skill will load twice.

The plugin manifest declares `skills: ["./.agents/skills/"]`. The marketplace entry intentionally omits `skills` and `strict: false`, following the current strict marketplace rules. The generated `.claude/skills/` and `.github/skills/` folders are not declared plugin components. The plugin cache scans the explicitly declared `./.agents/skills/` path plus the plugin-root default `skills/` directory; it does not recursively scan `.claude/skills/` or `.github/skills/`. Those mirrors are not plugin components. If you open this repository itself as your Claude Code workspace, its project-level `.claude/skills/` may be discovered independently of the installed plugin; perform the one-copy smoke test from a neutral working directory to isolate plugin discovery.

## OpenAI Codex — runtime unverified (official docs reviewed 2026-12-02)

The repo includes `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`. Add the Git-backed marketplace:

```bash
codex plugin marketplace add modernbackend/personal-finance-os
```

Open `/plugins`, select marketplace `modernbackend`, and install Personal Finance CFO. The official CLI documents marketplace add/list/upgrade/remove; plugin selection and installation are through the plugin browser. The current guide does not document a standalone `codex plugin install <name>` command.

Update: `codex plugin marketplace upgrade modernbackend`

Remove: `codex plugin marketplace remove modernbackend`

## Cursor — runtime unverified (official docs reviewed 2026-12-02; Cursor docs last updated 2026-11-28)

The repo includes `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json` and a generated skill mirror at `.cursor-plugin/skills/`. Cursor supports the plugin manifest and generated skill directory.

For Teams or Enterprise, an administrator can import the GitHub repository as a team marketplace from **Dashboard → Plugins & MCPs → New marketplace → Import from a repository**, then add/review the plugin and make it available to the team.

For an individual local smoke test, copy the repository root to `~/.cursor/plugins/local/personal-finance-cfo`, restart Cursor or run **Developer: Reload Window**, then confirm the skill under **Customize → Plugins**. Manage or uninstall it from Customize. Do not symlink a repository from elsewhere: Cursor only loads local-plugin symlinks whose resolved target remains inside the local plugins directory.

## Schema choice notes

- **Claude Code:** ECC's example uses `strict: false`, but the current Claude Code marketplace rules make that incompatible with declaring component paths in the marketplace entry. This implementation follows the official strict-mode rules: no `strict: false`, and no `skills` field in the marketplace entry. Skill paths live only in `.claude-plugin/plugin.json`.
- **Codex:** current OpenAI docs prefer the portable root `plugin.json`; `.codex-plugin/plugin.json` remains a supported compatibility fallback. This repository uses the requested compatibility manifest and its `interface` block, matching the ECC/rea style. A migration to the portable root manifest is deliberately not included.
- **Cursor:** current Cursor docs distinguish portable Agent Plugins (root `plugin.json`) from Grok Build plugins (`.cursor-plugin/plugin.json`). This repository uses the Grok Build plugin format so it can pair with `.cursor-plugin/marketplace.json`; the skill is placed in a generated in-plugin mirror rather than referenced outside the plugin root.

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
claude plugin validate .claude-plugin/marketplace.json --strict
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
