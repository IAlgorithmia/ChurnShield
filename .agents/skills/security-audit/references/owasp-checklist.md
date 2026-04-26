# OWASP Top 10 (2021) Audit Checklist

Work through every category and record PASS/FAIL with file references.

## A01: Broken Access Control
- Risk: Users can access resources or actions outside their permission scope.
- Look for: Missing role checks in routes, insecure direct object references, admin endpoints without guards.
- Search patterns:
  - `@app\.(get|post|put|patch|delete)\(` without auth dependency nearby
  - `user_id\s*=\s*request\.(query_params|path_params)` without ownership check
  - `hasPermission\(` never called in protected service paths

## A02: Cryptographic Failures
- Risk: Sensitive data exposure due to weak or absent encryption/hashing.
- Look for: Plaintext tokens/passwords, custom crypto, weak hashing algorithms.
- Search patterns:
  - `(password|token|secret)\s*=\s*["'].*["']`
  - `hashlib\.(md5|sha1)`
  - `jwt\.encode\(.*algorithm\s*=\s*["']none["']`

## A03: Injection
- Risk: SQL/command/template injection from unsanitized input.
- Look for: String interpolation in SQL, subprocess with unsanitized args, eval usage.
- Search patterns:
  - `(SELECT|INSERT|UPDATE|DELETE).*\{.*\}`
  - `f["']\s*(SELECT|INSERT|UPDATE|DELETE)`
  - `subprocess\.(run|Popen)\(.*shell\s*=\s*True`
  - `eval\(`

## A04: Insecure Design
- Risk: Architectural gaps that permit abuse even when code is bug-free.
- Look for: Missing rate limiting, no abuse controls, no idempotency for critical writes.
- Search patterns:
  - Auth or public routes lacking throttling middleware
  - Payment/account mutation endpoints without idempotency key checks
  - No threat model docs for high-risk flows

## A05: Security Misconfiguration
- Risk: Unsafe defaults and overexposed runtime behavior.
- Look for: Debug mode in production, permissive CORS, verbose stack traces.
- Search patterns:
  - `debug\s*=\s*True`
  - `allow_origins\s*=\s*\["\*"\]`
  - `CORS\(.*\*` 
  - `uvicorn.*--reload` in production docs/scripts

## A06: Vulnerable and Outdated Components
- Risk: Known CVEs in dependencies.
- Look for: Unpinned dependencies, stale lockfiles, ignored audit reports.
- Search patterns:
  - Run `npm audit`
  - Run `pip-audit` or `pip list --outdated`
  - Check for broad version ranges (`*`, `latest`, `>=` without upper bounds)

## A07: Identification and Authentication Failures
- Risk: Session hijacking, weak login protections, broken token lifecycle.
- Look for: Missing session expiry, no refresh rotation, weak password rules.
- Search patterns:
  - `expires_at` missing from session model
  - Login endpoints without lockout/rate controls
  - Tokens stored in insecure browser storage for sensitive contexts

## A08: Software and Data Integrity Failures
- Risk: Untrusted code/data is executed or accepted without verification.
- Look for: Unsigned updates, unsafe deserialization, unchecked model artifacts.
- Search patterns:
  - `pickle\.load\(` from untrusted path
  - `yaml\.load\(` without safe loader
  - Download-and-execute flows without checksum verification

## A09: Security Logging and Monitoring Failures
- Risk: Incidents cannot be detected or investigated.
- Look for: No auth failure logs, no audit trail for privileged actions, logs include secrets.
- Search patterns:
  - Missing logs around sign-in failures, permission denials, data export events
  - `logger\.(info|debug|error)\(.*(password|token|secret|authorization)`
  - No request correlation IDs in API logs

## A10: Server-Side Request Forgery (SSRF)
- Risk: Attacker forces server to call internal or sensitive network locations.
- Look for: User-controlled URLs fetched by backend without allowlists.
- Search patterns:
  - `requests\.(get|post)\(url` where `url` originates from request input
  - `httpx\.(get|post)\(` with unvalidated external URL
  - Missing hostname/IP allowlist checks before outbound requests

## Mechanical Audit Procedure
1. Enumerate API entry points and classify as public/authenticated/admin.
2. Apply A01-A10 checks per entry point and per service layer.
3. Run dependency audit tools and capture exact package names/versions.
4. Log findings with severity, file, line, exploit path, and remediation.
5. Mark PR as blocked if any CRITICAL finding exists.
