# API Reference

Base URL (local): `http://localhost:8000`

## Health

### `GET /api/health`
Returns service readiness and model load status.

Response (200):
```json
{
  "status": "healthy",
  "model_loaded": true,
  "customers_loaded": 1408,
  "startup_error": null
}
```

## Predictions

### `POST /api/predict/`
Predict churn for a single customer with the full engineered feature vector currently loaded by the backend.

Request:
```json
{
  "features": {
    "tenure": 12,
    "MonthlyCharges": 88.25,
    "Contract_One year": 0,
    "Contract_Two year": 0
  }
}
```

Response (200):
```json
{
  "churn_probability": 0.7341,
  "churn_prediction": 1,
  "risk_tier": "High",
  "prediction_timestamp": "2026-04-23T08:31:10.092349+00:00"
}
```

### `GET /api/predict/batch`
Returns churn predictions for all loaded test customers.

## Dashboard

### `GET /api/dashboard/stats`
Returns aggregate business and model KPIs.

### `GET /api/dashboard/risk-distribution`
Returns histogram buckets for churn probability distribution.

### `GET /api/dashboard/top-at-risk?limit=20`
Returns top N highest-risk customers.

## Explainability

### `GET /api/explain/{customer_index}?top_n=10`
Returns SHAP explanation for one customer.

## Cross-Sell

### `GET /api/cross-sell/{customer_index}`
Returns cross-sell score, recommendation, and reasoning for a customer.

## Retraining

### `GET /api/retrain/history`
Returns sliding-window retraining history and gate outcomes.

### `POST /api/retrain/trigger`
Triggers retraining on available data and returns a summary.

## Error Handling

- `400/422`: request validation or schema mismatch
- `404`: customer index or resource not found
- `503`: model not loaded or startup not complete
- `500`: internal processing failure

All routes return typed response models defined in `backend/schemas.py`.
