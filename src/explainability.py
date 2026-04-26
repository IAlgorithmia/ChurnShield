"""
Explainability Module
=====================
SHAP-based model explanations using TreeExplainer for exact Shapley values.
Provides both global feature importance and per-customer prediction explanations.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

logger = logging.getLogger(__name__)


def compute_shap_values(
    model,
    X: pd.DataFrame,
) -> shap.Explanation:
    """
    Compute SHAP values using TreeExplainer.

    TreeExplainer provides exact Shapley values for tree-based models
    in polynomial time (vs. exponential for KernelSHAP).

    Args:
        model: Trained tree-based model (XGBoost, LightGBM, etc.).
        X: Feature matrix to explain.

    Returns:
        SHAP Explanation object containing values, base values, and data.
    """
    logger.info("Computing SHAP values for %d samples...", len(X))
    explainer = shap.TreeExplainer(model)
    shap_values = explainer(X)
    logger.info("SHAP values computed successfully")
    return shap_values


def plot_global_importance(
    shap_values: shap.Explanation,
    output_dir: str,
    max_features: int = 20,
) -> str:
    """
    Generate and save a global SHAP feature importance bar plot.

    Args:
        shap_values: SHAP Explanation object.
        output_dir: Directory to save the plot.
        max_features: Number of top features to display.

    Returns:
        Path to the saved plot.
    """
    fig, ax = plt.subplots(figsize=(10, 8))
    shap.plots.bar(shap_values, max_display=max_features, show=False, ax=ax)
    ax.set_title("Global Feature Importance (SHAP)", fontsize=14, fontweight="bold")
    plt.tight_layout()

    path = Path(output_dir) / "shap_global_importance.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Global SHAP importance plot saved to %s", path)
    return str(path)


def plot_beeswarm(
    shap_values: shap.Explanation,
    output_dir: str,
    max_features: int = 20,
) -> str:
    """
    Generate and save a SHAP beeswarm plot showing feature value distributions.

    The beeswarm plot shows how high/low feature values push predictions
    toward or away from churn, across all customers.

    Args:
        shap_values: SHAP Explanation object.
        output_dir: Directory to save the plot.
        max_features: Number of top features to display.

    Returns:
        Path to the saved plot.
    """
    fig = plt.figure(figsize=(10, 8))
    shap.plots.beeswarm(shap_values, max_display=max_features, show=False)
    plt.title("SHAP Feature Impact (Beeswarm)", fontsize=14, fontweight="bold")
    plt.tight_layout()

    path = Path(output_dir) / "shap_beeswarm.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("SHAP beeswarm plot saved to %s", path)
    return str(path)


def explain_customer(
    shap_values: shap.Explanation,
    customer_index: int,
    output_dir: Optional[str] = None,
    top_n: int = 10,
) -> Dict:
    """
    Generate a per-customer SHAP explanation.

    Args:
        shap_values: SHAP Explanation object for the full dataset.
        customer_index: Index of the customer to explain.
        output_dir: Optional directory to save a waterfall plot.
        top_n: Number of top features to include in the explanation.

    Returns:
        Dictionary with feature names, SHAP values, and base value.
    """
    customer_shap = shap_values[customer_index]
    feature_names = customer_shap.feature_names
    values = customer_shap.values
    data = customer_shap.data
    base_value = customer_shap.base_values

    # Sort by absolute SHAP value
    sorted_indices = np.argsort(np.abs(values))[::-1][:top_n]

    explanation = {
        "base_value": float(base_value) if np.isscalar(base_value) else float(base_value[0]),
        "features": [
            {
                "name": feature_names[i],
                "shap_value": float(values[i]),
                "feature_value": float(data[i]) if not isinstance(data[i], str) else data[i],
            }
            for i in sorted_indices
        ],
    }

    # Generate waterfall plot if output directory provided
    if output_dir:
        fig = plt.figure(figsize=(10, 8))
        shap.plots.waterfall(customer_shap, max_display=top_n, show=False)
        plt.title(f"Customer {customer_index} — SHAP Explanation", fontsize=14, fontweight="bold")
        plt.tight_layout()

        path = Path(output_dir) / f"shap_waterfall_customer_{customer_index}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info("Waterfall plot for customer %d saved to %s", customer_index, path)

    return explanation


def generate_explanations(
    model,
    X_test: pd.DataFrame,
    config: dict,
) -> shap.Explanation:
    """
    Run the full explainability pipeline: compute SHAP values and generate global plots.

    Args:
        model: Trained model.
        X_test: Test feature matrix.
        config: Configuration dictionary.

    Returns:
        SHAP Explanation object (for downstream use in cross-sell, API, etc.).
    """
    plots_dir = config["paths"]["plots_dir"]

    shap_values = compute_shap_values(model, X_test)
    plot_global_importance(shap_values, plots_dir)
    plot_beeswarm(shap_values, plots_dir)

    logger.info("Explainability pipeline complete")
    return shap_values
