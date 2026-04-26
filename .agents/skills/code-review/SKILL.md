# Skill: Code Review

## Purpose
Systematic, opinionated code review that catches bugs, security issues, performance
problems, and convention violations before they reach production.

## Trigger Phrases
Load this skill when the task contains: review, inspect, audit, check this code,
look at this PR, find bugs, what's wrong with, critique, analyse code, code quality.

## Process

Load `references/review-checklist.md` before starting. Follow it item by item.

### Review priority order (highest to lowest):
1. **Security** — auth bypass, injection, data exposure, insecure defaults
2. **Correctness** — logic errors, edge cases, race conditions, off-by-one
3. **Tests** — missing coverage, non-deterministic tests, testing implementation not behaviour
4. **Performance** — N+1 queries, missing pagination, unbounded loops, memory leaks
5. **Maintainability** — naming, complexity, duplication, missing documentation
6. **Style** — convention violations (auto-fixable, lowest priority)

### Steps:
1. Read the full file or diff before commenting — no premature conclusions
2. Run `scripts/run-lint.sh` and capture output
3. Work through every item in `references/review-checklist.md` explicitly
4. Security issues are always CRITICAL — never downgrade them
5. Format output using `assets/pr-template.md`

## Output Format
```
## Code Review: [filename or PR title]
### Summary [1-2 sentences]
### Critical (must fix)
- [issue]: [explanation] — [line ref]
### Suggestions (should fix)
- [issue]: [explanation]
### Positives
- [what was done well]
### Automated checks
- Lint: [PASS/FAIL + output]
- Types: [PASS/FAIL]
```
