"""Package only the portable CFO skill, references, and license into a versioned ZIP."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / ".agents/skills/personal-finance-cfo"


def _is_generated_bytecode(path: Path) -> bool:
    return path.name == "__pycache__" or path.suffix == ".pyc"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    if not (SOURCE / "SKILL.md").is_file():
        parser.error("Missing SKILL.md")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = args.output_dir / f"personal-finance-cfo-{args.version}.zip"
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path in sorted(SOURCE.rglob("*")):
            if not path.is_file():
                continue
            if _is_generated_bytecode(path) or any(
                parent.name == "__pycache__" for parent in path.parents
            ):
                continue
            archive.write(path, Path(SOURCE.name) / path.relative_to(SOURCE))
        license_path = ROOT / "LICENSE"
        if license_path.is_file():
            archive.write(license_path, "LICENSE")
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix(output.suffix + ".sha256").write_text(
        f"{digest}  {output.name}\\n", encoding="utf-8"
    )
    print(f"Created {output}\\nSHA-256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
