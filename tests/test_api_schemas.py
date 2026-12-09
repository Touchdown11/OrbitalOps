import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from orbitalops.ground.api import app
from orbitalops.ground.schemas import RecordingResponse


def valid_recording():
    return {
        "source": "recorded_csv",
        "is_live": False,
        "record_count": 1,
        "states": [
            {
                "elapsed_seconds": 0,
                "battery_percent": 100.0,
                "temperature_c": 20.0,
                "mode": "NORMAL",
            }
        ],
    }


def test_recording_model_rejects_live_label():
    data = valid_recording()
    data["is_live"] = True

    with pytest.raises(ValidationError):
        RecordingResponse.model_validate(data)


def test_recording_model_rejects_incorrect_count():
    data = valid_recording()
    data["record_count"] = 2

    with pytest.raises(ValidationError, match="record_count"):
        RecordingResponse.model_validate(data)


def test_openapi_declares_recording_response_model():
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    response_schema = schema["paths"]["/recordings/latest"]["get"][
        "responses"
    ]["200"]["content"]["application/json"]["schema"]

    assert response_schema["$ref"] == (
        "#/components/schemas/RecordingResponse"
    )

    assert "RecordingResponse" in schema["components"]["schemas"]