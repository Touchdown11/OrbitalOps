from dataclasses import asdict
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException

from orbitalops.simulation.spacecraft import (
    SpacecraftState,
    select_mode,
)
from orbitalops.telemetry.csv_reader import read_telemetry

from src.orbitalops.ground.schemas import (
    HealthResponse,
    RecordingResponse,
    SpacecraftStateResponse,
)


app = FastAPI(
    title="OrbitalOps Ground Service",
    description="Educational satellite simulation API.",
    version="0.1.0",
)


def get_recording_path():
    """Locate the recording relative to the server's working directory."""
    return Path.cwd() / "runs" / "telemetry.csv"


@app.get("/health", response_model=HealthResponse)
def get_health():
    return {
        "service": "orbitalops-ground",
        "status": "ok",
    }


@app.get(
    "/spacecraft/initial-state",
    response_model=SpacecraftStateResponse,
)
def get_initial_state():
    battery_percent = 100.0

    state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=battery_percent,
        temperature_c=20.0,
        mode=select_mode(battery_percent),
    )

    return asdict(state)


@app.get(
    "/recordings/latest",
    response_model=RecordingResponse,
)
def get_latest_recording(
    recording_path: Path = Depends(get_recording_path),
):
    try:
        states = read_telemetry(recording_path)

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="No recording is available",
        ) from None

    except (ValueError, UnicodeError):
        raise HTTPException(
            status_code=500,
            detail="The recording contains invalid telemetry",
        ) from None

    except OSError:
        raise HTTPException(
            status_code=500,
            detail="The recording could not be read",
        ) from None

    return {
        "source": "recorded_csv",
        "is_live": False,
        "record_count": len(states),
        "states": [asdict(state) for state in states],
    }