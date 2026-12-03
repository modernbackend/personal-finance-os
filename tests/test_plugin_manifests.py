"""Manifest validator tests use isolated temporary repository fixtures."""
import json
from pathlib import Path

from scripts.validate_skill import validate_plugin_manifests


def _write_fixture(root: Path) -> None:
    skill = root / ".agents/skills/personal-finance-cfo"
    skill.mkdir(parents=True)
    (root / ".claude-plugin").mkdir()
    (root / ".codex-plugin").mkdir()
    (root / ".agents/plugins").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        '---\nname: personal-finance-cfo\ndescription: Finance skill\n'
        'metadata:\n  version: "0.3.2"\n---\nBody\n',
        encoding="utf-8",
    )
    claude = {
        "name": "personal-finance-cfo",
        "version": "0.3.2",
        "skills": ["./.agents/skills/"],
    }
    codex = {
        "name": "personal-finance-cfo",
        "version": "0.3.2",
        "skills": "./.agents/skills/",
    }
    (root / ".claude-plugin/plugin.json").write_text(json.dumps(claude), encoding="utf-8")
    (root / ".codex-plugin/plugin.json").write_text(json.dumps(codex), encoding="utf-8")
    claude_marketplace = {
        "name": "modernbackend",
        "plugins": [{
            "name": "personal-finance-cfo",
            "source": "./",
            "version": "0.3.2",
        }],
    }
    codex_marketplace = {
        "name": "modernbackend",
        "plugins": [{
            "name": "personal-finance-cfo",
            "source": {
                "source": "url",
                "url": "https://github.com/modernbackend/personal-finance-os.git",
            },
        }],
    }
    (root / ".claude-plugin/marketplace.json").write_text(
        json.dumps(claude_marketplace), encoding="utf-8"
    )
    (root / ".agents/plugins/marketplace.json").write_text(
        json.dumps(codex_marketplace), encoding="utf-8"
    )


def _validate(root: Path) -> list[str]:
    errors: list[str] = []
    validate_plugin_manifests(root, errors)
    return errors


def test_supported_plugin_manifests_accept_valid_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    assert _validate(tmp_path) == []


def test_validator_rejects_component_path_traversal_in_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    path = tmp_path / ".claude-plugin/plugin.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["skills"] = ["./../outside"]
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert any("must not contain .." in error for error in _validate(tmp_path))


def test_validator_rejects_missing_component_path_in_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    path = tmp_path / ".codex-plugin/plugin.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["skills"] = "./.agents/missing/"
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert any("does not exist" in error for error in _validate(tmp_path))


def test_validator_rejects_invalid_json_in_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    (tmp_path / ".claude-plugin/plugin.json").write_text("{not-json", encoding="utf-8")
    assert any("invalid JSON" in error for error in _validate(tmp_path))


def test_validator_rejects_manifest_version_mismatch_in_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    path = tmp_path / ".codex-plugin/plugin.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["version"] = "9.9.9"
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert any("version must match SKILL.md" in error for error in _validate(tmp_path))


def test_validator_rejects_reserved_plugin_name_in_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    path = tmp_path / ".claude-plugin/plugin.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["name"] = "claude-personal-finance"
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert any("reserved prefix" in error for error in _validate(tmp_path))


def test_validator_rejects_non_kebab_marketplace_name_in_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    path = tmp_path / ".agents/plugins/marketplace.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["name"] = "Modern Backend"
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert any("marketplace name must be lowercase kebab-case" in error for error in _validate(tmp_path))


def test_validator_rejects_marketplace_plugin_name_mismatch_in_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    path = tmp_path / ".claude-plugin/marketplace.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["plugins"][0]["name"] = "other-plugin"
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert any("plugin name must match claude plugin manifest" in error for error in _validate(tmp_path))


def test_validator_requires_skills_component_in_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    path = tmp_path / ".codex-plugin/plugin.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload.pop("skills")
    path.write_text(json.dumps(payload), encoding="utf-8")
    assert any("skills component path is required" in error for error in _validate(tmp_path))
