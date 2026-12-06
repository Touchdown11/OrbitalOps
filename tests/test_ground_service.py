from fastapi.testclient import TestClient

from src.orbitalops.ground.api import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "service": "orbitalops-ground",
        "status": "ok",
    }


def test_initial_state_endpoint():
    response = client.get("/spacecraft/initial-state")

    assert response.status_code == 200
    assert response.json() == {
        "elapsed_seconds": 0,
        "battery_percent": 100.0,
        "temperature_c": 20.0,
        "mode": "NORMAL",
    }


def test_unknown_endpoint_returns_not_found():
    response = client.get("/does-not-exist")

    assert response.status_code == 404