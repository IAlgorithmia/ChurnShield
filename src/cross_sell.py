"""
Cross-Sell Scoring Module
=========================
Rules-based scoring layer on top of ML churn predictions and SHAP values.
"""

import logging
from typing import Dict, List
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

RECOMMENDATIONS = {
    "annual_contract_discount": {
        "name": "Annual Contract Discount",
        "description": "Offer 15% discount for switching to a 1-year or 2-year contract.",
        "target": "Month-to-month contract holders at high churn risk",
    },
    "tech_support_bundle": {
        "name": "Tech Support Bundle",
        "description": "Free tech support + online security for 3 months.",
        "target": "Customers without premium support",
    },
    "service_upgrade": {
        "name": "Service Bundle Upgrade",
        "description": "Bundle 3+ services at 20% discount vs. individual pricing.",
        "target": "Customers with fewer than 3 active services",
    },
    "loyalty_reward": {
        "name": "Loyalty Reward Program",
        "description": "Enroll in loyalty tier with monthly credits based on tenure.",
        "target": "Long-tenure customers showing early churn signals",
    },
    "payment_optimization": {
        "name": "Payment Method Optimization",
        "description": "Switch to autopay for $5/month discount.",
        "target": "Non-autopay customers",
    },
}


def score_customer(
    churn_probability: float,
    feature_values: Dict[str, float],
    shap_top_features: List[Dict],
    config: dict,
) -> Dict:
    """
    Generate a cross-sell score and recommendation for a single customer.

    The scoring algorithm combines churn probability, service gaps,
    contract flexibility, and tenure stability into a 0-100 score.
    """
    cs_cfg = config["cross_sell"]
    weights = cs_cfg["score_weights"]

    churn_score = churn_probability
    total_services = feature_values.get("total_services", 0)
    service_gap_score = max(0, 1 - (total_services / 10))

    is_monthly = any(
        "month" in str(k).lower() and "contract" in str(k).lower() and v == 1
        for k, v in feature_values.items()
    )
    contract_score = 1.0 if is_monthly else 0.3

    tenure = feature_values.get("tenure", 0)
    if 12 <= tenure <= 48:
        tenure_score = 1.0
    elif tenure < 12:
        tenure_score = 0.6
    else:
        tenure_score = 0.4

    raw_score = (
        weights["churn_probability"] * churn_score
        + weights["service_gap"] * service_gap_score
        + weights["contract_flexibility"] * contract_score
        + weights["tenure_stability"] * tenure_score
    )
    final_score = min(100, max(0, int(raw_score * 100)))

    recommendation, reasoning = _apply_rules(churn_probability, feature_values, shap_top_features, config)

    return {
        "score": final_score,
        "recommendation": recommendation,
        "reasoning": reasoning,
        "components": {
            "churn_risk": round(churn_score, 3),
            "service_gap": round(service_gap_score, 3),
            "contract_flexibility": round(contract_score, 3),
            "tenure_stability": round(tenure_score, 3),
        },
    }


def _apply_rules(churn_prob, features, shap_features, config):
    """Apply business rules to determine the best cross-sell recommendation."""
    cs_cfg = config["cross_sell"]
    high_risk = cs_cfg["high_risk_threshold"]
    med_risk = cs_cfg["medium_risk_threshold"]
    min_services = cs_cfg["min_services_for_bundle"]
    top_driver = shap_features[0]["name"] if shap_features else ""

    if churn_prob > high_risk and "contract" in top_driver.lower():
        return RECOMMENDATIONS["annual_contract_discount"], f"High churn risk ({churn_prob:.0%}) driven by contract type."

    if churn_prob > med_risk and features.get("has_premium_support", 0) == 0:
        return RECOMMENDATIONS["tech_support_bundle"], f"Moderate churn risk ({churn_prob:.0%}) without premium support."

    if features.get("total_services", 0) < min_services:
        return RECOMMENDATIONS["service_upgrade"], f"Customer uses only {int(features.get('total_services', 0))} services."

    tenure = features.get("tenure", 0)
    if tenure > 24 and churn_prob > 0.3:
        return RECOMMENDATIONS["loyalty_reward"], f"Long-tenure customer ({int(tenure)} mo) showing churn signals."

    if features.get("autopay_flag", 0) == 0:
        return RECOMMENDATIONS["payment_optimization"], "Customer not on autopay."

    return RECOMMENDATIONS["service_upgrade"], "General upsell opportunity."


def batch_score(X, churn_probabilities, shap_values, config):
    """Score all customers for cross-sell opportunities."""
    results = []
    for i in range(len(X)):
        feature_values = X.iloc[i].to_dict()
        customer_shap = shap_values[i]
        sorted_idx = np.argsort(np.abs(customer_shap.values))[::-1][:5]
        shap_top = [
            {"name": customer_shap.feature_names[j], "shap_value": float(customer_shap.values[j])}
            for j in sorted_idx
        ]
        result = score_customer(float(churn_probabilities[i]), feature_values, shap_top, config)
        results.append({
            "customer_index": i,
            "churn_probability": float(churn_probabilities[i]),
            "cross_sell_score": result["score"],
            "recommendation": result["recommendation"]["name"],
            "reasoning": result["reasoning"],
        })

    df = pd.DataFrame(results)
    logger.info("Cross-sell scoring complete. Average score: %.1f", df["cross_sell_score"].mean())
    return df
