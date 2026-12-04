from fastapi.testclient import TestClient
from ecommerce_demand_forecasting.api import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_endpoint_returns_domain_result():
    response = client.post("/analyze", json={"records": [{"sku":"SKU-1","date":"2026-12-01","units_sold":2},{"sku":"SKU-1","date":"2026-12-02","units_sold":4}]})
    assert response.status_code == 200
    assert "result" in response.json()


def test_invalid_payload_returns_422():
    response = client.post("/analyze", json={"records": "not-a-list"})
    assert response.status_code == 422


def test_backtest_endpoint_returns_metrics():
    response = client.post("/backtest", json={"records": [
        {"sku": "A", "date": "2026-01-01", "units_sold": 2},
        {"sku": "A", "date": "2026-01-02", "units_sold": 4},
        {"sku": "A", "date": "2026-01-03", "units_sold": 6},
    ], "window": 2, "min_history": 2})
    assert response.status_code == 200
    assert response.json()["metrics"]["mae"] == 3.0
