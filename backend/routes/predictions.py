"""
Prediction Routes
=================
Endpoints for single and batch churn predictions.
"""

import logging
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from backend.schemas import (
    BatchPredictionItem,
    BatchPredictionResponse,
    CustomerFeatures,
    PredictionResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/predict", tags=["Predictions"])


def _get_state():
    from backend.app import app_state
    return app_state


def _risk_tier(probability: float, state: dict) -> str:
    thresholds = state.get("risk_thresholds", {"high": 0.7, "medium": 0.5})
    high = float(thresholds.get("high", 0.7))
    medium = float(thresholds.get("medium", 0.5))
    if probability >= high:
        return "High"
    if probability >= medium:
        return "Medium"
    return "Low"


@router.post("/", response_model=PredictionResponse)
async def predict_single(customer: CustomerFeatures):
    """Predict churn for a single customer given their features."""
    state = _get_state()
    if state.get("model") is None:
        raise HTTPException(status_code=503, detail="Model not loaded.")

    import pandas as pd
    model = state["model"]

    expected_cols = state.get("feature_columns", [])
    if not expected_cols:
        raise HTTPException(status_code=503, detail="Feature schema is not loaded.")

    X = pd.DataFrame([customer.features])
    incoming_cols = set(X.columns)
    expected_set = set(expected_cols)
    missing = sorted(expected_set - incoming_cols)
    unexpected = sorted(incoming_cols - expected_set)

    if missing or unexpected:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Feature schema mismatch.",
                "missing_features": missing,
                "unexpected_features": unexpected,
            },
        )

    try:
        X = X[expected_cols]
        prob = float(model.predict_proba(X)[0, 1])
        pred = int(prob >= state.get("threshold", 0.5))

        return PredictionResponse(
            churn_probability=round(prob, 4),
            churn_prediction=pred,
            risk_tier=_risk_tier(prob, state),
            prediction_timestamp=datetime.now(timezone.utc),
        )
    except Exception as e:
        logger.exception("Prediction failed: %s", str(e))
        raise HTTPException(status_code=500, detail="Prediction error.")


@router.get("/batch", response_model=BatchPredictionResponse)
async def predict_batch():
    """Get batch predictions for all test customers."""
    state = _get_state()
    if state["churn_probabilities"] is None:
        raise HTTPException(status_code=503, detail="Predictions not available.")

    y_prob = state["churn_probabilities"]
    results = []
    for i, prob in enumerate(y_prob):
        prob_f = float(prob)
        results.append(
            BatchPredictionItem(
                customer_index=i,
                churn_probability=round(prob_f, 4),
                churn_prediction=int(prob_f >= state.get("threshold", 0.5)),
                risk_tier=_risk_tier(prob_f, state),
            )
        )

    return BatchPredictionResponse(predictions=results, total=len(results))
