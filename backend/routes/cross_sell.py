"""
Cross-Sell Routes
=================
Endpoints for cross-sell scoring and recommendations.
"""

import logging
import numpy as np
from fastapi import APIRouter, HTTPException
from backend.schemas import CrossSellResponse, CrossSellRecommendation
from src.cross_sell import score_customer

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/cross-sell", tags=["Cross-Sell"])


def _get_state():
    from backend.app import app_state
    return app_state


@router.get("/{customer_index}", response_model=CrossSellResponse)
async def get_cross_sell(customer_index: int):
    """Get cross-sell score and recommendation for a specific customer."""
    state = _get_state()
    if state["model"] is None:
        raise HTTPException(status_code=503, detail="Model not loaded.")

    X_test = state["X_test"]
    y_prob = state["churn_probabilities"]
    shap_values = state["shap_values"]
    config = state["config"]

    if X_test is None or y_prob is None or shap_values is None or config is None:
        raise HTTPException(status_code=503, detail="Cross-sell inputs are not available yet.")

    if customer_index < 0 or customer_index >= len(X_test):
        raise HTTPException(status_code=404, detail=f"Customer index {customer_index} not found.")

    try:
        feature_values = X_test.iloc[customer_index].to_dict()
        customer_shap = shap_values[customer_index]
        sorted_idx = np.argsort(np.abs(customer_shap.values))[::-1][:5]
        shap_top = [
            {"name": customer_shap.feature_names[j], "shap_value": float(customer_shap.values[j])}
            for j in sorted_idx
        ]

        result = score_customer(
            churn_probability=float(y_prob[customer_index]),
            feature_values=feature_values,
            shap_top_features=shap_top,
            config=config,
        )

        return CrossSellResponse(
            customer_index=customer_index,
            churn_probability=round(float(y_prob[customer_index]), 4),
            cross_sell_score=result["score"],
            recommendation=CrossSellRecommendation(**result["recommendation"]),
            reasoning=result["reasoning"],
            components=result["components"],
        )
    except Exception as exc:
        logger.exception("Cross-sell scoring failed for customer %d", customer_index)
        raise HTTPException(status_code=500, detail=f"Cross-sell error: {exc}")
