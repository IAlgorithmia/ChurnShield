---
name: nextjs-prisma-tenant-boundaries
description: Use this skill whenever implementing ChurnShield Next.js route handlers, Prisma repositories, RBAC checks, tenant scoping, database healthchecks, migrations, or seeded data. It prevents the two most dangerous mistakes in this app: cross-tenant data leaks and route handlers that bypass validation or authorization.
---

# Next.js Prisma Tenant Boundaries

## Purpose
ChurnShield is a multi-tenant retention platform. Every backend path must resolve the current organization, validate input, enforce role permissions, and query through tenant-scoped repository functions.

## Required Pattern
1. Resolve session with `getSession(request)` before reading protected data.
2. Validate request body, params, and query with Zod schemas at the route boundary.
3. Check role permissions in the service function as well as any UI.
4. Pass `organizationId` explicitly into repository functions.
5. Include `organizationId` in every Prisma `where` clause for tenant-owned records.
6. Write audit events for uploads, scoring runs, retraining runs, and action mutations.
7. Return safe errors with stable status codes; never return raw exception messages.

## Repository Example
```ts
export async function listCustomers(params: {
  organizationId: string;
  riskTier?: string;
  page: number;
  pageSize: number;
}) {
  return prisma.customer.findMany({
    where: {
      organizationId: params.organizationId,
      latestScore: params.riskTier ? { riskTier: params.riskTier } : undefined,
    },
    take: params.pageSize,
    skip: (params.page - 1) * params.pageSize,
  });
}
```

## Healthcheck Pattern
- `GET /api/health` must run a cheap Prisma query.
- Return only `{ ok, database, timestamp }`.
- On failure, log server-side context and return 503 without secrets.

## Common Mistakes To Avoid
- Do not query by `id` alone for tenant-owned entities.
- Do not trust owner IDs from the client without checking same organization.
- Do not hide actions in the UI and call that authorization.
- Do not parse CSV or JSON before checking upload size and content type.
- Do not use raw SQL unless parameterized and reviewed.
