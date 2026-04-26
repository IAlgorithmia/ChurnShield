"""
Dashboard Routes
================
Endpoints for dashboard overview data: stats, risk distribution, top at-risk.
"""

import logging
from typing import List

import numpy as np
from fastapi import APIRouter, HTTPException, Query

from backend.schemas import (
    AtRiskCustomer,
    DashboardStats,
    RiskBucket,
    RiskDistributionResponse,
    TopAtRiskResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


def _get_state():
    """Get app state - imported lazily to avoid circular imports."""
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


def _extract_contract_type(row) -> str:
    """Infer contract type from one-hot encoded columns (drop_first=True baseline)."""
    if float(row.get("Contract_Two year", 0)) == 1.0:
        return "Two year"
    if float(row.get("Contract_One year", 0)) == 1.0:
        return "One year"
    return "Month-to-month"


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    """Get aggregate statistics for the dashboard overview cards."""
    state = _get_state()
    if state.get("model") is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Train the model first.")

    y_prob = state.get("churn_probabilities")
    y_test = state.get("y_test")
    metrics = state.get("metrics", {})
    if y_prob is None or y_test is None:
        raise HTTPException(status_code=503, detail="Predictions not available.")
    threshold = float(state.get("threshold", 0.5))

    return DashboardStats(
        total_customers=len(y_prob),
        churn_rate=round(float(y_test.mean()) * 100, 2),
        at_risk_count=int((y_prob >= threshold).sum()),
        model_auc=metrics.get("roc_auc", 0),
        model_accuracy=metrics.get("accuracy", 0),
        model_f1=metrics.get("f1", 0),
        model_precision=metrics.get("precision", 0),
        model_recall=metrics.get("recall", 0),
    )


@router.get("/risk-distribution", response_model=RiskDistributionResponse)
async def get_risk_distribution():
    """Get histogram data of churn probability distribution."""
    state = _get_state()
    if state["churn_probabilities"] is None:
        raise HTTPException(status_code=503, detail="Predictions not available.")

    y_prob = state["churn_probabilities"]
    bins = np.arange(0, 1.1, 0.1)
    counts, _ = np.histogram(y_prob, bins=bins)

    buckets = [
        RiskBucket(range_label=f"{bins[i]:.1f}-{bins[i+1]:.1f}", count=int(counts[i]))
        for i in range(len(counts))
    ]

    return RiskDistributionResponse(buckets=buckets)


@router.get("/top-at-risk", response_model=TopAtRiskResponse)
async def get_top_at_risk(limit: int = Query(default=20, ge=1, le=200)):
    """Get top N at-risk customers sorted by churn probability."""
    state = _get_state()
    if state["churn_probabilities"] is None:
        raise HTTPException(status_code=503, detail="Predictions not available.")

    y_prob = state["churn_probabilities"]
    X_test = state["X_test"]

    top_indices = np.argsort(y_prob)[::-1][:limit]

    customers = []
    for idx in top_indices:
        prob = float(y_prob[idx])
        risk_tier = _risk_tier(prob, state)

        row = X_test.iloc[idx]
        customers.append(AtRiskCustomer(
            customer_index=int(idx),
            churn_probability=round(prob, 4),
            risk_tier=risk_tier,
            tenure=float(row.get("tenure", 0)),
            monthly_charges=float(row.get("MonthlyCharges", 0)),
            contract_type=_extract_contract_type(row),
            total_services=int(row.get("total_services", 0)) if "total_services" in row.index else None,
        ))

    return TopAtRiskResponse(customers=customers)
