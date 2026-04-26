"""
Retraining Module
=================
Sliding-window retraining pipeline that simulates monthly model refreshes.
Uses tenure as a proxy for time to create chronological data windows.
Enforces a minimum accuracy gate before model promotion.
"""

import logging
from pathlib import Path
from typing import List, Dict

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

from src.model import train_model, focal_loss_objective
from src.feature_engineering import engineer_features

logger = logging.getLogger(__name__)


def create_sliding_windows(
    df: pd.DataFrame,
    tenure_col: str = "tenure",
    train_window: int = 6,
    test_window: int = 1,
) -> List[Dict]:
    """
    Create chronological sliding windows using tenure as time proxy.

    Args:
        df: Full dataset with tenure column.
        tenure_col: Column name for tenure (in months).
        train_window: Number of months for training window.
        test_window: Number of months for test window.

    Returns:
        List of dicts with 'train_start', 'train_end', 'test_start', 'test_end',
        'train_idx', 'test_idx' keys.
    """
    min_tenure = int(df[tenure_col].min())
    max_tenure = int(df[tenure_col].max())

    windows = []
    start = min_tenure

    while start + train_window + test_window <= max_tenure:
        train_end = start + train_window
        test_end = train_end + test_window

        train_mask = (df[tenure_col] >= start) & (df[tenure_col] < train_end)
        test_mask = (df[tenure_col] >= train_end) & (df[tenure_col] < test_end)

        train_idx = df[train_mask].index.tolist()
        test_idx = df[test_mask].index.tolist()

        if len(train_idx) > 50 and len(test_idx) > 10:
            windows.append({
                "train_start": start,
                "train_end": train_end,
                "test_start": train_end,
                "test_end": test_end,
                "train_idx": train_idx,
                "test_idx": test_idx,
            })

        start += test_window

    logger.info("Created %d sliding windows from tenure %d to %d", len(windows), min_tenure, max_tenure)
    return windows


def run_retraining(
    X: pd.DataFrame,
    y: pd.Series,
    config: dict,
) -> pd.DataFrame:
    """
    Execute the sliding-window retraining pipeline.

    For each window:
    1. Train a new model on the window's training data
    2. Evaluate on the window's test data
    3. Check against the accuracy gate
    4. Log results

    Args:
        X: Full feature matrix.
        y: Full label series.
        config: Configuration dictionary.

    Returns:
        DataFrame with per-window results.
    """
    retrain_cfg = config["retrain"]
    results = []

    # We need tenure in the data for windowing
    if "tenure" not in X.columns:
        logger.warning("tenure column not found in features. Using index-based windowing.")
        X = X.copy()
        X["tenure"] = np.linspace(0, 72, len(X)).astype(int)

    windows = create_sliding_windows(
        X,
        train_window=retrain_cfg["train_window_months"],
        test_window=retrain_cfg["test_window_months"],
    )

    if not windows:
        logger.warning("No valid windows created. Skipping retraining simulation.")
        return pd.DataFrame()

    best_accuracy = 0

    for i, window in enumerate(windows):
        X_train_w = X.loc[window["train_idx"]].drop(columns=["tenure"], errors="ignore")
        X_test_w = X.loc[window["test_idx"]].drop(columns=["tenure"], errors="ignore")
        y_train_w = y.loc[window["train_idx"]]
        y_test_w = y.loc[window["test_idx"]]

        try:
            model = train_model(X_train_w, y_train_w, config)
            y_pred = model.predict(X_test_w)
            y_prob = model.predict_proba(X_test_w)[:, 1]

            accuracy = accuracy_score(y_test_w, y_pred)
            f1 = f1_score(y_test_w, y_pred, zero_division=0)

            try:
                auc_score = roc_auc_score(y_test_w, y_prob)
            except ValueError:
                auc_score = 0.0

            passed_gate = accuracy >= retrain_cfg["min_accuracy_gate"]

            if accuracy > best_accuracy:
                best_accuracy = accuracy

            result = {
                "window": i + 1,
                "train_period": f"{window['train_start']}-{window['train_end']} months",
                "test_period": f"{window['test_start']}-{window['test_end']} months",
                "train_size": len(window["train_idx"]),
                "test_size": len(window["test_idx"]),
                "accuracy": round(accuracy, 4),
                "f1_score": round(f1, 4),
                "roc_auc": round(auc_score, 4),
                "passed_gate": passed_gate,
                "gate_threshold": retrain_cfg["min_accuracy_gate"],
            }
            results.append(result)

            status = "✓ PASS" if passed_gate else "✗ FAIL"
            logger.info(
                "Window %d [%s]: accuracy=%.4f, f1=%.4f, auc=%.4f %s",
                i + 1, result["train_period"], accuracy, f1, auc_score, status,
            )

        except Exception as e:
            logger.error("Window %d failed: %s", i + 1, str(e))
            results.append({
                "window": i + 1,
                "train_period": f"{window['train_start']}-{window['train_end']} months",
                "test_period": f"{window['test_start']}-{window['test_end']} months",
                "error": str(e),
            })

    df = pd.DataFrame(results)

    # Save results
    output_path = retrain_cfg.get("output_log", "outputs/reports/retrain_log.csv")
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info("Retraining log saved to %s", output_path)

    passed = df["passed_gate"].sum() if "passed_gate" in df.columns else 0
    total = len(df)
    logger.info("Retraining complete: %d/%d windows passed the %.0f%% accuracy gate",
                passed, total, retrain_cfg["min_accuracy_gate"] * 100)

    return df
