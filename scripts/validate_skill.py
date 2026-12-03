#!/usr/bin/env python3
"""Validate every canonical Agent Skill and generated platform mirrors.

This intentionally uses only the Python standard library; it supports the
frontmatter subset used by Agent Skills without requiring a YAML dependency.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / ".agents" / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"!??\[[^\]]*\]\(([^)]+)\)")
XML_RE = re.compile(r"<\/?[A-Za-z][^>]*>")
FORBIDDEN_NAME_TERMS = ("anthropic", "claude")


def _display_path(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def _scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(document: str) -> tuple[dict[str, object], str]:
    """Parse scalar, folded/literal, and one-level mapping frontmatter."""
    lines = document.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise ValueError("frontmatter closing delimiter missing") from exc

    data: dict[str, object] = {}
    i = 1
    while i < end:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line.startswith((" ", "\t")) or ":" not in line:
            raise ValueError(f"invalid frontmatter line {i + 1}: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        raw = raw.strip()
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", key):
            raise ValueError(f"invalid frontmatter key: {key}")
        if key in data:
            raise ValueError(f"duplicate frontmatter key: {key}")
        if raw in (">", "|", ">-", "|-", ">+", "|+"):
            block: list[str] = []
            i += 1
            while i < end and (not lines[i].strip() or lines[i].startswith((" ", "\t"))):
                block.append(lines[i].strip())
                i += 1
            data[key] = (" " if raw.startswith(">") else "\n").join(
                part for part in block if part or raw.startswith("|")
            ).strip()
            continue
        if raw == "":
            nested: dict[str, str] = {}
            i += 1
            while i < end and lines[i].startswith((" ", "\t")):
                nested_line = lines[i].strip()
                if nested_line and not nested_line.startswith("#"):
                    if ":" not in nested_line:
                        raise ValueError(f"invalid mapping entry: {nested_line}")
                    nested_key, nested_value = nested_line.split(":", 1)
                    nested_value = nested_value.strip()
                    if nested_key in nested:
                        raise ValueError(f"duplicate mapping key: {nested_key}")
                    if nested_value.startswith(("[", "{")) or nested_value in ("null", "~"):
                        raise ValueError(f"metadata.{nested_key} must be a string")
                    nested[nested_key] = _scalar(nested_value)
                i += 1
            data[key] = nested
            continue
        if raw.startswith(("[", "{")) or raw in ("null", "~"):
            data[key] = raw
        else:
            data[key] = _scalar(raw)
        i += 1
    return data, "\n".join(lines[end + 1 :])


def _validate_skill(skill_dir: Path, errors: list[str]) -> None:
    path = skill_dir / "SKILL.md"
    prefix = _display_path(path)
    if not path.is_file():
        errors.append(f"{prefix}: missing SKILL.md")
        return
    document = path.read_text(encoding="utf-8")
    try:
        metadata, body = parse_frontmatter(document)
    except ValueError as exc:
        errors.append(f"{prefix}: {exc}")
        return

    name = metadata.get("name")
    if not isinstance(name, str) or not name:
        errors.append(f"{prefix}: frontmatter name is required and must be a string")
    else:
        if not 1 <= len(name) <= 64 or not NAME_RE.fullmatch(name):
            errors.append(f"{prefix}: name must be 1-64 chars, lowercase kebab-case")
        if name != skill_dir.name:
            errors.append(f"{prefix}: name must match skill directory ({skill_dir.name})")
        if any(term in name.lower() for term in FORBIDDEN_NAME_TERMS):
            errors.append(f"{prefix}: name must not contain Anthropic/Claude branding")
        if XML_RE.search(name):
            errors.append(f"{prefix}: name must not contain XML tags")

    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{prefix}: description is required and must be a string")
    else:
        if len(description.strip()) > 1024:
            errors.append(f"{prefix}: description exceeds 1024 characters")
        if XML_RE.search(description):
            errors.append(f"{prefix}: description must not contain XML tags")

    compatibility = metadata.get("compatibility")
    if compatibility is not None and (
        not isinstance(compatibility, str) or len(compatibility) > 500
    ):
        errors.append(f"{prefix}: compatibility must be a string of at most 500 characters")

    license_value = metadata.get("license")
    if license_value is not None and not isinstance(license_value, str):
        errors.append(f"{prefix}: license must be a string")

    extra = metadata.get("metadata")
    if extra is not None:
        if not isinstance(extra, dict):
            errors.append(f"{prefix}: metadata must be a one-level mapping of strings")
        elif any(not isinstance(k, str) or not isinstance(v, str) for k, v in extra.items()):
            errors.append(f"{prefix}: metadata keys and values must be strings")

    if len(body.splitlines()) > 500:
        errors.append(f"{prefix}: SKILL.md body exceeds 500 lines")

    for match in LINK_RE.finditer(body):
        target = match.group(1).strip().split()[0].strip("<>")
        if not target or target.startswith(("#", "mailto:")) or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", target):
            continue
        local = (skill_dir / target.split("#", 1)[0]).resolve()
        try:
            local.relative_to(skill_dir.resolve())
        except ValueError:
            errors.append(f"{prefix}: relative link escapes skill directory: {target}")
            continue
        if not local.is_file():
            errors.append(f"{prefix}: broken relative link: {target}")

    for reference in skill_dir.rglob("*"):
        if not reference.is_file() or reference.suffix.lower() not in (".md", ".mdx"):
            continue
        if reference == path:
            continue
        lines = reference.read_text(encoding="utf-8").splitlines()
        if len(lines) > 100:
            opening = "\n".join(lines[:30]).lower()
            if not re.search(r"^#{1,3}\s+(contents|table of contents)\b", opening, re.M):
                errors.append(
                    f"{_display_path(reference)}: files over 100 lines need a contents list near the top"
                )




PLUGIN_MANIFESTS = {
    "claude": (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"),
    "codex": (".codex-plugin/plugin.json", ".agents/plugins/marketplace.json"),
}
RESERVED_PLUGIN_PREFIXES = ("claude-", "anthropic-", "cc-plugin-")


def _read_json(path: Path, errors: list[str]) -> dict[str, object] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{_display_path(path)}: invalid JSON ({exc})")
        return None
    if not isinstance(value, dict):
        errors.append(f"{_display_path(path)}: manifest root must be a JSON object")
        return None
    return value


def _valid_plugin_name(name: object, label: str, errors: list[str]) -> bool:
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        errors.append(f"{label}: name must be lowercase kebab-case")
        return False
    if name.startswith(RESERVED_PLUGIN_PREFIXES):
        errors.append(f"{label}: plugin name uses a reserved prefix")
        return False
    return True


def _validate_component_path(raw: object, root: Path, label: str, errors: list[str]) -> None:
    if not isinstance(raw, str) or not raw.startswith("./"):
        errors.append(f"{label}: component path must start with ./")
        return
    parts = raw[2:].replace("\\", "/").split("/")
    if ".." in parts:
        errors.append(f"{label}: component path must not contain ..")
        return
    resolved = (root / raw[2:]).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        errors.append(f"{label}: component path escapes repository root")
        return
    if not resolved.exists():
        errors.append(f"{label}: component path does not exist: {raw}")


def validate_plugin_manifests(root: Path, errors: list[str]) -> None:
    """Validate host plugin/marketplace JSON, identifiers, paths and versions."""
    skill_file = root / ".agents/skills/personal-finance-cfo/SKILL.md"
    try:
        skill_meta, _ = parse_frontmatter(skill_file.read_text(encoding="utf-8"))
        metadata = skill_meta.get("metadata")
        skill_version = metadata.get("version") if isinstance(metadata, dict) else None
    except (OSError, ValueError, AttributeError) as exc:
        errors.append(f"{_display_path(skill_file)}: cannot read canonical skill version ({exc})")
        return
    if not isinstance(skill_version, str) or not skill_version:
        errors.append("canonical SKILL.md metadata.version is required")
    skill_name = skill_meta.get("name")

    for host, (plugin_rel, marketplace_rel) in PLUGIN_MANIFESTS.items():
        plugin_path = root / plugin_rel
        marketplace_path = root / marketplace_rel
        plugin = _read_json(plugin_path, errors)
        marketplace = _read_json(marketplace_path, errors)
        if plugin is None or marketplace is None:
            continue
        plugin_name = plugin.get("name")
        if _valid_plugin_name(plugin_name, _display_path(plugin_path), errors):
            if plugin_name != skill_name:
                errors.append(f"{_display_path(plugin_path)}: name must match canonical skill name ({skill_name})")
            if plugin.get("version") != skill_version:
                errors.append(f"{_display_path(plugin_path)}: version must match SKILL.md ({skill_version})")
        skills = plugin.get("skills")
        skill_paths = skills if isinstance(skills, list) else [skills]
        if not skill_paths or any(component is None for component in skill_paths):
            errors.append(f"{_display_path(plugin_path)}: at least one skills component path is required")
        for component in skill_paths:
            if component is not None:
                _validate_component_path(component, root, f"{_display_path(plugin_path)} skills", errors)

        market_name = marketplace.get("name")
        if not isinstance(market_name, str) or not NAME_RE.fullmatch(market_name):
            errors.append(f"{_display_path(marketplace_path)}: marketplace name must be lowercase kebab-case")
        entries = marketplace.get("plugins")
        if not isinstance(entries, list) or not entries:
            errors.append(f"{_display_path(marketplace_path)}: plugins must be a non-empty array")
            continue
        names = []
        for index, entry in enumerate(entries):
            label = f"{_display_path(marketplace_path)} plugins[{index}]"
            if not isinstance(entry, dict):
                errors.append(f"{label}: entry must be an object")
                continue
            entry_name = entry.get("name")
            if _valid_plugin_name(entry_name, label, errors):
                names.append(entry_name)
            if entry_name != plugin_name:
                errors.append(f"{label}: plugin name must match {host} plugin manifest")
            if entry.get("version") is not None and entry.get("version") != skill_version:
                errors.append(f"{label}: version must match SKILL.md ({skill_version})")
            source = entry.get("source")
            if host == "claude":
                _validate_component_path(source, root, f"{label} source", errors)
            elif not (
                isinstance(source, dict)
                and source.get("source") == "url"
                and source.get("url") == "https://github.com/modernbackend/personal-finance-os.git"
            ):
                errors.append(f"{label}: Codex source must be the documented Git URL source")
        if names and plugin_name not in names:
            errors.append(f"{_display_path(marketplace_path)}: marketplace does not contain plugin {plugin_name}")


def main() -> int:
    errors: list[str] = []
    if not SKILLS_ROOT.is_dir():
        print(f"ERROR: missing skills directory: {SKILLS_ROOT}", file=sys.stderr)
        return 1
    skill_dirs = sorted(p for p in SKILLS_ROOT.iterdir() if p.is_dir())
    if not skill_dirs:
        errors.append(".agents/skills must contain at least one skill directory")
    for skill_dir in skill_dirs:
        _validate_skill(skill_dir, errors)
    validate_plugin_manifests(ROOT, errors)

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1

    sync = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "sync_skills.py"), "--check"],
        cwd=ROOT,
        check=False,
    )
    if sync.returncode:
        return sync.returncode
    print(f"Validated {len(skill_dirs)} canonical skill(s), frontmatter, links, and mirrors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
