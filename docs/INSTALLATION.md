# Installing Personal Finance CFO

## Claude Code (recommended)

```text
/plugin marketplace add https://github.com/modernbackend/personal-finance-os
/plugin install personal-finance-cfo@modernbackend
```

The native path installs the skill. If you choose it, stop there. Do not also run `scripts/install_skill.py` for Claude Code, or the skill will load twice.

Update: `/plugin marketplace update modernbackend`

Uninstall: `/plugin uninstall personal-finance-cfo@modernbackend`

Format status: official Claude Code plugin documentation reviewed 2026-12-03. Live interactive install: unverified; no user-controlled Claude Code session was available. The CLI schema-validation check passes in CI.

The plugin cache scans the explicitly declared `./.agents/skills/` path plus the plugin-root default `skills/` directory; it does not recursively scan `.claude/skills/` or `.github/skills/`. Those mirrors are not plugin components. If you open this repository itself as your Claude Code workspace, its project-level `.claude/skills/` may be discovered independently; use a neutral working directory for the one-copy smoke test.

## OpenAI Codex

Add the Git-backed marketplace:

```bash
codex plugin marketplace add modernbackend/personal-finance-os
```

Then open the Plugins Directory in the Codex/ChatGPT desktop app, choose marketplace `modernbackend`, and install Personal Finance CFO.

Update: `codex plugin marketplace upgrade modernbackend`

Remove marketplace: `codex plugin marketplace remove modernbackend`

Format status: current official Codex plugin documentation reviewed 2026-12-03. Live installation: unverified. The CLI docs document marketplace add/list/upgrade/remove; they do not document a standalone `codex plugin install <name>` or a `/plugins` slash command in the Codex CLI. The desktop app's Plugins Directory is the documented install surface.

## Cursor

Native Cursor plugin packaging is intentionally omitted. The current official documentation reviewed did not establish that this repository-root marketplace layout or an external skill path is supported. No `.cursor-plugin/` manifest or Cursor plugin mirror is shipped, and no native install command is claimed. Use only an Agent Skills flow documented for the Cursor version in use.

## Manual installation: Copilot and other hosts

Requires Python 3.11+ and a local clone/download of this repository.

Preview:

```bash
python3 scripts/install_skill.py --agent all --scope user --dry-run
```

Install all configured targets:

```bash
python3 scripts/install_skill.py --agent all --scope user
```

Install one target:

```bash
python3 scripts/install_skill.py --agent copilot --scope user
```

The existing installer remains available for Claude and Codex, but do not use it for a host where you have installed the native plugin unless you intentionally want a second copy. The installer does not overwrite an existing skill unless `--force` is supplied.

## Source and mirrors

Edit only `.agents/skills/personal-finance-cfo/`. Run `python3 scripts/sync_skills.py` to regenerate Claude and Copilot mirrors. `python3 scripts/sync_skills.py --check` verifies exact parity.

## Verification status

| Host | Format/documentation | Live install |
|---|---|---|
| Claude Code | Official plugin docs reviewed 2026-12-03; CLI schema validation passes in CI | Unverified — no live install |
| Codex | Official plugin docs reviewed 2026-12-03 | Unverified — no live install |
| Cursor | Native packaging intentionally skipped; format not sufficiently verified | Not applicable |
| GitHub Copilot | Existing manual Agent Skill path | Unverified — no live install |

No host is described as runtime-verified without a real installation.

## Safety

The skill does not connect to banks or perform financial transactions. Use synthetic data for tests. Never share passwords, PINs, OTPs, CVVs or banking credentials.
