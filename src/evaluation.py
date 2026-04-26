"""
Evaluation Module
=================
Computes classification metrics, generates performance plots, and tunes
the decision threshold for optimal business outcomes.
"""

import logging
from pathlib import Path
from typing import Dict, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    auc,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

logger = logging.getLogger(__name__)

# Use a clean style for all plots
plt.style.use("seaborn-v0_8-darkgrid")
sns.set_palette("husl")


def compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_prob: np.ndarray,
) -> Dict[str, float]:
    """
    Compute a comprehensive set of classification metrics.

    Args:
        y_true: True labels.
        y_pred: Predicted binary labels.
        y_prob: Predicted probabilities for positive class.

    Returns:
        Dictionary of metric names to values.
    """
    metrics = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_true, y_prob),
    }

    logger.info("Evaluation metrics: %s", {k: f"{v:.4f}" for k, v in metrics.items()})
    return metrics


def precision_at_top_k(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    top_k_percent: float = 5.0,
) -> float:
    """
    Calculate precision within the top k% of predicted probabilities.

    This is the core business metric: of the customers we flag as highest-risk,
    what fraction actually churned?

    Args:
        y_true: True labels.
        y_prob: Predicted probabilities.
        top_k_percent: Percentage of top predictions to evaluate.

    Returns:
        Precision at top-k%.
    """
    n_top = max(1, int(len(y_true) * top_k_percent / 100))
    top_indices = np.argsort(y_prob)[-n_top:]
    precision = y_true.iloc[top_indices].mean() if hasattr(y_true, "iloc") else y_true[top_indices].mean()

    logger.info("Precision @ top %.0f%% (%d customers): %.4f", top_k_percent, n_top, precision)
    return precision


def find_optimal_threshold(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    metric: str = "f1",
) -> Tuple[float, float]:
    """
    Find the optimal decision threshold that maximizes the given metric.

    Args:
        y_true: True labels.
        y_prob: Predicted probabilities.
        metric: Metric to optimize ('f1' or 'precision' or 'recall').

    Returns:
        Tuple of (optimal_threshold, best_metric_value).
    """
    thresholds = np.arange(0.1, 0.9, 0.01)
    best_score = 0
    best_threshold = 0.5

    for t in thresholds:
        y_pred = (y_prob >= t).astype(int)
        if metric == "f1":
            score = f1_score(y_true, y_pred, zero_division=0)
        elif metric == "precision":
            score = precision_score(y_true, y_pred, zero_division=0)
        elif metric == "recall":
            score = recall_score(y_true, y_pred, zero_division=0)
        else:
            score = f1_score(y_true, y_pred, zero_division=0)

        if score > best_score:
            best_score = score
            best_threshold = t

    logger.info("Optimal threshold (by %s): %.2f (score: %.4f)", metric, best_threshold, best_score)
    return best_threshold, best_score


def plot_confusion_matrix(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    output_dir: str,
) -> str:
    """
    Plot and save a confusion matrix heatmap.

    Args:
        y_true: True labels.
        y_pred: Predicted labels.
        output_dir: Directory to save the plot.

    Returns:
        Path to the saved plot.
    """
    cm = confusion_matrix(y_true, y_pred)
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["No Churn", "Churn"],
        yticklabels=["No Churn", "Churn"],
        ax=ax,
    )
    ax.set_xlabel("Predicted", fontsize=12)
    ax.set_ylabel("Actual", fontsize=12)
    ax.set_title("Confusion Matrix", fontsize=14, fontweight="bold")
    plt.tight_layout()

    path = Path(output_dir) / "confusion_matrix.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Confusion matrix saved to %s", path)
    return str(path)


def plot_roc_curve(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    output_dir: str,
) -> str:
    """
    Plot and save the ROC curve with AUC score.

    Args:
        y_true: True labels.
        y_prob: Predicted probabilities.
        output_dir: Directory to save the plot.

    Returns:
        Path to the saved plot.
    """
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    roc_auc = auc(fpr, tpr)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(fpr, tpr, color="#4361ee", lw=2, label=f"ROC Curve (AUC = {roc_auc:.4f})")
    ax.plot([0, 1], [0, 1], color="gray", lw=1, linestyle="--", label="Random Baseline")
    ax.fill_between(fpr, tpr, alpha=0.1, color="#4361ee")
    ax.set_xlabel("False Positive Rate", fontsize=12)
    ax.set_ylabel("True Positive Rate", fontsize=12)
    ax.set_title("ROC Curve", fontsize=14, fontweight="bold")
    ax.legend(loc="lower right", fontsize=11)
    plt.tight_layout()

    path = Path(output_dir) / "roc_curve.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("ROC curve saved to %s", path)
    return str(path)


def plot_precision_recall_curve(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    output_dir: str,
) -> str:
    """
    Plot and save the Precision-Recall curve.

    Args:
        y_true: True labels.
        y_prob: Predicted probabilities.
        output_dir: Directory to save the plot.

    Returns:
        Path to the saved plot.
    """
    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    pr_auc = auc(recall, precision)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(recall, precision, color="#f72585", lw=2, label=f"PR Curve (AUC = {pr_auc:.4f})")
    ax.fill_between(recall, precision, alpha=0.1, color="#f72585")
    ax.set_xlabel("Recall", fontsize=12)
    ax.set_ylabel("Precision", fontsize=12)
    ax.set_title("Precision-Recall Curve", fontsize=14, fontweight="bold")
    ax.legend(loc="upper right", fontsize=11)
    plt.tight_layout()

    path = Path(output_dir) / "precision_recall_curve.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("Precision-Recall curve saved to %s", path)
    return str(path)


def evaluate_model(
    model,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    config: dict,
) -> Dict[str, float]:
    """
    Run the full evaluation pipeline: metrics, plots, threshold tuning.

    Args:
        model: Trained model with predict and predict_proba methods.
        X_test: Test feature matrix.
        y_test: Test labels.
        config: Configuration dictionary.

    Returns:
        Dictionary of all evaluation metrics.
    """
    eval_cfg = config["evaluation"]
    plots_dir = config["paths"]["plots_dir"]

    # Get predictions
    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)

    # Core metrics
    metrics = compute_metrics(y_test, y_pred, y_prob)

    # Precision @ top-k%
    p_at_k = precision_at_top_k(y_test, y_prob, eval_cfg["top_k_percent"])
    metrics[f"precision_at_top_{eval_cfg['top_k_percent']}pct"] = p_at_k

    # Optimal threshold
    opt_threshold, opt_score = find_optimal_threshold(y_test, y_prob, eval_cfg["optimize_metric"])
    metrics["optimal_threshold"] = opt_threshold

    # Classification report (logged, not returned)
    report = classification_report(y_test, y_pred, target_names=["No Churn", "Churn"])
    logger.info("\nClassification Report:\n%s", report)

    # Generate plots
    plot_confusion_matrix(y_test, y_pred, plots_dir)
    plot_roc_curve(y_test, y_prob, plots_dir)
    plot_precision_recall_curve(y_test, y_prob, plots_dir)

    return metrics
