#!/usr/bin/env python3
"""Validate skill frontmatter, local references, and platform mirror parity."""
import re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; SKILL=ROOT/".agents/skills/personal-finance-cfo/SKILL.md"
def main():
    errors=[]; text=SKILL.read_text(encoding="utf-8")
    if not text.startswith("---\n"): errors.append("SKILL.md must start with YAML frontmatter")
    else:
        end=text.find("\n---\n",4); front=text[4:end] if end>=0 else ""
        if end<0: errors.append("frontmatter closing delimiter missing")
        name=re.search(r"^name:\s*(\S+)\s*$",front,re.M)
        desc=re.search(r"^description:\s*>?\s*\n((?:[ \t]+.*\n?)+)",front,re.M)
        if not name: errors.append("frontmatter name is required")
        elif not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",name.group(1)) or len(name.group(1))>64: errors.append("name must be lowercase kebab-case, max 64 chars")
        elif name.group(1)!=SKILL.parent.name: errors.append("frontmatter name must match directory")
        if not desc: errors.append("frontmatter description is required")
        elif len(" ".join(x.strip() for x in desc.group(1).splitlines()))>1024: errors.append("description exceeds 1024 chars")
    for target in re.findall(r"\]\(([^)]+)\)",text):
        if "://" not in target and not target.startswith("#") and not (SKILL.parent/target).resolve().is_file(): errors.append(f"broken reference: {target}")
    if errors: print("\n".join("ERROR: "+x for x in errors),file=sys.stderr); return 1
    r=subprocess.run([sys.executable,str(ROOT/"scripts/sync_skills.py"),"--check"],cwd=ROOT)
    if r.returncode: return r.returncode
    print("Skill metadata and relative links are valid."); return 0
if __name__=="__main__": raise SystemExit(main())
