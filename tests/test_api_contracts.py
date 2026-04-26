from typing import Dict, Any

import numpy as np
import pytest
from fastapi.testclient import TestClient

from backend.app import app, app_state


class DummyModel:
    def predict_proba(self, X):
        return np.tile(np.array([0.2, 0.8]), (len(X), 1))


@pytest.fixture(autouse=True)
def _restore_app_state():
    snapshot: Dict[str, Any] = dict(app_state)
    yield
    app_state.clear()
    app_state.update(snapshot)


def test_health_endpoint_returns_status_payload() -> None:
    app_state["model"] = None
    app_state["startup_error"] = None

    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    body = response.json()
    assert "status" in body
    assert "model_loaded" in body
    assert body["status"] in {"healthy", "degraded"}


def test_predict_single_rejects_feature_schema_mismatch() -> None:
    app_state["model"] = DummyModel()
    app_state["feature_columns"] = ["a", "b"]
    app_state["threshold"] = 0.5
    app_state["risk_thresholds"] = {"high": 0.7, "medium": 0.5}

    with TestClient(app) as client:
        response = client.post("/api/predict/", json={"features": {"a": 1.0}})

    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail["message"] == "Feature schema mismatch."
    assert "b" in detail["missing_features"]


def test_predict_batch_returns_typed_shape() -> None:
    app_state["churn_probabilities"] = np.array([0.2, 0.8])
    app_state["threshold"] = 0.5
    app_state["risk_thresholds"] = {"high": 0.7, "medium": 0.5}

    with TestClient(app) as client:
        response = client.get("/api/predict/batch")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["predictions"]) == 2
    assert {"customer_index", "churn_probability", "churn_prediction", "risk_tier"}.issubset(
        set(body["predictions"][0].keys())
    )
