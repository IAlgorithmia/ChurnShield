# Testing Patterns (pytest + httpx)

This guide shows concrete patterns used in this repository. Prefer deterministic,
behavior-oriented tests with explicit Arrange / Act / Assert structure.

## 1) Arrange / Act / Assert Structure

### Before (hard to read)
```python
import pytest

def test_total_price():
    result = calculate_total([10, 20], 0.1)
    assert result == 27
```

### After (clear AAA)
```python
import pytest


def test_total_price_applies_discount() -> None:
    # Arrange
    prices = [10, 20]
    discount = 0.1

    # Act
    result = calculate_total(prices, discount)

    # Assert
    assert result == 27
```

## 2) Mocking a Service Dependency

### Before (real external call)
```python
def test_fetch_profile_live() -> None:
    profile = fetch_profile("user-1")
    assert profile["id"] == "user-1"
```

### After (mock boundary with monkeypatch)
```python
from typing import Any


def test_fetch_profile_uses_client(monkeypatch) -> None:
    # Arrange
    def fake_get(path: str) -> dict[str, Any]:
        assert path == "/profiles/user-1"
        return {"id": "user-1", "name": "Asha"}

    monkeypatch.setattr("src.profile_service.api_get", fake_get)

    # Act
    profile = fetch_profile("user-1")

    # Assert
    assert profile == {"id": "user-1", "name": "Asha"}
```

## 3) Testing Async Functions and Error Paths

### Before (only happy path)
```python
import pytest

@pytest.mark.asyncio
async def test_predict_churn_ok() -> None:
    result = await predict_churn({"tenure": 10})
    assert "score" in result
```

### After (happy path + error path)
```python
import pytest


@pytest.mark.asyncio
async def test_predict_churn_returns_score(async_client) -> None:
    # Arrange
    payload = {"tenure": 10, "monthly_charges": 85.0}

    # Act
    response = await async_client.post("/predict", json=payload)

    # Assert
    assert response.status_code == 200
    assert "score" in response.json()


@pytest.mark.asyncio
async def test_predict_churn_rejects_invalid_payload(async_client) -> None:
    # Arrange
    payload = {"tenure": -1}

    # Act
    response = await async_client.post("/predict", json=payload)

    # Assert
    assert response.status_code in (400, 422)
```

## 4) Testing a Database Transaction

### Pattern
```python
import pytest


@pytest.mark.asyncio
async def test_with_transaction_rolls_back_on_error(db_client) -> None:
    # Arrange
    async def failing_work(conn):
        await conn.execute("INSERT INTO events (id, name) VALUES ($1, $2)", "evt-1", "created")
        raise RuntimeError("forced failure")

    # Act / Assert
    with pytest.raises(RuntimeError, match="forced failure"):
        await db_client.with_transaction(failing_work)

    # Assert transaction rollback
    row = await db_client.fetch_one("SELECT COUNT(*) AS c FROM events WHERE id = $1", "evt-1")
    assert row["c"] == 0
```

## 5) Factory Function for Test Data

### Pattern
```python
def customer_factory(**overrides):
    data = {
        "customer_id": "cust-001",
        "tenure": 24,
        "monthly_charges": 72.5,
        "contract": "Month-to-month",
        "churn": 0,
    }
    data.update(overrides)
    return data


def test_feature_builder_includes_contract_encoding() -> None:
    # Arrange
    customer = customer_factory(contract="Two year")

    # Act
    features = build_features(customer)

    # Assert
    assert "contract_two_year" in features
    assert features["contract_two_year"] == 1
```

## 6) Boundary Value Testing

### Pattern
```python
import pytest


@pytest.mark.parametrize(
    "tenure,expected_status",
    [
        (0, 200),      # lower bound
        (1, 200),      # just above lower bound
        (120, 200),    # upper valid bound
        (-1, 422),     # below lower bound
        (121, 422),    # above upper bound
    ],
)
def test_tenure_boundaries(client, tenure: int, expected_status: int) -> None:
    # Arrange
    payload = {"tenure": tenure, "monthly_charges": 50.0}

    # Act
    response = client.post("/predict", json=payload)

    # Assert
    assert response.status_code == expected_status
```

## Notes
- Prefer `httpx.AsyncClient` for API contracts.
- Freeze time when needed with `freezegun` or a fixed datetime fixture.
- Keep one conceptual assertion per test function.
