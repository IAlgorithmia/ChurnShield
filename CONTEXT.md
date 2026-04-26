# ChurnShield â€” Project Context

> **AGENT INSTRUCTION:** Read this file in full at the start of every session.
> Do not skip any section. This file is the authoritative source of truth for
> how to work in this codebase. When in doubt, consult this file first.

---

## What This Project Is
Full-stack telecom customer churn prediction platform with an ML pipeline, REST API, dashboard, explainability, cross-sell scoring, and retraining workflows.

---

## Tech Stack
| Layer | Technology |
|---|---|
| Framework | FastAPI + Next.js 15 |
| Database | PostgreSQL (used as MLflow backend store) |
| Auth | none (custom session and permission logic) |
| Styling | Tailwind CSS |
| Testing | pytest (with httpx for API contract tests) |
| Package manager | pip (Python) and npm (frontend/tooling) |

---

## Repository
- Remote: github.com/IAlgorithmia/ChurnShield
- Main branch: main
- Branch convention: `feature/[ticket-id]-short-description`, `fix/[ticket-id]-short-description`

---

## Directory Map
```
src/components/   â€” UI components, organised by feature domain
src/services/     â€” Business logic and external service integrations
src/utils/        â€” Shared helpers: logger, validators, formatters
src/types/        â€” TypeScript interfaces and shared type definitions
tests/            â€” Mirror of src/ structure: unit/, integration/, e2e/
docs/             â€” Architecture decisions, API reference, onboarding
scripts/          â€” Shell automation: setup, deploy, seed, safety checks
skills/           â€” Scoped agent expertise modules (loaded on task match)
.agents/          â€” Subagent/worker definitions (canonical)
.agent/           â€” Agent configuration: permissions, hooks, commands
.tools/           â€” External tool connection specs
```

---

## Coding Conventions
1. **TDD** â€” write the test first, then the implementation
2. **Conventional commits** â€” `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`
3. **Never push directly to `main`** â€” feature branch â†’ PR â†’ merge
4. **Run lint + typecheck before every PR** â€” `npm run lint && npm run typecheck`
5. **No secrets in source code** â€” environment variables only, never hardcoded
6. **Validate all inputs at the boundary** â€” before they reach business logic
7. **Parameterized queries only** â€” never string-interpolate user data into SQL
8. **File naming** â€” kebab-case for files, PascalCase for React components
9. **Max 300 lines per file** â€” extract to submodules when exceeded
10. **Named exports only** â€” no default exports except for pages and layouts

---

## Git Workflow
```
main â† protected, production deploy target
  â””â”€â”€ develop  â† integration branch, staging deploy target
        â””â”€â”€ feature/[id]-description  â† your working branch
        â””â”€â”€ fix/[id]-description
```
- Open a draft PR as soon as you start work
- Mark ready for review only when all checks pass
- Squash-merge feature branches
- Rebase on develop before marking ready

---

## Security Rules (Non-negotiable)
- No credentials, tokens, or secrets in source code or commit history
- User inputs validated and sanitised before processing
- Parameterized queries for all database access â€” no raw string concatenation
- Auth checks before every protected route/handler
- Rate limiting on all public-facing API endpoints
- Never log sensitive fields: `password`, `token`, `secret`, `key`, `authorization`

---

## Testing Requirements
- Unit tests for every utility function and service method
- Integration tests for every API route / handler
- E2E tests for every critical user-facing flow
- Coverage targets: 80% lines overall, 100% for auth and payment paths
- Test file location mirrors `src/`: `tests/unit/utils/validators.test.ts` etc.
- No randomness in tests â€” fixed dates, seeded fakers, deterministic data

---

## How to Use the Skills System
Skills are scoped instruction modules that an agent should load when a task matches
the skill's trigger phrases. They are **not loaded by default** â€” this keeps context lean.

| Skill directory | Load when task involves |
|---|---|
| `skills/code-review/` | reviewing, inspecting, auditing, critiquing code |
| `skills/test-writer/` | writing, generating, fixing, or improving tests |
| `skills/security-audit/` | security, vulnerabilities, OWASP, auth, secrets |
| `skills/refactor/` | refactoring, cleaning up, restructuring, simplifying |

**Protocol:** Read `skills/[name]/SKILL.md` first. Then load referenced files from
`skills/[name]/references/` only as needed. Never pre-load all skills.

---

## How to Use the Commands System
Commands in `.agent/commands/` are reusable instruction modules. Invoke them by
name when instructing the agent:

| Command file | Invoke with |
|---|---|
| `.agent/commands/review.md` | "run the review command on [file]" |
| `.agent/commands/deploy.md` | "run the deploy command" |
| `.agent/commands/test.md` | "run the test command for [file]" |
| `.agent/commands/bootstrap.md` | "run the bootstrap command for [feature]" |

---

## How to Use Subagents
Agent definitions in `.agents/` describe specialised workers that can be spawned for
isolated, parallel, or long-running tasks. See `.agents/README.md` for how to invoke
them in your specific platform.

---

## Context Budget Management
Agents have a finite context window. Follow these rules to avoid losing information:

| Context level | Action |
|---|---|
| Under 60% full | Work normally |
| 60â€“75% full | Stop loading new reference files; work from what's in context |
| 75â€“85% full | Summarise completed work into a `PROGRESS.md` file, then start fresh |
| Over 85% full | **Mandatory:** write `PROGRESS.md`, clear context, re-read `CONTEXT.md` |

**When resuming after a context reset:**
1. Read `CONTEXT.md` (this file)
2. Read `PROGRESS.md` if it exists
3. Continue from where `PROGRESS.md` left off

---

## Pre-commit Checklist (run before every PR)
- [ ] `npm test` â€” all tests pass
- [ ] `npm run lint` â€” no errors
- [ ] `npm run typecheck` â€” no type errors
- [ ] No `console.log` or debug statements left in code
- [ ] No hardcoded secrets or credentials anywhere
- [ ] New environment variables documented in `.env.example`
- [ ] Relevant docs in `docs/` updated
- [ ] Commit message follows conventional commits format

