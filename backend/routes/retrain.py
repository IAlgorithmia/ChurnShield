"""
Retraining Routes
=================
Endpoints for viewing retraining history and triggering new retraining runs.
"""

import logging
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException

from backend.schemas import (
    RetrainHistoryResponse,
    RetrainTriggerResponse,
    RetrainWindow,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/retrain", tags=["Retraining"])


def _get_state():
    from backend.app import app_state
    return app_state


def _get_config_or_503(state: dict) -> dict:
    """Return loaded config or raise a service-unavailable error."""
    config = state.get("config")
    if config is None:
        raise HTTPException(status_code=503, detail="Service configuration not loaded.")
    return config


def _get_retrain_config_or_503(config: dict) -> dict:
    """Return retraining config section or raise a service-unavailable error."""
    retrain_config = config.get("retrain")
    if retrain_config is None:
        raise HTTPException(status_code=503, detail="Retraining configuration is unavailable.")
    return retrain_config


@router.get("/history", response_model=RetrainHistoryResponse)
async def get_retrain_history():
    """Get the sliding-window retraining history log."""
    state = _get_state()
    config = _get_config_or_503(state)
    retrain_config = _get_retrain_config_or_503(config)
    log_path = retrain_config.get("output_log")
    if not log_path:
        raise HTTPException(status_code=503, detail="Retraining output log path is not configured.")

    if not Path(log_path).exists():
        raise HTTPException(status_code=404, detail="No retraining history found. Run retraining first.")

    df = pd.read_csv(log_path)
    windows = []
    for _, row in df.iterrows():
        if "error" in row and pd.notna(row.get("error")):
            continue
        windows.append(RetrainWindow(
            window=int(row["window"]),
            train_period=str(row["train_period"]),
            test_period=str(row["test_period"]),
            train_size=int(row["train_size"]),
            test_size=int(row["test_size"]),
            accuracy=float(row["accuracy"]),
            f1_score=float(row["f1_score"]),
            roc_auc=float(row["roc_auc"]),
            passed_gate=bool(row["passed_gate"]),
            gate_threshold=float(row["gate_threshold"]),
        ))

    passed = sum(1 for w in windows if w.passed_gate)
    gate = retrain_config.get("min_accuracy_gate")
    if gate is None:
        raise HTTPException(status_code=503, detail="Retraining gate threshold is not configured.")

    return RetrainHistoryResponse(
        windows=windows,
        total_windows=len(windows),
        passed_count=passed,
        gate_threshold=float(gate),
    )


@router.post("/trigger", response_model=RetrainTriggerResponse)
async def trigger_retrain():
    """Trigger a new retraining run."""
    state = _get_state()
    if state.get("model") is None:
        raise HTTPException(status_code=503, detail="Model not loaded. Train initial model first.")
    config = _get_config_or_503(state)
    _get_retrain_config_or_503(config)

    try:
        from src.data_preprocessing import preprocess
        from src.feature_engineering import engineer_features
        from src.retrain import run_retraining

        X_train, X_test, y_train, y_test = preprocess(config)
        X_all = pd.concat([X_train, X_test], ignore_index=True)
        y_all = pd.concat([y_train, y_test], ignore_index=True)
        X_all = engineer_features(X_all, config)

        results = run_retraining(X_all, y_all, config)

        passed = int(results["passed_gate"].sum()) if "passed_gate" in results.columns else 0

        return RetrainTriggerResponse(
            status="completed",
            message=f"Retraining complete. {passed}/{len(results)} windows passed the accuracy gate.",
            windows_processed=len(results),
            windows_passed=passed,
        )

    except Exception as e:
        logger.error("Retraining failed: %s", str(e))
        raise HTTPException(status_code=500, detail=f"Retraining error: {str(e)}")
