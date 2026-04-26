"""
ChurnShield FastAPI Application
================================
Main application that serves the REST API and loads ML model on startup.
"""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict, List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import HealthResponse
from src.data_preprocessing import load_config, preprocess
from src.evaluation import compute_metrics, find_optimal_threshold
from src.feature_engineering import engineer_features
from src.explainability import compute_shap_values
from src.model import load_model

logger = logging.getLogger(__name__)


def _parse_cors_origins() -> List[str]:
    """Read comma-separated CORS origins from environment."""
    raw = os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return origins or ["http://localhost:3000", "http://127.0.0.1:3000"]


def _build_risk_thresholds(config: dict) -> Dict[str, float]:
    """Build shared risk thresholds from config with safe fallbacks."""
    cross_sell_cfg = config.get("cross_sell", {})
    high = float(cross_sell_cfg.get("high_risk_threshold", 0.7))
    medium = float(cross_sell_cfg.get("medium_risk_threshold", 0.5))
    if medium >= high:
        logger.warning("Invalid risk thresholds (medium >= high). Falling back to defaults.")
        return {"high": 0.7, "medium": 0.5}
    return {"high": high, "medium": medium}


# Global application state — holds loaded model, data, and predictions
app_state = {
    "model": None,
    "config": None,
    "X_test": None,
    "y_test": None,
    "churn_probabilities": None,
    "shap_values": None,
    "metrics": {},
    "feature_columns": [],
    "threshold": 0.5,
    "risk_thresholds": {"high": 0.7, "medium": 0.5},
    "startup_error": None,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model and data on application startup."""
    config_path = os.environ.get("CONFIG_PATH", "config.yaml")
    try:
        config = load_config(config_path)
        app_state["config"] = config
        app_state["risk_thresholds"] = _build_risk_thresholds(config)

        model_path = config.get("paths", {}).get("model_output")
        if not model_path:
            raise KeyError("Missing required key 'paths.model_output' in config")

        if Path(model_path).exists():
            logger.info("Loading trained model from %s", model_path)
            model = load_model(model_path)
            app_state["model"] = model

            # Load and preprocess test data
            logger.info("Preparing test data for predictions...")
            X_train, X_test, y_train, y_test = preprocess(config)
            X_test = engineer_features(X_test, config)
            X_train = engineer_features(X_train, config)

            app_state["X_test"] = X_test
            app_state["y_test"] = y_test
            app_state["feature_columns"] = list(X_test.columns)

            # Generate predictions
            y_prob = model.predict_proba(X_test)[:, 1]
            y_pred = model.predict(X_test)
            app_state["churn_probabilities"] = y_prob
            metrics = compute_metrics(y_test, y_pred, y_prob)
            optimize_metric = config.get("evaluation", {}).get("optimize_metric", "f1")
            optimal_threshold, _ = find_optimal_threshold(y_test, y_prob, optimize_metric)
            metrics["optimal_threshold"] = float(optimal_threshold)
            app_state["metrics"] = metrics
            app_state["threshold"] = float(optimal_threshold)

            # Compute SHAP values
            logger.info("Computing SHAP values...")
            shap_values = compute_shap_values(model, X_test)
            app_state["shap_values"] = shap_values

            logger.info("Application ready. %d customers loaded.", len(X_test))
        else:
            logger.warning(
                "No trained model found at %s. API will return 503 until model is trained. "
                "Run: python run.py --mode full",
                model_path,
            )
    except Exception as exc:
        app_state["startup_error"] = str(exc)
        logger.exception("Startup initialization failed: %s", exc)

    yield

    # Cleanup
    app_state.clear()
    logger.info("Application shutdown.")


# Create FastAPI app
app = FastAPI(
    title="ChurnShield API",
    description="Customer churn prediction and cross-sell scoring engine",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=_parse_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)

# Register route modules
from backend.routes import dashboard, predictions, explanations, cross_sell, retrain

app.include_router(dashboard.router)
app.include_router(predictions.router)
app.include_router(explanations.router)
app.include_router(cross_sell.router)
app.include_router(retrain.router)


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    model_loaded = app_state.get("model") is not None
    startup_error = app_state.get("startup_error")
    status = "healthy" if model_loaded else "degraded"

    return HealthResponse(
        status=status,
        model_loaded=model_loaded,
        customers_loaded=len(app_state.get("X_test", [])) if app_state.get("X_test") is not None else 0,
        startup_error=startup_error,
    )
