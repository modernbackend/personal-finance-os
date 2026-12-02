#!/usr/bin/env python3
"""Install the PFOS Agent Skill for Claude Code, Codex, and GitHub Copilot."""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / ".agents/skills/personal-finance-cfo"
PATHS = {
    "claude": (".claude/skills", ".claude/skills"),
    "codex": (".agents/skills", ".agents/skills"),
    "copilot": (".github/skills", ".copilot/skills"),
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=[*PATHS, "all"], default="all")
    parser.add_argument("--scope", choices=["user", "project"], default="user")
    parser.add_argument("--project-dir", type=Path, default=Path.cwd())
    parser.add_argument(
        "--force",
        action="store_true",
        help="update files in an existing skill folder; extra local files are preserved",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not (SOURCE / "SKILL.md").is_file():
        parser.error("Canonical skill not found")
    selected = list(PATHS) if args.agent == "all" else [args.agent]
    skipped = False
    for agent in selected:
        project, user = PATHS[agent]
        base = (
            args.project_dir.expanduser().resolve()
            if args.scope == "project"
            else Path.home()
        )
        destination = base / (project if args.scope == "project" else user) / SOURCE.name
        print(f"{agent}: {destination}")
        if args.dry_run:
            continue
        if destination.exists() and not args.force:
            print("  SKIP: already exists; use --force to update", file=sys.stderr)
            skipped = True
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(
            SOURCE,
            destination,
            dirs_exist_ok=args.force,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        print("  installed")
    return 1 if skipped else 0


if __name__ == "__main__":
    raise SystemExit(main())
