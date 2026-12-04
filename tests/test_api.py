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
