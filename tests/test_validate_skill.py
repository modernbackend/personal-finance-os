from pathlib import Path

import pytest

from scripts.validate_skill import _validate_skill, parse_frontmatter


def test_parse_folded_description_and_metadata():
    metadata, body = parse_frontmatter(
        '---\nname: sample-skill\ndescription: >\n  First line\n  second line\n'
        'metadata:\n  version: "1.0"\n  author: team\n---\n\nBody\n'
    )
    assert metadata["description"] == "First line second line"
    assert metadata["metadata"] == {"version": "1.0", "author": "team"}
    assert body == "\nBody"


def test_parse_literal_description_preserves_newlines():
    metadata, _ = parse_frontmatter(
        "---\nname: sample-skill\ndescription: |\n  first\n  second\n---\n"
    )
    assert metadata["description"] == "first\nsecond"


@pytest.mark.parametrize(
    ("frontmatter", "message"),
    [
        ("name: bad_name\ndescription: ok", "lowercase kebab-case"),
        ("name: Sample\ndescription: ok", "lowercase kebab-case"),
        ("name: " + "a" * 65 + "\ndescription: ok", "lowercase kebab-case"),
        ("name: claude-helper\ndescription: ok", "branding"),
        ("name: sample-skill\ndescription: " + "x" * 1025, "1024"),
        ("name: sample-skill\ndescription: <tag>bad</tag>", "XML tags"),
    ],
)
def test_validator_rejects_invalid_metadata(tmp_path: Path, frontmatter: str, message: str):
    skill = tmp_path / "sample-skill"
    skill.mkdir()
    (skill / "SKILL.md").write_text(f"---\n{frontmatter}\n---\n\nBody\n", encoding="utf-8")
    errors = []
    _validate_skill(skill, errors)
    assert any(message in error for error in errors), errors


def test_validator_requires_directory_name_match(tmp_path: Path):
    skill = tmp_path / "sample-skill"
    skill.mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: other-skill\ndescription: valid description\n---\nBody\n",
        encoding="utf-8",
    )
    errors = []
    _validate_skill(skill, errors)
    assert any("match skill directory" in error for error in errors)


def test_validator_checks_compatibility_length(tmp_path: Path):
    skill = tmp_path / "sample-skill"
    skill.mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: sample-skill\ndescription: valid\ncompatibility: "
        + "x" * 501
        + "\n---\nBody\n",
        encoding="utf-8",
    )
    errors = []
    _validate_skill(skill, errors)
    assert any("compatibility" in error for error in errors)


def test_validator_checks_relative_links(tmp_path: Path):
    skill = tmp_path / "sample-skill"
    skill.mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: sample-skill\ndescription: valid\n---\n\n[missing](missing.md)\n",
        encoding="utf-8",
    )
    errors = []
    _validate_skill(skill, errors)
    assert any("broken relative link" in error for error in errors)


def test_validator_rejects_relative_link_escape(tmp_path: Path):
    skill = tmp_path / "sample-skill"
    skill.mkdir()
    (skill / "SKILL.md").write_text(
        "---\nname: sample-skill\ndescription: valid\n---\n\n[escape](../outside.md)\n",
        encoding="utf-8",
    )
    errors = []
    _validate_skill(skill, errors)
    assert any("escapes skill directory" in error for error in errors)


def test_validator_checks_long_reference_contents(tmp_path: Path):
    skill = tmp_path / "sample-skill"
    refs = skill / "references"
    refs.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: sample-skill\ndescription: valid\n---\nBody\n",
        encoding="utf-8",
    )
    (refs / "long.md").write_text("\n".join(f"Line {i}" for i in range(105)), encoding="utf-8")
    errors = []
    _validate_skill(skill, errors)
    assert any("contents list" in error for error in errors)


def test_validator_accepts_contents_heading_for_long_reference(tmp_path: Path):
    skill = tmp_path / "sample-skill"
    refs = skill / "references"
    refs.mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: sample-skill\ndescription: valid\n---\nBody\n",
        encoding="utf-8",
    )
    (refs / "long.md").write_text(
        "# Reference\n\n## Contents\n- [Part](#part)\n\n" + "\n".join(f"Line {i}" for i in range(105)),
        encoding="utf-8",
    )
    errors = []
    _validate_skill(skill, errors)
    assert not errors, errors


def test_parser_rejects_duplicate_keys_and_missing_closing_delimiter():
    with pytest.raises(ValueError, match="duplicate"):
        parse_frontmatter("---\nname: one\nname: two\n---\n")
    with pytest.raises(ValueError, match="closing delimiter"):
        parse_frontmatter("---\nname: one\n")
