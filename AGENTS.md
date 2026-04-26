# ChurnShield — Project Context

## Overview
ChurnShield is a full-stack customer churn prediction platform for telecom data.
It combines an ML pipeline (XGBoost with focal loss, SMOTE-ENN resampling, SHAP explainability),
a FastAPI REST backend, a Next.js dashboard frontend, MLflow experiment tracking, and Docker orchestration.

## Tech Stack
- **ML Pipeline**: Python 3.11, scikit-learn, XGBoost, imbalanced-learn, SHAP, matplotlib, seaborn
- **Backend**: FastAPI, uvicorn, Pydantic
- **Frontend**: Next.js 15, TypeScript, Tailwind CSS, Chart.js
- **Experiment Tracking**: MLflow (PostgreSQL backend store)
- **Containerization**: Docker, docker-compose

## Project Structure
- `src/` — ML pipeline modules (preprocessing, features, model, evaluation, explainability, cross-sell, retrain)
- `backend/` — FastAPI application with route modules
- `frontend/` — Next.js 15 app with App Router
- `notebooks/` — EDA Jupyter notebook
- `tests/` — pytest unit tests
- `config.yaml` — All hyperparameters and paths (do NOT hardcode values in code)
- `docker-compose.yml` — Multi-service orchestration

## Key Design Decisions
1. **Focal loss** over standard log-loss to handle class imbalance at the model level (in addition to SMOTE-ENN at the data level)
2. **SHAP TreeExplainer** for fast, exact Shapley values on tree models
3. **Rules-based cross-sell scoring** layered on top of ML predictions — keeps business logic transparent and auditable
4. **Sliding-window retraining** with an 85% accuracy gate prevents model degradation
5. **MLflow Model Registry** for model versioning and promotion (Staging → Production)

## Coding Conventions
- All configurable values live in `config.yaml` — never hardcode paths, thresholds, or hyperparameters
- Type hints on all function signatures
- Docstrings on all public functions
- Logging via Python `logging` module (not print statements)
- Backend routes return Pydantic models, never raw dicts

## How to Run
```bash
# Local development (without Docker)
pip install -r requirements.txt
python run.py --mode full
uvicorn backend.app:app --reload --port 8000
cd frontend && npm install && npm run dev

# Docker (full stack)
docker-compose up --build
# Frontend: http://localhost:3000
# Backend API docs: http://localhost:8000/docs
# MLflow UI: http://localhost:5000
```
