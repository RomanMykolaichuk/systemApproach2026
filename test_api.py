"""Інтеграційні тести HTTP-маршрутів через FastAPI TestClient."""
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
BASE = {"days": 10, "arrivals": 12, "c1": 8, "c2": 5, "c3": 7}


def test_health_and_pages():
    assert client.get("/api/health").json() == {"status": "ok"}
    for path in ("/", "/static/index.html", "/docs"):
        response = client.get(path)
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    schema = client.get("/openapi.json").json()
    assert set(schema["paths"]) == {"/api/health", "/api/simulate", "/api/scenarios",
                                    "/api/experiments", "/api/optimize"}
    assert schema["paths"]["/api/optimize"]["get"]["parameters"][0]["schema"]["type"] == "integer"
    assert client.get("/api/unknown").status_code == 404
    assert client.get("/api/simulate").status_code == 405


def test_simulate():
    response = client.post("/api/simulate", json=BASE)
    assert response.status_code == 200
    data = response.json()
    assert data["processed"] == 50
    assert data["received"] == 120
    assert [data[f"q{i}"] for i in (1, 2, 3)] == [40, 30, 0]
    assert len(data["history"]) == 10
    other = client.post("/api/simulate", json={**BASE, "c2": 8}).json()
    assert other["processed"] == 70
    assert client.post("/api/simulate", json=BASE).json() == data


@pytest.mark.parametrize("field,limit", [("days", 30), ("arrivals", 20), ("c1", 20), ("c2", 20), ("c3", 20)])
def test_invalid_simulation(field, limit):
    for value in (0, -1, limit + 1, 1.0, 1.5, "1", True, None):
        assert client.post("/api/simulate", json={**BASE, field: value}).status_code == 422
    missing = {key: value for key, value in BASE.items() if key != field}
    assert client.post("/api/simulate", json=missing).status_code == 422


def test_extra_and_malformed_body():
    assert client.post("/api/simulate", json={**BASE, "unexpected": 1}).status_code == 422
    assert client.post("/api/simulate", content="{", headers={"Content-Type": "application/json"}).status_code == 422


def test_scenarios_and_experiments():
    scenarios = client.get("/api/scenarios").json()
    assert [r["id"] for r in scenarios] == list("ABCDE")
    assert [r["processed"] for r in scenarios] == [50, 50, 70, 80, 120]
    response = client.get("/api/experiments")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == len(data["configurations"]) == 729
    assert len({(r["c1"], r["c2"], r["c3"]) for r in data["configurations"]}) == 729
    assert data["budget_curve"] == [{"budget": b, "max_processed": 10 * (b // 3)} for b in range(12, 37)]


def test_optimize():
    response = client.get("/api/optimize?budget=24")
    assert response.status_code == 200
    result = response.json()
    assert result["max_processed"] == 80
    assert [(r["c1"], r["c2"], r["c3"]) for r in result["optimal_configurations"]] == [(8, 8, 8)]
    assert client.get("/api/optimize").json() == result
    assert client.get("/api/optimize?budget=12").json()["max_processed"] == 40
    assert client.get("/api/optimize?budget=36").json()["max_processed"] == 120


@pytest.mark.parametrize("value", ["11", "37", "24.0", "24.5", "true", "abc", "", "1e1", "999999"])
def test_invalid_budget(value):
    assert client.get("/api/optimize", params={"budget": value}).status_code == 422
