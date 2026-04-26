"""
Pydantic Schemas
================
Request/response models for all API endpoints.
"""

from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """API health status payload."""
    status: str
    model_loaded: bool
    customers_loaded: int
    startup_error: Optional[str] = None


# ── Dashboard ────────────────────────────────────────────────

class DashboardStats(BaseModel):
    """Aggregate stats for the dashboard overview cards."""
    total_customers: int
    churn_rate: float = Field(..., description="Percentage of customers who churned")
    at_risk_count: int = Field(..., description="Customers with churn prob > 0.5")
    model_auc: float
    model_accuracy: float
    model_f1: float
    model_precision: float
    model_recall: float


class RiskBucket(BaseModel):
    """Single bucket in the risk distribution histogram."""
    range_label: str = Field(..., description="e.g. '0.0-0.1'")
    count: int


class RiskDistributionResponse(BaseModel):
    """Risk distribution histogram data."""
    buckets: List[RiskBucket]


class AtRiskCustomer(BaseModel):
    """Single customer in the top at-risk table."""
    customer_index: int
    churn_probability: float
    risk_tier: str = Field(..., description="High / Medium / Low")
    tenure: Optional[float] = None
    monthly_charges: Optional[float] = None
    contract_type: Optional[str] = None
    total_services: Optional[int] = None


class TopAtRiskResponse(BaseModel):
    """Top N at-risk customers."""
    customers: List[AtRiskCustomer]


# ── Predictions ──────────────────────────────────────────────

class CustomerFeatures(BaseModel):
    """Input features for a single customer prediction."""
    features: Dict[str, float] = Field(..., description="Feature name → value dict")


class PredictionResponse(BaseModel):
    """Churn prediction result."""
    churn_probability: float
    churn_prediction: int = Field(..., description="0 or 1")
    risk_tier: str = Field(..., description="High / Medium / Low")
    prediction_timestamp: datetime


class BatchPredictionItem(BaseModel):
    """Single customer prediction item returned by batch endpoint."""
    customer_index: int
    churn_probability: float
    churn_prediction: int = Field(..., description="0 or 1")
    risk_tier: str = Field(..., description="High / Medium / Low")


class BatchPredictionResponse(BaseModel):
    """Batch prediction results for all loaded customers."""
    predictions: List[BatchPredictionItem]
    total: int


# ── Explanations ─────────────────────────────────────────────

class ShapFeature(BaseModel):
    """Single feature in a SHAP explanation."""
    name: str
    shap_value: float
    feature_value: float


class ExplanationResponse(BaseModel):
    """SHAP explanation for a single customer."""
    customer_index: int
    base_value: float
    churn_probability: float
    risk_tier: str
    features: List[ShapFeature]


# ── Cross-Sell ───────────────────────────────────────────────

class CrossSellRecommendation(BaseModel):
    """Cross-sell recommendation details."""
    name: str
    description: str
    target: str


class CrossSellResponse(BaseModel):
    """Cross-sell score and recommendation for a customer."""
    customer_index: int
    churn_probability: float
    cross_sell_score: int = Field(..., ge=0, le=100)
    recommendation: CrossSellRecommendation
    reasoning: str
    components: Dict[str, float]


# ── Retraining ───────────────────────────────────────────────

class RetrainWindow(BaseModel):
    """Result of a single retraining window."""
    window: int
    train_period: str
    test_period: str
    train_size: int
    test_size: int
    accuracy: float
    f1_score: float
    roc_auc: float
    passed_gate: bool
    gate_threshold: float


class RetrainHistoryResponse(BaseModel):
    """Full retraining history."""
    windows: List[RetrainWindow]
    total_windows: int
    passed_count: int
    gate_threshold: float


class RetrainTriggerResponse(BaseModel):
    """Response after triggering retraining."""
    status: str
    message: str
    windows_processed: int
    windows_passed: int
