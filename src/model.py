"""
Model Training Module
=====================
XGBoost classifier with a custom focal-loss objective function.
Focal loss down-weights easy-to-classify examples and focuses on hard cases,
which is especially useful for imbalanced classification.

Integrates with MLflow for experiment tracking when available.
"""

import logging
import os
import pickle
from pathlib import Path
from typing import Callable, Optional, Tuple

import numpy as np
import pandas as pd
import xgboost as xgb

try:
    import cloudpickle  # type: ignore
except ImportError:  # pragma: no cover
    cloudpickle = None

logger = logging.getLogger(__name__)


def focal_loss_objective(alpha: float, gamma: float) -> Callable:
    """
    Create a focal loss objective function for XGBoost.

    Focal Loss: FL(p_t) = -alpha_t * (1 - p_t)^gamma * log(p_t)

    Where:
        - p_t is the predicted probability for the true class
        - alpha weights the minority class higher
        - gamma focuses on hard-to-classify examples (gamma=0 → standard log loss)

    Args:
        alpha: Class weight for positive (churn) class. Higher → more weight on churners.
        gamma: Focusing parameter. Higher → more focus on hard examples.

    Returns:
        Objective function compatible with XGBoost's custom objective API.
    """
    def _focal_loss(
        y_true_or_pred: np.ndarray,
        y_pred_or_dtrain: np.ndarray | xgb.DMatrix,
    ) -> Tuple[np.ndarray, np.ndarray]:
        # Support both XGBoost objective signatures:
        # 1) (preds, dtrain) from native API
        # 2) (labels, preds) from sklearn wrapper in newer XGBoost
        if isinstance(y_pred_or_dtrain, xgb.DMatrix):
            y_pred = np.asarray(y_true_or_pred)
            y_true = y_pred_or_dtrain.get_label()
        else:
            y_true = np.asarray(y_true_or_pred)
            y_pred = np.asarray(y_pred_or_dtrain)

        # Sigmoid to convert raw predictions to probabilities
        p = 1.0 / (1.0 + np.exp(-y_pred))
        # Clip for numerical stability
        p = np.clip(p, 1e-7, 1 - 1e-7)

        # Focal loss gradient and hessian
        # For positive class (y=1): alpha * (1-p)^gamma * [gamma*p*log(p) + (1-p)]
        # For negative class (y=0): (1-alpha) * p^gamma * [-gamma*(1-p)*log(1-p) + p]

        alpha_t = np.where(y_true == 1, alpha, 1 - alpha)
        p_t = np.where(y_true == 1, p, 1 - p)

        # Gradient
        grad = alpha_t * (
            -(1 - p_t) ** gamma * (gamma * p_t * np.log(np.maximum(p_t, 1e-7)) + p_t - 1)
        )
        # Correct sign: gradient of loss w.r.t. prediction
        grad = np.where(y_true == 1, -grad, grad)

        # Hessian (second derivative approximation)
        hess = alpha_t * p * (1 - p) * (
            (1 - p_t) ** gamma
            + gamma * (1 - p_t) ** (gamma - 1) * p_t * (1 - p_t)
        )
        hess = np.maximum(hess, 1e-7)  # Ensure positive definite

        return grad, hess

    return _focal_loss


def train_model(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    config: dict,
) -> xgb.XGBClassifier:
    """
    Train an XGBoost classifier with focal loss.

    Args:
        X_train: Training feature matrix (after resampling).
        y_train: Training labels.
        config: Configuration dictionary from config.yaml.

    Returns:
        Trained XGBClassifier instance.
    """
    model_cfg = config["model"]
    focal_cfg = model_cfg["focal_loss"]

    logger.info(
        "Training XGBoost with focal loss (alpha=%.2f, gamma=%.2f)",
        focal_cfg["alpha"],
        focal_cfg["gamma"],
    )

    model = xgb.XGBClassifier(
        objective=focal_loss_objective(focal_cfg["alpha"], focal_cfg["gamma"]),
        n_estimators=model_cfg["n_estimators"],
        max_depth=model_cfg["max_depth"],
        learning_rate=model_cfg["learning_rate"],
        subsample=model_cfg["subsample"],
        colsample_bytree=model_cfg["colsample_bytree"],
        min_child_weight=model_cfg["min_child_weight"],
        reg_alpha=model_cfg["reg_alpha"],
        reg_lambda=model_cfg["reg_lambda"],
        random_state=model_cfg["random_state"],
        eval_metric="logloss",
    )

    model.fit(
        X_train,
        y_train,
        verbose=False,
    )

    logger.info("Model training complete. %d estimators fitted.", model_cfg["n_estimators"])
    return model


def save_model(model: xgb.XGBClassifier, output_path: str) -> None:
    """
    Save trained model to disk as a pickle file.

    Args:
        model: Trained XGBClassifier.
        output_path: File path to save the model.
    """
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        if cloudpickle is not None:
            cloudpickle.dump(model, f)
        else:
            pickle.dump(model, f)
    logger.info("Model saved to %s", output_path)


def load_model(model_path: str) -> xgb.XGBClassifier:
    """
    Load a trained model from disk.

    Args:
        model_path: Path to the saved pickle file.

    Returns:
        Loaded XGBClassifier instance.
    """
    with open(model_path, "rb") as f:
        if cloudpickle is not None:
            model = cloudpickle.load(f)
        else:
            model = pickle.load(f)
    logger.info("Model loaded from %s", model_path)
    return model


def log_to_mlflow(
    model: xgb.XGBClassifier,
    config: dict,
    metrics: dict,
    artifacts_dir: Optional[str] = None,
) -> None:
    """
    Log training run to MLflow (if available).

    Args:
        model: Trained model.
        config: Configuration dictionary.
        metrics: Dictionary of evaluation metrics.
        artifacts_dir: Directory of artifacts (plots, reports) to log.
    """
    try:
        import mlflow
        import mlflow.xgboost

        mlflow_cfg = config.get("mlflow", {})
        tracking_uri = os.environ.get("MLFLOW_TRACKING_URI", mlflow_cfg.get("tracking_uri", ""))

        if not tracking_uri:
            logger.info("No MLflow tracking URI configured. Skipping MLflow logging.")
            return

        mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_experiment(mlflow_cfg.get("experiment_name", "churnshield"))

        with mlflow.start_run(run_name="xgb_focal_loss"):
            # Log parameters
            model_cfg = config["model"]
            mlflow.log_params({
                "n_estimators": model_cfg["n_estimators"],
                "max_depth": model_cfg["max_depth"],
                "learning_rate": model_cfg["learning_rate"],
                "subsample": model_cfg["subsample"],
                "colsample_bytree": model_cfg["colsample_bytree"],
                "focal_alpha": model_cfg["focal_loss"]["alpha"],
                "focal_gamma": model_cfg["focal_loss"]["gamma"],
                "resampling": config["resampling"]["method"],
            })

            # Log metrics
            mlflow.log_metrics(metrics)

            # Log model
            mlflow.xgboost.log_model(model, "model")

            # Log artifacts
            if artifacts_dir and Path(artifacts_dir).exists():
                mlflow.log_artifacts(artifacts_dir)

            logger.info("Logged run to MLflow experiment '%s'", mlflow_cfg.get("experiment_name"))

    except ImportError:
        logger.warning("MLflow not installed. Skipping experiment logging.")
    except Exception as e:
        logger.warning("MLflow logging failed: %s. Continuing without tracking.", str(e))
