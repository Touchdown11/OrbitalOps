import pytest
from fastapi.testclient import TestClient

from src.orbitalops.ground.api import app
from src.orbitalops.ground.api import get_recording_path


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

@pytest.fixture
def recording_path(tmp_path):
    path = tmp_path / "telemetry.csv"

    app.dependency_overrides[get_recording_path] = lambda: path

    try:
        yield path
    finally:
        app.dependency_overrides.pop(get_recording_path, None)


def test_recording_endpoint_returns_recorded_states(recording_path):
    recording_path.write_text(
        "elapsed_seconds,battery_percent,temperature_c,mode\n"
        "0,100.0,20.0,NORMAL\n"
        "1,99.5,20.2,NORMAL\n",
        encoding="utf-8",
    )

    response = client.get("/recordings/latest")

    assert response.status_code == 200

    body = response.json()

    assert body["source"] == "recorded_csv"
    assert body["is_live"] is False
    assert body["record_count"] == 2

    assert body["states"] == [
        {
            "elapsed_seconds": 0,
            "battery_percent": 100.0,
            "temperature_c": 20.0,
            "mode": "NORMAL",
        },
        {
            "elapsed_seconds": 1,
            "battery_percent": 99.5,
            "temperature_c": 20.2,
            "mode": "NORMAL",
        },
    ]


def test_recording_endpoint_returns_404_when_missing(recording_path):
    response = client.get("/recordings/latest")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "No recording is available",
    }


def test_recording_endpoint_rejects_invalid_data(recording_path):
    recording_path.write_text(
        "elapsed_seconds,battery_percent,temperature_c,mode\n"
        "0,150.0,20.0,NORMAL\n",
        encoding="utf-8",
    )

    response = client.get("/recordings/latest")

    assert response.status_code == 500
    assert response.json() == {
        "detail": "The recording contains invalid telemetry",
    }


def test_recording_endpoint_handles_unreadable_path(recording_path):
    # A directory cannot be read as a CSV file.
    recording_path.mkdir()

    response = client.get("/recordings/latest")

    assert response.status_code == 500
    assert response.json() == {
        "detail": "The recording could not be read",
    }