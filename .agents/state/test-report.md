# Test Report

**Project:** ChurnShield
**Generated:** 2026-07-03T12:56:00+05:30
**Run Number:** 1

---

## Summary

| Layer | Command | Files | Tests | Passed | Failed |
|-------|---------|-------|-------|--------|--------|
| Unit/Integration | `npm test` | 6 | 12 | 12 | 0 |
| E2E | `npm run test:e2e` | 1 | 6 | 6 | 0 |
| Build | `npm run build` | — | — | PASS | — |
| Lint | `npx eslint src e2e` | — | — | PASS | — |

**Overall:** 18/18 tests passed. Build succeeded.

---

## Unit & Integration Tests (Vitest)

```
✓ src/lib/rate-limit.test.ts (2 tests)
✓ src/services/scoring-service.test.ts (2 tests)
✓ src/services/database-connectivity.test.ts (2 tests)
✓ src/services/customer-service.test.ts (2 tests)
✓ src/services/action-service.test.ts (3 tests)
✓ src/app/api/health/route.test.ts (1 test)
```

**Coverage highlights:**
- Scoring heuristics (churn probability, risk tier)
- Database connectivity against seeded SQLite
- Latest scoring-run scoping (no duplicate customers)
- Action RBAC (owner allowed, unrelated CSM denied, admin allowed)
- Rate limit allow/block behavior
- Health endpoint returns `{ ok: true, database: "connected" }`

---

## E2E Tests (Playwright)

```
✓ dashboard loads seeded KPIs
✓ customer queue links to account workbench
✓ retraining page shows run history
✓ datasets page shows upload form
✓ actions board renders status columns
✓ settings page shows org and user
```

---

## Database Connectivity

- **Provider:** SQLite (`file:./dev.db`)
- **Seed:** `npm run db:seed` — PASS
- **Migration:** `prisma/migrations/0_init/` present
- **Healthcheck:** `GET /api/health` returns 200 with connected status

---

## Security Checks (Manual via Tests)

- Tenant scoping verified in customer list (org-nonexistent returns empty)
- RBAC on action PATCH verified (403 for unauthorized CSM)
- Healthcheck does not expose secrets

---

## Performance

- Production build completed in ~100s
- Dashboard first-load JS: 103–118 kB per route (under 250 KB target)

---

## Known Gaps (v1 Acceptable)

- No automated accessibility audit (manual semantic landmarks added)
- E2E does not cover CSV upload flow (requires multipart file fixture)
- Lint via `next lint` prompts for config; ESLint CLI used instead

---

TESTING COMPLETE
