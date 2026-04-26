# Skill: Test Writer

## Purpose
Generate comprehensive, deterministic, well-structured tests that document
behaviour and prevent regressions — not just achieve coverage numbers.

## Trigger Phrases
Load this skill when: write tests, generate tests, add tests, test coverage, unit test,
integration test, missing tests, untested code, increase coverage, test this function.

## Testing Philosophy
- Test behaviour, not implementation details
- Arrange / Act / Assert structure in every test
- Descriptive names: `it('returns 401 when token is expired')`
- No random values — fixed seeds or constants only
- No real network calls — mock at the service boundary
- One conceptual assertion per test (multiple `expect` calls are fine for one concept)

## Process

Load `references/testing-patterns.md` before writing any test.

1. Read the target file completely
2. List all exported functions and their contracts
3. Identify: happy paths, edge cases, error paths, boundary values
4. Write in order: happy path → boundaries → error conditions
5. Run tests; fix all failures before delivering output

## File Placement
- Unit: `tests/unit/[mirrors-src-path].test.ts`
- Integration: `tests/integration/[feature].integration.test.ts`
- E2E: `tests/e2e/[flow-name].e2e.ts`

## Output Format
Deliver the complete test file ready to paste, followed by:
```
Generated: [N] tests | Suites: [N] | Coverage estimate: ~[N]% | Mocks: [list]
```
