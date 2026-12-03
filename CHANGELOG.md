# Changelog

## Unreleased

### Added
- Native Claude Code, Codex and Cursor plugin packaging with a canonical skill source and generated mirrors.
- Standard-library plugin manifest validation and fixture-backed positive/negative tests.
- Codex skill metadata and host-specific installation/update/removal guidance.

### Changed
- Personal Finance CFO skill metadata version is 0.3.2; plugin versions are validated against this single source.
- Skill synchronization now generates the Cursor plugin mirror and includes `agents/openai.yaml` in all mirrors.
- Claude Code marketplace and plugin validation is added to CI.

### Fixed
- Removed two obsolete placeholder optimisation eval cases and added eight complete synthetic JSON fixtures for the eight supported optimisation evals.
- Corrected the eval-count assertion to match the seven baseline and eight optimisation cases.
- Removed unused imports found by Ruff in the canonical optimisation script and its tests.
- Updated Claude Code CI to validate the marketplace manifest directly, rather than interpreting the repository root only as a plugin directory.

### Verification boundaries
- Official host documentation was checked on 2026-12-02.
- Live Claude Code, Codex and Cursor installation is not claimed; manual host verification remains required.
- Synthetic data only; no real financial data is included.
