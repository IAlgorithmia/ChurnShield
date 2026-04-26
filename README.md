# ChurnShield

Full-stack telecom customer churn prediction platform with an ML pipeline, REST API, dashboard, explainability, cross-sell scoring, and retraining workflows.

## Tech Stack

- Python 3.11, pandas, NumPy, scikit-learn, XGBoost, imbalanced-learn, SHAP
- FastAPI, Pydantic, Uvicorn
- Next.js 15, React 19, TypeScript
- MLflow + PostgreSQL backend store
- Docker Compose

## Quick Start

```bash
cp .env.example .env
cp .env.example .env.local
bash scripts/setup.sh
python -m pip install -r requirements.txt
python run.py --mode full
uvicorn backend.app:app --reload --port 8000
npm --prefix frontend run dev
```

For Docker Compose, `.env` is the file used by `docker-compose.yml`.

## Key Scripts

| Script | Purpose |
|---|---|
| `bash scripts/setup.sh` | Validate local prerequisites, install dependencies, bootstrap environment |
| `bash scripts/check-safety.sh "<command>"` | Guard command execution against destructive patterns |
| `bash scripts/seed-db.sh` | Idempotent seed for admin and sample churn records |
| `bash scripts/deploy.sh` | Pre-deploy checks and deploy command output |
| `python run.py --mode full` | Run full ML pipeline and regenerate model artifacts |
| `uvicorn backend.app:app --reload --port 8000` | Start FastAPI service in development |

## Documentation

- Onboarding guide: `docs/onboarding.md`
- Architecture overview: `docs/architecture.md`
- API reference: `docs/api-reference.md`

## Agent Entry Point

Start every AI-assisted session by reading `AGENTS.md`.
