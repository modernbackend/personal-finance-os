# Installing Personal Finance CFO

## Claude Code (recommended)

```text
/plugin marketplace add https://github.com/modernbackend/personal-finance-os
/plugin install personal-finance-cfo@modernbackend
```

The native path installs the skill. If you choose it, stop there. Do not also run `scripts/install_skill.py` for Claude Code, or the skill will load twice.

Update: `/plugin marketplace update modernbackend`

Uninstall: `/plugin uninstall personal-finance-cfo@modernbackend`

Status: runtime unverified; official Claude Code documentation reviewed 2026-12-02. The CLI schema-validation check passes in CI, but no interactive installation was performed.

The plugin cache scans the explicitly declared `./.agents/skills/` path plus the plugin-root default `skills/` directory; it does not recursively scan `.claude/skills/` or `.github/skills/`. Those mirrors are not plugin components. If you open this repository itself as your Claude Code workspace, its project-level `.claude/skills/` may be discovered independently of the installed plugin; perform the one-copy smoke test from a neutral working directory to isolate plugin discovery.

## OpenAI Codex

Add the Git-backed marketplace:

```bash
codex plugin marketplace add modernbackend/personal-finance-os
```

Then open `/plugins`, choose marketplace `modernbackend`, and install Personal Finance CFO.

Update: `codex plugin marketplace upgrade modernbackend`

Remove: `codex plugin marketplace remove modernbackend`

The official Codex guide documents marketplace add/upgrade/remove and the `/plugins` browser. It does not document a standalone CLI install subcommand. Runtime remains unverified; documentation reviewed 2026-12-02.

## Cursor

The plugin format supports `.cursor-plugin/plugin.json` and the generated skill mirror.

For Teams or Enterprise, an administrator can import the GitHub repository as a team marketplace from **Dashboard → Plugins & MCPs → New marketplace → Import from a repository**, then add/review the plugin and make it available to the team.

For an individual local smoke test, copy the repository root to `~/.cursor/plugins/local/personal-finance-cfo`, restart Cursor or run **Developer: Reload Window**, then confirm the skill under **Customize → Plugins**. Manage or uninstall it from Customize. Local-plugin symlinks that resolve outside `~/.cursor/plugins/local` are skipped.

Runtime remains unverified; Cursor plugin documentation reviewed 2026-12-02 (docs last updated 2026-11-28). Local plugin imports may be disabled by Enterprise policy.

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

Edit only `.agents/skills/personal-finance-cfo/`. Run `python3 scripts/sync_skills.py` to regenerate Claude, Copilot and Cursor mirrors. `python3 scripts/sync_skills.py --check` verifies exact parity.

## Verification status

| Host | Format/documentation | Live install |
|---|---|---|
| Claude Code | Official plugin docs reviewed 2026-12-02 | Unverified — no live install |
| Codex | Official plugin docs reviewed 2026-12-02 | Unverified — no live install |
| Cursor | Official plugin/skills docs reviewed 2026-12-02 | Unverified — no live install |
| GitHub Copilot | Existing manual Agent Skill path | Unverified — no live install |

No host is described as runtime-verified without a real installation.

## Safety

The skill does not connect to banks or perform financial transactions. Use synthetic data for tests. Never share passwords, PINs, OTPs, CVVs or banking credentials.
