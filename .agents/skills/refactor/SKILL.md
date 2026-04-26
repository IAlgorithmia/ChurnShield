# Skill: Refactor

## Purpose
Improve code quality, readability, and maintainability without changing observable
behaviour. Tests must pass before and after every change.

## Trigger Phrases
Load this skill when: refactor, clean up, restructure, simplify, extract, too complex,
too long, duplicated code, code smell, technical debt, DRY principle, hard to read.

## Refactoring Principles
Load `references/refactor-patterns.md` for concrete before/after examples.

1. **Green before you start** — tests must pass at baseline
2. **One refactor at a time** — single transformation per commit
3. **Extract, then simplify** — remove duplication first, then simplify each part
4. **Name before restructuring** — rename for clarity before moving things around
5. **Delete dead code** — unreachable code is noise, not safety

## Process
1. Run tests — establish green baseline; record result
2. Identify the primary smell (duplication / complexity / length / mixed concerns)
3. Select a pattern from `references/refactor-patterns.md`
4. Apply transformation
5. Run tests — must be green; if not, revert and retry
6. Commit with `refactor:` prefix
7. Repeat from step 2 until goal reached

## Output Format
- Before/after diff for each transformation applied
- Test run result after each step
- Summary: patterns applied, lines reduced/added, complexity delta
