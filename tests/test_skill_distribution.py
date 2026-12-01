import subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def run(*args): return subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,text=True,capture_output=True)
def test_skill_validation_and_mirrors():
    r=run("scripts/validate_skill.py"); assert r.returncode==0,r.stdout+r.stderr
def test_installer_dry_run(tmp_path):
    r=run("scripts/install_skill.py","--agent","all","--scope","project","--project-dir",tmp_path,"--dry-run")
    assert r.returncode==0,r.stdout+r.stderr
    assert all(x in r.stdout for x in ("claude","codex","copilot"))
def test_installer_does_not_overwrite_without_force(tmp_path):
    d=tmp_path/".agents/skills/personal-finance-cfo"; d.mkdir(parents=True); (d/"keep.txt").write_text("keep")
    r=run("scripts/install_skill.py","--agent","codex","--scope","project","--project-dir",tmp_path)
    assert r.returncode==1 and (d/"keep.txt").read_text()=="keep"
