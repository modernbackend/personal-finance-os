#!/usr/bin/env python3
"""Validate every canonical Agent Skill and generated platform mirrors.

This intentionally uses only the Python standard library; it supports the
frontmatter subset used by Agent Skills without requiring a YAML dependency.
"""
from __future__ import annotations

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
