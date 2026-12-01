#!/usr/bin/env python3
"""Install the PFOS Agent Skill for Claude Code, Codex, and GitHub Copilot."""
import argparse, shutil, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/".agents/skills/personal-finance-cfo"
PATHS={"claude":(".claude/skills",".claude/skills"),"codex":(".agents/skills",".agents/skills"),"copilot":(".github/skills",".copilot/skills")}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--agent",choices=[*PATHS,"all"],default="all")
    p.add_argument("--scope",choices=["user","project"],default="user")
    p.add_argument("--project-dir",type=Path,default=Path.cwd())
    p.add_argument("--force",action="store_true",help="update files in an existing skill folder; extra local files are preserved")
    p.add_argument("--dry-run",action="store_true")
    a=p.parse_args()
    if not (SOURCE/"SKILL.md").is_file(): p.error("Canonical skill not found")
    selected=list(PATHS) if a.agent=="all" else [a.agent]; skipped=False
    for agent in selected:
        project,user=PATHS[agent]
        base=a.project_dir.expanduser().resolve() if a.scope=="project" else Path.home()
        dest=base/(project if a.scope=="project" else user)/SOURCE.name
        print(f"{agent}: {dest}")
        if a.dry_run: continue
        if dest.exists() and not a.force:
            print("  SKIP: already exists; use --force to update",file=sys.stderr); skipped=True; continue
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copytree(SOURCE,dest,dirs_exist_ok=a.force)
        print("  installed")
    return 1 if skipped else 0
if __name__=="__main__": raise SystemExit(main())
