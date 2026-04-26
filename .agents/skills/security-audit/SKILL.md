# Skill: Security Audit

## Purpose
Identify and remediate security vulnerabilities. CRITICAL findings block merge.
Zero tolerance policy — no exceptions.

## Trigger Phrases
Load this skill when: security, vulnerability, CVE, OWASP, injection, XSS, CSRF,
auth, insecure, exposure, secrets, permissions, privilege escalation, sanitise, validate input.

## Audit Scope

Load `references/owasp-checklist.md` for the full checklist.

### Always run these checks:
1. **Auth & authorisation** — every route protected? token validation correct?
2. **Input validation** — all user inputs validated at the service boundary?
3. **Injection** — parameterized queries everywhere? no string interpolation into queries?
4. **Secrets** — no hardcoded credentials, keys, or tokens anywhere in source?
5. **Dependencies** — run `npm audit` for known CVEs (plus `pip-audit` when auditing Python deps)
6. **Data exposure** — sensitive fields excluded from logs and API responses?
7. **CORS & CSP** — correctly configured for the deployment environment?
8. **Rate limiting** — applied to all public and auth endpoints?

## Process
1. Define scope: full codebase or specified files/feature
2. Run automated checks: `npm audit`, `grep -r` for secret patterns
3. Manually trace auth flows and data validation paths end-to-end
4. Rate every finding: CRITICAL / HIGH / MEDIUM / LOW / INFO

## Output Format
```
## Security Audit — [date] — Scope: [target]
### CRITICAL — Block merge immediately
### HIGH — Fix before next release
### MEDIUM — Add to backlog with priority
### LOW / INFO — Document and monitor
### Automated scan results
- Dependency audit: [summary]
- Secrets scan: [CLEAN / FINDINGS]
```
