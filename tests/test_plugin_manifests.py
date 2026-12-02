from pathlib import Path
import json

from scripts.validate_skill import validate_plugin_manifests


def _write_fixture(root: Path, *, invalid: bool = False) -> None:
    (root / ".agents/skills/personal-finance-cfo").mkdir(parents=True)
    (root / ".claude-plugin").mkdir()
    (root / ".codex-plugin").mkdir()
    (root / ".agents/plugins").mkdir()
    (root / ".cursor-plugin/skills/personal-finance-cfo").mkdir(parents=True)
    (root / ".agents/skills/personal-finance-cfo/SKILL.md").write_text(
        '---\nname: personal-finance-cfo\ndescription: Finance skill\nmetadata:\n  version: "0.3.2"\n---\nBody\n',
        encoding="utf-8",
    )
    plugin = {"name":"personal-finance-cfo","version":"0.3.2","skills":"./.agents/skills/"}
    if invalid:
        plugin["skills"] = "./../outside"
    for directory in (".claude-plugin", ".codex-plugin", ".cursor-plugin"):
        payload = dict(plugin)
        if directory == ".claude-plugin":
            payload["skills"] = ["./.agents/skills/"]
        if directory == ".cursor-plugin":
            payload["skills"] = "./.cursor-plugin/skills/"
        (root / directory / "plugin.json").write_text(json.dumps(payload), encoding="utf-8")
    marketplaces = {
        ".claude-plugin/marketplace.json": {"name":"modernbackend","plugins":[{"name":"personal-finance-cfo","source":"./","version":"0.3.2"}]},
        ".agents/plugins/marketplace.json": {"name":"modernbackend","plugins":[{"name":"personal-finance-cfo","source":{"source":"url","url":"https://github.com/modernbackend/personal-finance-os"}}]},
        ".cursor-plugin/marketplace.json": {"name":"modernbackend","plugins":[{"name":"personal-finance-cfo","source":"./","version":"0.3.2"}]},
    }
    for path, payload in marketplaces.items():
        (root / path).write_text(json.dumps(payload), encoding="utf-8")


def test_plugin_manifests_accept_valid_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path)
    errors = []
    validate_plugin_manifests(tmp_path, errors)
    assert errors == []


def test_plugin_manifests_reject_invalid_component_path_tmp_path_fixture(tmp_path: Path):
    _write_fixture(tmp_path, invalid=True)
    errors = []
    validate_plugin_manifests(tmp_path, errors)
    assert any("must not contain .." in error for error in errors), errors
