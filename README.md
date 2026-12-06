# OrbitalOps

An educational, software-only satellite mission simulator.

## Current capabilities

- Simulates battery discharge and temperature changes.
- Selects NORMAL or LOW_POWER mode from battery level.
- Reduces battery drain in LOW_POWER mode.
- Records mode transitions in terminal output.
- Uses immutable spacecraft state snapshots.
- Rejects invalid state inputs.
- Includes automated tests for rules, boundaries, and scenarios.

## Simulation rules

Each update advances exactly one simulated second.

| Rule | Value |
|---|---|
| Initial battery | 100% |
| Initial temperature | 20°C |
| LOW_POWER threshold | Battery at or below 95% |
| NORMAL battery drain | 0.5 percentage points/second |
| LOW_POWER battery drain | 0.1 percentage points/second |
| Temperature rise | 0.2°C/second |
| Default run length | 20 simulated seconds |

The current mode determines consumption during an interval.
The updated battery determines the mode for the next interval.

## Project structure

- `spacecraft.py`: state representation, validation, and simulation rules.
- `main.py`: terminal display and interactive execution.
- `test_main.py`: automated tests.
- `requirements-dev.txt`: development dependencies.

## Setup on Windows PowerShell

Install Python 3, then open a terminal in this folder.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

## Run

```powershell
.\.venv\Scripts\python.exe main.py
```

The display pauses approximately one real second between updates.
Simulation logic does not depend on this delay.

## Test

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

At this milestone, the suite contains 47 passing test cases
in the author's local environment.

Tests cover mode selection, drain rates, state updates, the
20-second scenario, unchanged input snapshots, and input validation.

## Known limitations

- Fictional rates and thresholds; not a physical spacecraft model.
- No charging, orbital dynamics, or thermal balance.
- Empty battery does not yet cause a simulated shutdown.
- Mode is determined only by battery level.
- No communications, dashboard, or command authentication yet.
- Type hints do not provide runtime validation by themselves.
- Passing tests do not establish flight readiness or certification.

## Intended use

Portfolio development and learning only.
Not for operating real aircraft or spacecraft.

## Telemetry recording

Each run writes telemetry to `runs/telemetry.csv`.

The file contains:
- elapsed_seconds
- battery_percent
- temperature_c
- mode

A default run records the initial state and 20 updates:
21 data records plus one header row.

Each run replaces the previous recording.
Generated recordings are excluded from Git.

## Command-line options

Run with the default settings:

```powershell
.\.venv\Scripts\python.exe main.py
```

Run 60 simulated seconds without a display delay:

```powershell
.\.venv\Scripts\python.exe main.py --steps 60 --delay 0
```

Display available options:

```powershell
.\.venv\Scripts\python.exe main.py --help
```

- `--steps`: non-negative number of one-second simulation updates.
- `--delay`: finite, non-negative real-time delay between updates.
- The initial state is always recorded, including when steps is zero.
- Display delay does not change the simulation time step.

## Ground-service API

Start the local development server:

```powershell
.\.venv\Scripts\python.exe -m uvicorn ground_service:app --reload --host 127.0.0.1 --port 8000
```

Open the interactive documentation:

http://127.0.0.1:8000/docs

Current endpoints:

- `GET /health`: confirms that the web service responds.
- `GET /spacecraft/initial-state`: returns a static initial state.

The API does not yet receive live telemetry or control the simulator.