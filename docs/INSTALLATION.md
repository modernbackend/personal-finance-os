# Installing the Personal Finance CFO skill

The canonical portable skill is stored at `.agents/skills/personal-finance-cfo/`. It uses the Agent Skills format: a directory containing `SKILL.md` and supporting references.

## Generic setup

1. Clone or download this repository.
2. Copy the complete `.agents/skills/personal-finance-cfo/` directory into the skill discovery location supported by your agent.
3. Restart or refresh the agent if required.
4. Confirm the skill is discovered.
5. Supply only the private financial files needed for the task.

## Platform notes

Skill discovery paths and tool capabilities vary by product and version. Check the current documentation for the exact version you use:
- Codex and other compatible agents: project or user-level skills directory; `.agents/skills/` is the repository location used here.
- Claude Code: copy the skill into the supported `.claude/skills/` location.
- Gemini CLI: use the skills mechanism and discovery path supported by your installed Gemini CLI version.
- Cursor: use the current Agent Skills support and documented project skill location.
- Other LLMs: provide `SKILL.md` and its referenced Markdown documents as system/project instructions or attach them as knowledge files.

The skill instructions are portable Markdown; local file access, script execution, database access, and connector permissions are platform-specific. The initial CFO skill does not itself create a SQLite database or connect to a bank.

## Private data

Keep your SQLite database, statements, exports, and backups outside the public repository. Do not paste bank credentials, PINs, OTPs, CVVs, or passwords into an LLM. Before sending any raw financial records to a hosted model, review the provider's data handling settings and explicitly approve that disclosure.
