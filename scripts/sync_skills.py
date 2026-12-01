#!/usr/bin/env python3
"""Synchronize canonical skill source to Claude Code and Copilot discovery paths."""
import argparse, filecmp, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/".agents/skills/personal-finance-cfo"
TARGETS=(ROOT/".claude/skills/personal-finance-cfo",ROOT/".github/skills/personal-finance-cfo")
def inventory(p): return {x.relative_to(p).as_posix() for x in p.rglob("*") if x.is_file()}
def synced(a,b):
    return b.is_dir() and inventory(a)==inventory(b) and all(filecmp.cmp(a/x,b/x,shallow=False) for x in inventory(a))
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--check",action="store_true"); args=ap.parse_args()
    if not (SOURCE/"SKILL.md").is_file(): ap.error(f"Missing canonical skill: {SOURCE}")
    bad=[]
    for target in TARGETS:
        if args.check:
            if not synced(SOURCE,target): bad.append(target)
        else:
            if target.exists(): shutil.rmtree(target)
            target.parent.mkdir(parents=True,exist_ok=True); shutil.copytree(SOURCE,target)
            print("Synced",target.relative_to(ROOT))
    if bad:
        print("Out of sync:",*(str(x.relative_to(ROOT)) for x in bad),sep="\n"); return 1
    if args.check: print("All platform mirrors are synchronized.")
    return 0
if __name__=="__main__": raise SystemExit(main())
