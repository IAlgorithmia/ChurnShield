# ChurnShield Architecture

## Purpose
ChurnShield is a full-stack platform for telecom churn prediction. It combines a
machine-learning pipeline with an API and dashboard to support prediction, explanation,
cross-sell recommendations, and controlled retraining.

## System Diagram

```text
+-------------------+          +-------------------------+
| Next.js Dashboard | <------> | FastAPI Backend         |
| (frontend/)       |  HTTPS   | (backend/)              |
+-------------------+          +-----------+-------------+
                                            |
                                            | loads model + features
                                            v
                                  +-----------------------+
                                  | ML Pipeline (src/*.py)|
                                  | - preprocessing       |
                                  | - feature engineering |
                                  | - xgboost model       |
                                  | - shap explainability |
                                  +-----------+-----------+
                                              |
                                  +-----------v-----------+
                                  | Artifacts + Metrics   |
                                  | model file, logs, csv |
                                  +-----------+-----------+
                                              |
                                  +-----------v-----------+
                                  | MLflow Tracking       |
                                  | (PostgreSQL backend)  |
                                  +-----------------------+
```

## Component Responsibilities

- Frontend (Next.js):
  - Render KPI cards, risk distributions, top at-risk customers
  - Trigger API workflows for explanations and retraining
  - Provide operator-friendly observability for model behavior

- Backend (FastAPI):
  - Load model and preprocessed test data during startup
  - Expose prediction, dashboard, explanation, cross-sell, and retrain endpoints
  - Enforce response schemas via Pydantic models

- ML pipeline (Python modules in `src/`):
  - Ingest, clean, and encode telecom customer data
  - Train and evaluate XGBoost with imbalance-aware strategy
  - Compute SHAP values and cross-sell score components
  - Run sliding-window retraining with an accuracy gate

- Experiment tracking (MLflow + PostgreSQL):
  - Track runs, metrics, artifacts, and model lineage
  - Persist model registry metadata in PostgreSQL

## Primary Data Flow: Churn Prediction + Explanation

1. A client requests prediction data from the backend.
2. FastAPI validates the input schema and aligns feature columns.
3. The loaded XGBoost model computes churn probability.
4. Risk tier is derived from config-driven thresholds.
5. For explanation requests, SHAP values are sliced for the target customer.
6. API returns typed payloads consumed by the dashboard.
7. Operators inspect high-risk users and optional cross-sell recommendations.

## Key Technology Choices and Rationale

- FastAPI: Strong typing and automatic OpenAPI docs for reliable contracts.
- XGBoost: High performance on tabular churn features with imbalance controls.
- SHAP TreeExplainer: Fast and interpretable feature attribution for tree models.
- Next.js 15 + React 19: Modern UI with SSR/CSR flexibility and TypeScript support.
- Docker Compose: Reproducible multi-service local and CI environments.
- MLflow + PostgreSQL: Durable experiment metadata and model lifecycle management.

## Constraints and Trade-offs

- Mixed-language monorepo (Python + TypeScript):
  - Pro: clear ownership of ML/API/UI layers.
  - Con: dual toolchains and dependency management overhead.

- Startup preloading of model artifacts:
  - Pro: low-latency inference requests.
  - Con: cold-start cost and degraded mode if artifacts are missing.

- Rule-based cross-sell layered over ML output:
  - Pro: transparent and auditable business logic.
  - Con: may require frequent tuning as commercial strategy evolves.

- Sliding-window retraining gate:
  - Pro: guards against automatic quality regressions.
  - Con: delayed promotion when data shifts quickly.
