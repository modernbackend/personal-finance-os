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

Both mirrors include `agents/openai.yaml` and are checked for exact parity. Cursor-native plugin packaging is intentionally omitted because the reviewed current official documentation did not establish support for the repository-root manifest and external skill path used by the earlier draft. No Cursor plugin or Cursor plugin mirror is shipped.

The Claude plugin declares only `./.agents/skills/`; its plugin cache does not scan the generated `.claude/skills/` or `.github/skills/` folders as plugin components. Do not install the native Claude plugin and manual Claude copy together. If you open this repository itself as your Claude Code workspace, project-level `.claude/skills/` discovery may happen independently; perform the one-copy smoke test from a neutral working directory.

## Claude Code — format verified; live install unverified

```text
/plugin marketplace add https://github.com/modernbackend/personal-finance-os
/plugin install personal-finance-cfo@modernbackend
```

Update: `/plugin marketplace update modernbackend`

Uninstall: `/plugin uninstall personal-finance-cfo@modernbackend`

The native path installs the skill. If you choose it, stop there. Do not also run `scripts/install_skill.py` for Claude Code, or the skill will load twice.

The plugin manifest declares `skills: ["./.agents/skills/"]`. The marketplace entry intentionally omits `skills` and `strict: false`, following the current strict marketplace rules. The plugin cache scans the explicitly declared path plus the plugin-root default `skills/` directory; it does not recursively scan `.claude/skills/` or `.github/skills/`.

## OpenAI Codex — format verified; live install unverified

The repository includes `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`. Add the Git-backed marketplace:

```bash
codex plugin marketplace add modernbackend/personal-finance-os
```

Open the Plugins Directory in the Codex/ChatGPT desktop app, select marketplace `modernbackend`, and install Personal Finance CFO. The current official CLI docs document marketplace add/list/upgrade/remove; they do not document a standalone `codex plugin install <name>` command or a `/plugins` slash command in the Codex CLI. Do not treat the older `/plugins` instruction as verified.

Update: `codex plugin marketplace upgrade modernbackend`

Remove marketplace: `codex plugin marketplace remove modernbackend`

## Cursor — native packaging skipped

No `.cursor-plugin/` manifest or generated Cursor plugin mirror is shipped. The official sources reviewed did not provide enough evidence to verify the required repository-root marketplace and skill-path arrangement. Use only a Cursor Agent Skills installation flow explicitly documented for the Cursor version in use; this repository does not claim that flow has been tested.

## Schema choice notes

- **Claude Code:** ECC's example uses `strict: false`, but the current Claude Code marketplace rules make that incompatible with declaring component paths in the marketplace entry. This implementation follows the official strict-mode rules: no `strict: false`, and no `skills` field in the marketplace entry. Skill paths live only in `.claude-plugin/plugin.json`.
- **Codex:** current OpenAI docs prefer the portable root `plugin.json`; `.codex-plugin/plugin.json` remains the requested compatibility manifest, matching the ECC/rea-style interface. A migration to the portable root manifest is deliberately not included. Codex's official CLI command documentation does not show a direct install subcommand; installation is through the app's Plugins Directory.
- **Cursor:** the earlier Grok Build-style `.cursor-plugin/` package is removed. The examples in the Cursor plugins repository use per-plugin subdirectories and a root marketplace manifest; this project does not currently implement that distinct multi-plugin marketplace structure.

## GitHub Copilot and other hosts

Use the existing installer:

```bash
python3 scripts/install_skill.py --agent copilot --scope user
```

For other Agent Skill-compatible hosts, copy the canonical skill directory to the host's documented discovery directory. No host is described as runtime-verified without a real test.

## Versioning and validation

`.agents/skills/personal-finance-cfo/SKILL.md` `metadata.version` is the single version source. Claude and Codex plugin manifest versions must match it. The standard-library validator checks JSON syntax, kebab-case/reserved names, component path safety/existence, marketplace/plugin identity and version parity.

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

CI installs Claude Code CLI only for validation. Real `/plugin install` testing still requires a user-controlled Claude Code session. Codex installation also requires manual host testing. Cursor native installation is not claimed.

## Existing manual installer

The native plugin path is additive. The existing installer remains available:

```bash
python3 scripts/install_skill.py --agent all --scope user --dry-run
python3 scripts/install_skill.py --agent all --scope user
```

Do not use both native and manual installation for the same host unless separate copies are intentional.

## Privacy

Use synthetic data for repository tests. Never commit real statements, transaction exports, databases, account identifiers, credentials or private reports.
