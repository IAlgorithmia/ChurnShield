# Onboarding Guide

## Prerequisites

- Python 3.11+
- Node.js 18+
- npm
- PostgreSQL 14+ (for MLflow backend store and optional app seeding)
- Docker + Docker Compose (recommended for full stack)

## Local Setup (Recommended)

1. Clone repository and switch to a feature branch.
2. Create local env files:

```bash
cp .env.example .env
cp .env.example .env.local
```

3. Run setup script:

```bash
bash scripts/setup.sh
```

4. Install Python dependencies and train once:

```bash
python -m pip install -r requirements.txt
python run.py --mode full
```

5. Run backend:

```bash
uvicorn backend.app:app --reload --port 8000
```

6. Run frontend:

```bash
npm --prefix frontend run dev
```

## Running Tests

- Python unit and contract tests:

```bash
python -m pytest -q
```

- Frontend checks:

```bash
npm --prefix frontend run lint
npm --prefix frontend run typecheck
```

## Working with Agent Tooling

- Start every session by reading `AGENTS.md`.
- Use `.agent/commands/` for reusable workflows:
  - `review.md`
  - `test.md`
  - `deploy.md`
  - `bootstrap.md`
- Load matching skills only when needed:
  - `skills/code-review/`
  - `skills/test-writer/`
  - `skills/security-audit/`
  - `skills/refactor/`
- Use `.agents/` specs to spin up isolated worker chats for specialized tasks.

## Common Failure Modes and Fixes

- "Model not loaded" (503):
  - Train first with `python run.py --mode full`.
  - Verify `paths.model_output` in `config.yaml`.

- CORS errors in browser:
  - Set `CORS_ALLOWED_ORIGINS` to include frontend origin.
  - Confirm backend is running on expected port.

- Database seed fails:
  - Ensure `DATABASE_URL` is exported and reachable.
  - Confirm `psql` is installed and can connect.

- Type/lint failures in scaffold files:
  - Run `npm --prefix frontend install`.
  - Re-run `npm --prefix frontend run lint` and `npm --prefix frontend run typecheck`.

## Further Reading

- `docs/architecture.md`
- `docs/api-reference.md`
- `AGENTS.md`
- `.agent/platform-hints.md`

