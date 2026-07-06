# Detailed Plan: Registration, Google/GitHub Auth, and Verified Session Management

## Summary
Move ChurnShield from custom encrypted-cookie auth to Auth.js with JWT cookie sessions. Add password registration with required email verification, Google and GitHub sign-in, and keep demo role login for local/demo workflows. All protected pages and APIs should validate the Auth.js session server-side, not merely check that a cookie exists.

## Dependencies and Environment
- Install:
  - `next-auth`
  - `@auth/prisma-adapter`
  - optional mail package, for example `nodemailer`
- Add env vars to `.env.example`:
  - `AUTH_SECRET`
  - `AUTH_URL=http://localhost:3000`
  - `GOOGLE_CLIENT_ID`
  - `GOOGLE_CLIENT_SECRET`
  - `GITHUB_CLIENT_ID`
  - `GITHUB_CLIENT_SECRET`
  - `SMTP_HOST`
  - `SMTP_PORT`
  - `SMTP_USER`
  - `SMTP_PASSWORD`
  - `SMTP_FROM`
- Keep `APP_SESSION_SECRET` only during migration if needed, then remove custom session usage once Auth.js is wired.

## Prisma Schema Changes
- Extend `User`:
  - `emailVerified DateTime?`
  - `image String?`
  - keep `passwordHash String?`
  - keep `role Role`
  - keep `organizationId String`
- Add Auth.js adapter models:
  - `Account`
  - optionally `VerificationToken` if using Auth.js email provider later, but for this plan use a custom `EmailVerificationToken` to control register flow.
- Add custom verification model:
  - `EmailVerificationToken`
  - fields: `id`, `email`, `tokenHash`, `expiresAt`, `consumedAt`, `createdAt`
  - unique index on `tokenHash`
  - index on `email`
- Update seed data:
  - set demo users `emailVerified` to a fixed date
  - keep password `password123`
  - do not create OAuth accounts for demo users.

## Auth.js Setup
- Add `src/auth.ts`.
- Configure providers:
  - Credentials provider for email/password and demo login.
  - Google provider.
  - GitHub provider.
- Use Prisma adapter.
- Use `session: { strategy: "jwt" }`.
- In `jwt` callback:
  - on sign-in, persist `user.id`, `role`, `organizationId`, and `emailVerified`.
  - on later requests, re-fetch the user by id and refresh claims so role/org changes are respected.
  - if the user no longer exists, invalidate the token by returning a token that fails session creation.
- In `session` callback:
  - expose `session.user.id`
  - expose `session.user.role`
  - expose `session.user.organizationId`
  - expose `session.user.emailVerified`
- In `signIn` callback:
  - credentials login must reject unverified password users.
  - Google login may create/link accounts only when the provider email is verified.
  - GitHub login must require a verified email. If GitHub does not provide a usable verified email, reject with a clear error.

## Auth Routes
- Add Auth.js route:
  - `src/app/api/auth/[...nextauth]/route.ts`
  - export `GET` and `POST` from `handlers`.
- Replace old login/logout route usage:
  - keep `/api/auth/login` only if the frontend still needs a typed wrapper, but internally prefer `signIn("credentials")`.
  - remove direct cookie setting from old login/logout/switch-role routes.
- Demo role switch:
  - keep `/api/auth/switch-role` only for demo/local use.
  - make it call the same credentials Auth.js path or replace it with a client-side `signIn("credentials", { role })` demo flow.
  - never hand-write session cookies.

## Registration Flow
- Add page:
  - `src/app/register/page.tsx`
  - client form with `name`, `organizationName`, `email`, `password`, `confirmPassword`.
- Add API route:
  - `POST /api/auth/register`
- Register route behavior:
  - validate name, org name, email format, password length, password match.
  - reject duplicate emails with a generic safe message.
  - create Organization.
  - create User with role `admin`, hashed password, `emailVerified = null`.
  - create verification token using random bytes.
  - store only a hash of the token.
  - send verification email.
  - in development/test, log or expose token through a test-only helper.
  - return success without logging the user in.
- Add verification route:
  - `GET /verify-email?token=...`
  - server validates token hash, expiry, and consumed state.
  - sets `User.emailVerified = now`.
  - sets token `consumedAt = now`.
  - redirects to `/login?verified=1`.

## Login UI Changes
- Update `/login`:
  - keep email/password form.
  - add Google sign-in button.
  - add GitHub sign-in button.
  - add link to `/register`.
  - keep demo role cards under a clearly separated demo section.
- Login behavior:
  - password submit calls `signIn("credentials", { email, password, redirect: false })`.
  - OAuth buttons call `signIn("google")` and `signIn("github")`.
  - demo cards call `signIn("credentials", { email, password: "password123", demo: true })`.
  - on success, redirect to `redirectTo` query param or `/dashboard`.
  - show clear errors for invalid credentials, unverified email, and provider email issues.

## Session and Authorization Refactor
- Update `src/lib/auth.ts`:
  - call `auth()` from `src/auth.ts`.
  - throw 401 if there is no session or no valid user id.
  - fetch full user and organization from Prisma.
  - return the existing local `Session` shape so downstream services remain stable.
- Update middleware:
  - use Auth.js middleware/session detection.
  - protect `/dashboard`, `/customers`, `/retraining`, `/datasets`, `/actions`, `/settings`.
  - redirect unauthenticated users to `/login?redirectTo=...`.
  - redirect authenticated users away from `/login` and `/register` to `/dashboard`.
- Protected APIs:
  - keep using `getSession(request)` or server `getSession()`.
  - verify that APIs fail with 401 after logout and with invalid/tampered cookies.

## Email Verification Infrastructure
- Add `src/lib/email.ts`:
  - `sendVerificationEmail({ to, verificationUrl })`.
  - in production, send SMTP email.
  - in development, also log the verification URL.
- Add `src/lib/email-verification.ts`:
  - `createEmailVerificationToken(email)`.
  - `verifyEmailToken(token)`.
  - hash tokens with SHA-256 before storage.
  - expiry default: 24 hours.
  - token must be single-use.
- Add resend endpoint:
  - `POST /api/auth/resend-verification`
  - input: email.
  - always return generic success.
  - if user exists and is unverified, create a new token and send email.
  - optionally invalidate old unconsumed tokens for that email.

## OAuth Account Linking Rules
- If OAuth email matches an existing password user:
  - link the provider account only if the OAuth email is verified.
  - mark `emailVerified` if not already set.
- If OAuth email does not exist:
  - create a new Organization using a default name such as `${name}'s workspace`.
  - create the user as `admin`.
  - set `emailVerified` immediately when provider email is verified.
- If provider does not return a verified email:
  - reject sign-in and show a login error.
- Do not allow two users with the same email.

## Testing Plan
- Unit tests:
  - password hashing still verifies correct and incorrect passwords.
  - verification token is stored hashed.
  - expired token is rejected.
  - consumed token is rejected.
  - valid token marks user verified.
  - Auth.js callbacks include `id`, `role`, `organizationId`, and `emailVerified`.
- API tests:
  - register creates org + admin user + verification token.
  - duplicate register returns safe error.
  - unverified password login fails.
  - verified password login succeeds.
  - resend verification is generic and does not leak account existence.
  - protected API returns 401 without session.
- Playwright tests:
  - unauthenticated `/dashboard` redirects to `/login`.
  - `/register` creates an account.
  - verification link marks account verified.
  - verified user logs in and reaches `/dashboard`.
  - unverified user cannot log in.
  - demo login still works.
  - logout clears Auth.js session and blocks protected routes.
  - Google and GitHub flows use mocked/test providers or Auth.js test callbacks, not real external OAuth in CI.
- Manual checks:
  - configure Google callback URL: `/api/auth/callback/google`.
  - configure GitHub callback URL: `/api/auth/callback/github`.
  - verify cookie is `HttpOnly`, secure in production, and not readable from client JS.
  - verify tampered/old custom session cookies do not authenticate.

## Migration and Rollout
- Add Prisma migration for new auth fields and tables.
- Backfill existing users:
  - set `emailVerified` for seeded/demo users.
  - keep existing password hashes.
- Remove custom AES session writes after Auth.js login works.
- Keep `hashPassword` and `verifyPassword` for Credentials provider.
- Keep existing business routes unchanged except for auth helper imports.
- Run:
  - `npm test`
  - `npx tsc --noEmit`
  - `npx next build`
  - `npx playwright test`

## Assumptions
- Self-serve registration creates a new organization and makes the registrant `admin`.
- Email verification is required before password login.
- Google and GitHub are the first OAuth providers.
- JWT cookie sessions are preferred over database sessions.
- Demo login remains available for development and e2e testing.
