from dataclasses import asdict

from fastapi import FastAPI

from orbitalops.simulation.spacecraft import (
    SpacecraftState,
    select_mode,
)

app = FastAPI(
    title="OrbitalOps Ground Service",
    description="Educational satellite simulation API.",
    version="0.1.0",
)


@app.get("/health")
def get_health():
    return {
        "service": "orbitalops-ground",
        "status": "ok",
    }


@app.get("/spacecraft/initial-state")
def get_initial_state():
    battery_percent = 100.0

    state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=battery_percent,
        temperature_c=20.0,
        mode=select_mode(battery_percent),
    )

    return asdict(state)