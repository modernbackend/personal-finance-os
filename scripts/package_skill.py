"""Package only the portable CFO skill, references, and license into a versioned ZIP."""
import argparse, hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/".agents/skills/personal-finance-cfo"
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--version",required=True)
    p.add_argument("--output-dir",type=Path,default=ROOT/"dist")
    a=p.parse_args()
    if not (SOURCE/"SKILL.md").is_file(): p.error("Missing SKILL.md")
    a.output_dir.mkdir(parents=True,exist_ok=True)
    out=a.output_dir/f"personal-finance-cfo-{a.version}.zip"
    with ZipFile(out,"w",ZIP_DEFLATED) as z:
        for f in sorted(SOURCE.rglob("*")):
            if f.is_file(): z.write(f,Path(SOURCE.name)/f.relative_to(SOURCE))
        if (ROOT/"LICENSE").is_file(): z.write(ROOT/"LICENSE","LICENSE")
    digest=hashlib.sha256(out.read_bytes()).hexdigest()
    out.with_suffix(out.suffix+".sha256").write_text(f"{digest}  {out.name}\n",encoding="utf-8")
    print(f"Created {out}\nSHA-256 {digest}")
    return 0
if __name__=="__main__": raise SystemExit(main())
