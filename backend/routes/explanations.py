"""
Explanation Routes
==================
Endpoints for SHAP-based model explanations.
"""

import logging
import numpy as np
from fastapi import APIRouter, HTTPException, Query
from backend.schemas import ExplanationResponse, ShapFeature

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/explain", tags=["Explanations"])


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


@router.get("/{customer_index}", response_model=ExplanationResponse)
async def explain_customer(customer_index: int, top_n: int = Query(default=10, ge=1, le=30)):
    """Get SHAP explanation for a specific customer."""
    state = _get_state()
    if state["shap_values"] is None:
        raise HTTPException(status_code=503, detail="SHAP values not computed.")

    shap_values = state["shap_values"]
    y_prob = state["churn_probabilities"]

    if customer_index < 0 or customer_index >= len(shap_values):
        raise HTTPException(status_code=404, detail=f"Customer index {customer_index} not found.")

    try:
        customer_shap = shap_values[customer_index]
        values = customer_shap.values
        feature_names = customer_shap.feature_names
        data = customer_shap.data
        base_value = customer_shap.base_values

        sorted_indices = np.argsort(np.abs(values))[::-1][:top_n]

        prob = float(y_prob[customer_index])
        features = []
        for i in sorted_indices:
            raw_feature_value = data[i]
            if isinstance(raw_feature_value, (str, bytes)):
                feature_value = 0.0
            else:
                feature_value = round(float(raw_feature_value), 4)

            features.append(
                ShapFeature(
                    name=feature_names[i],
                    shap_value=round(float(values[i]), 4),
                    feature_value=feature_value,
                )
            )

        return ExplanationResponse(
            customer_index=customer_index,
            base_value=round(float(base_value) if np.isscalar(base_value) else float(base_value[0]), 4),
            churn_probability=round(prob, 4),
            risk_tier=_risk_tier(prob, state),
            features=features,
        )
    except Exception as exc:
        logger.exception("Failed to build SHAP explanation for customer %d", customer_index)
        raise HTTPException(status_code=500, detail=f"Explanation error: {exc}")
