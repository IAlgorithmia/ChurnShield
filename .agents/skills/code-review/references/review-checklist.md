# Code Review Checklist

Use this checklist mechanically, top to bottom. Mark each item PASS, FAIL, or N/A.

## Security and Data Protection
- [ ] Every new or changed route has explicit auth and authorization checks.
- [ ] Input is validated at the boundary before business logic runs.
- [ ] SQL/database access is parameterized; no f-string or template SQL concatenation.
- [ ] Sensitive fields are never logged (`password`, `token`, `secret`, `key`, `authorization`).
- [ ] Secrets are not hardcoded; only environment variables are used.
- [ ] Public endpoints have rate limiting or a documented reason when omitted.

## Correctness and Robustness
- [ ] Logic matches the requirement or acceptance criteria exactly.
- [ ] Error paths are handled and return typed, predictable responses.
- [ ] Null/undefined/None cases are handled safely.
- [ ] Boundary conditions are covered (empty input, max size, invalid types).
- [ ] Date/time handling uses explicit timezone assumptions.
- [ ] Retries/timeouts are bounded and do not create infinite loops.

## API and Contract Quality
- [ ] Backend handlers return typed response models, not ad hoc dict objects.
- [ ] HTTP status codes match behavior (`400`, `401`, `403`, `404`, `409`, `422`, `500`).
- [ ] API changes are reflected in docs and consumer-facing contracts.
- [ ] Backward compatibility is preserved or migration steps are documented.

## Performance and Scalability
- [ ] Query patterns avoid N+1 behavior and unnecessary repeated calls.
- [ ] Pagination exists for list endpoints with potentially large result sets.
- [ ] User-controlled inputs have max bounds (page size, filter length, upload size).
- [ ] Expensive operations are not performed inside tight loops.
- [ ] Caching strategy is explicit for repeated heavy reads.

## Testing and Verification
- [ ] New behavior has tests (unit and integration where relevant).
- [ ] Tests are deterministic: fixed seeds, fixed times, no random flakiness.
- [ ] Error and edge paths are tested, not only happy paths.
- [ ] API contract tests include schema and status code assertions.
- [ ] Test names describe behavior, not implementation details.

## Maintainability and Conventions
- [ ] Naming is clear and domain-accurate; no ambiguous abbreviations.
- [ ] File length stays under 300 lines or has a clear extraction plan.
- [ ] Dead code, commented-out code, and unused imports are removed.
- [ ] Public functions include docstrings and type hints where applicable.
- [ ] Configurable values are read from config/env instead of hardcoding.
- [ ] Commits and PR metadata follow conventional commit conventions.
- [ ] Lint and typecheck pass with zero errors.
