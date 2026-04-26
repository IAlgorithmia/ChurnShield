# Skills Directory Standard

This directory stores reusable task-specific skill packs for AI agents.

## Canonical Structure

Each skill should be a kebab-case folder:

```text
skills/
  <skill-name>/
    SKILL.md                # Required
    references/             # Optional supporting docs/checklists
    scripts/                # Optional helper scripts invoked by SKILL.md
    assets/                 # Optional templates/output formats
```

## Required Rules

- `SKILL.md` must exist in every skill folder.
- `SKILL.md` must define:
  - purpose
  - trigger phrases or usage criteria
  - execution process
  - output format
- Any relative file path referenced in `SKILL.md` must exist.
- Skill folders should be single-purpose and avoid cross-skill coupling.

## Best Practices

- Keep references focused and small; avoid dumping unrelated docs.
- Keep scripts deterministic and safe (no destructive defaults).
- Prefer repository-local paths in examples.
- Version updates by editing `SKILL.md` and related references together.
- Do not store secrets, tokens, or environment-specific credentials in skills.

## Current Skill Inventory

- `code-review`
- `test-writer`
- `security-audit`
- `refactor`
