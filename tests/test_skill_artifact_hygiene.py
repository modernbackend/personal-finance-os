import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / ".agents/skills/personal-finance-cfo"
MIRRORS = (
    ROOT / ".claude/skills/personal-finance-cfo",
    ROOT / ".github/skills/personal-finance-cfo",
)


def run(*args, cwd=ROOT):
    return subprocess.run(
        [sys.executable, *map(str, args)],
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
    )


def test_generated_bytecode_is_ignored_by_validation_mirrors_package_and_install(tmp_path):
    """Regression: test execution can create bytecode inside the canonical skill."""
    caches = [CANONICAL / "scripts" / "__pycache__"]
    caches.extend(mirror / "scripts" / "__pycache__" for mirror in MIRRORS)
    for cache in caches:
        cache.mkdir(parents=True, exist_ok=True)
        (cache / "hygiene_probe.pyc").write_bytes(b"not executable; synthetic test marker")

    try:
        mirror_check = run("scripts/sync_skills.py", "--check")
        assert mirror_check.returncode == 0, mirror_check.stdout + mirror_check.stderr

        validation = run("scripts/validate_skill.py")
        assert validation.returncode == 0, validation.stdout + validation.stderr

        output_dir = tmp_path / "dist"
        packaged = run(
            "scripts/package_skill.py",
            "--version",
            "hygiene-test",
            "--output-dir",
            output_dir,
        )
        assert packaged.returncode == 0, packaged.stdout + packaged.stderr
        archive_path = output_dir / "personal-finance-cfo-hygiene-test.zip"
        with zipfile.ZipFile(archive_path) as archive:
            names = archive.namelist()
        assert not any(name.endswith(".pyc") for name in names)
        assert not any("__pycache__" in name.split("/") for name in names)

        install_root = tmp_path / "install"
        installed = run(
            "scripts/install_skill.py",
            "--agent",
            "codex",
            "--scope",
            "project",
            "--project-dir",
            install_root,
        )
        assert installed.returncode == 0, installed.stdout + installed.stderr
        installed_skill = install_root / ".agents/skills/personal-finance-cfo"
        assert not list(installed_skill.rglob("*.pyc"))
        assert not list(installed_skill.rglob("__pycache__"))
    finally:
        for cache in caches:
            if cache.exists():
                for child in cache.iterdir():
                    child.unlink()
                cache.rmdir()
