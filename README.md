# ChurnShield

Explainable churn and cross-sell command center for revenue teams.

## Quick start

```bash
npm install
npm run db:bootstrap   # optional helper for a fresh SQLite file
npm run db:migrate
npm run db:seed
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). Use the role switcher in the sidebar to test CSM, revenue leader, data scientist, and admin views.

## Fresh setup checklist

1. Copy `.env.example` to `.env.local`.
2. Set `DATABASE_URL` to `file:./dev.db` for local SQLite.
3. Set `AUTH_SECRET` to any long random string for local use.
4. Run `npm install`.
5. Run `npm run db:migrate` to create/update the schema.
6. Run `npm run db:seed` to load demo org, users, customers, scores, and retraining data.
7. Run `npm run dev`.

If you want demo OAuth buttons to be enabled locally, also set:

- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GITHUB_CLIENT_ID`
- `GITHUB_CLIENT_SECRET`

If you want verification emails to actually send, also set:

- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USER`
- `SMTP_PASSWORD`
- `SMTP_FROM`

Without SMTP configured, the app logs verification links to the server console in development.

## Authentication

- `/login` supports email/password, Google, GitHub, and demo credentials.
- `/register` creates a new organization and sends an email verification link.
- Demo users are pre-verified in seed data and still use `password123` locally.

## Database

- **Local:** SQLite at `prisma/dev.db` via `DATABASE_URL=file:./dev.db`
- **Migrations:** Initial schema in `prisma/migrations/0_init/` plus the auth migration in `prisma/migrations/20260706061052_auth_migration/`. For fresh DBs, run `npm run db:migrate` and then `npm run db:seed`.
- **Seed:** `npm run db:seed` creates demo org, users, customers, scores, explanations, actions, and retraining history.

## Common commands

- `npm run dev` starts the app in development mode.
- `npm run build` generates Prisma client and builds the Next.js app.
- `npm run start` runs the production server after a successful build.
- `npm test` runs the unit and integration tests.
- `npm run test:e2e` runs Playwright tests after browsers are installed.
- `npm run db:generate` regenerates the Prisma client.
- `npm run db:migrate` applies local Prisma migrations.
- `npm run db:seed` reloads the demo dataset.
- `npx playwright install` installs browser binaries if e2e tests complain about missing executables.

## Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Start Next.js dev server |
| `npm run build` | Production build |
| `npm test` | Vitest unit/integration tests |
| `npm run test:e2e` | Playwright E2E (requires browsers + a running production server) |
| `npm run db:seed` | Seed demo data |
| `npm run db:migrate` | Apply Prisma migrations |

## Routes

- `/dashboard` — KPIs, top-risk preview, cross-sell, action queue
- `/customers` — Risk queue with filters
- `/customers/[id]` — Account workbench with drivers and actions
- `/retraining` — Model validation timeline
- `/datasets` — CSV upload and history
- `/actions` — Kanban action board
- `/settings` — Org, user, model metadata

## Environment

Copy `.env.example` to `.env.local`:

```
DATABASE_URL="file:./dev.db"
AUTH_SECRET="local-dev-auth-secret-change-me"
AUTH_URL="http://localhost:3000"
GOOGLE_CLIENT_ID=""
GOOGLE_CLIENT_SECRET=""
GITHUB_CLIENT_ID=""
GITHUB_CLIENT_SECRET=""
SMTP_HOST=""
SMTP_PORT="587"
SMTP_USER=""
SMTP_PASSWORD=""
SMTP_FROM="ChurnShield <no-reply@churnshield.test>"
NEXT_PUBLIC_APP_URL="http://localhost:3000"
MAX_UPLOAD_MB="10"
```
