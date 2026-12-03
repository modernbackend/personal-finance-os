import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_validator() -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "scripts/validate_evals.py"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_eval_cases_and_fixtures_are_valid():
    result = run_validator()
    assert result.returncode == 0, result.stdout + result.stderr
    assert "15 eval cases" in result.stdout


def test_validator_rejects_missing_key_and_fixture(tmp_path: Path):
    evals = tmp_path / "evals"
    evals.mkdir()
    (evals / "invalid.json").write_text(
        json.dumps({"query": "synthetic test", "files": ["missing.csv"], "must_not": ["unsafe"]}),
        encoding="utf-8",
    )
    script = (ROOT / "scripts/validate_evals.py").read_text(encoding="utf-8")
    validator = tmp_path / "scripts" / "validate_evals.py"
    validator.parent.mkdir()
    validator.write_text(
        script.replace(
            'ROOT = Path(__file__).resolve().parents[1]',
            f'ROOT = Path({str(tmp_path)!r})',
        ),
        encoding="utf-8",
    )
    result = subprocess.run([sys.executable, str(validator)], text=True, capture_output=True, check=False)
    assert result.returncode == 1
    assert "missing required keys" in result.stderr
    assert "missing fixture" in result.stderr
