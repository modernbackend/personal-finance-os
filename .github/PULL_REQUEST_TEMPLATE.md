## Summary

<!-- What changed and why? -->

## Scope

- [ ] Focused change; unrelated files are not included.
- [ ] Canonical skill source changed (if applicable); generated mirrors were synchronized.
- [ ] Documentation updated where behaviour or support claims changed.

## Verification

- [ ] `python3 scripts/validate_skill.py`
- [ ] `python3 -m pytest -q`
- [ ] `ruff check .`
- [ ] Other checks (list below)

Checks not run and reason:

## Financial integrity and privacy

- [ ] Synthetic data only; no real statements, identifiers, credentials, or private reports are included.
- [ ] Financial calculations, classification, and reconciliation behaviour are tested where relevant.
- [ ] No silent balance adjustments or unsupported financial inferences are introduced.
- [ ] Permission and data-flow implications are documented; integrations remain read-only by default.

## Compatibility and risk

<!-- Supported versions, migration impact, limitations, and known risks. -->
