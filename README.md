# OrbitalOps

An educational, software-only satellite mission simulator
and ground-service API.

Not intended for operating real aircraft or spacecraft.

## Current capabilities

- Deterministic, one-second simulation updates.
- Battery discharge and simplified temperature changes.
- NORMAL and LOW_POWER operating modes.
- Immutable spacecraft state snapshots.
- Input validation.
- Terminal telemetry and mode-transition messages.
- CSV recording.
- Configurable simulation length and display delay.
- Ground-service health and initial-state endpoints.

The API does not yet receive live telemetry or control the simulator.

## Requirements

- Python 3.11 or newer.
- Instructions below use Windows PowerShell.

The declared Python minimum is not a guarantee that every supported
Python version has been tested.

## Setup

Open a terminal in the project root.

Create a virtual environment:

```powershell
py -m venv .venv
```

Install the project and development dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Editable installation means changes to source files take effect
without reinstalling the project.

## Run the simulator

Default run: 20 updates with approximately one real second
between updates.

```powershell
.\.venv\Scripts\python.exe -m orbitalops.cli
```

Run 60 simulated seconds without a display delay:

```powershell
.\.venv\Scripts\python.exe -m orbitalops.cli --steps 60 --delay 0
```

Show command-line help:

```powershell
.\.venv\Scripts\python.exe -m orbitalops.cli --help
```

Options:

- `--steps`: non-negative number of one-second updates.
- `--delay`: finite, non-negative real-time delay between updates.

The delay changes display pacing, not simulated time.

## CSV recording

Run the CLI from the project root to save telemetry to:

`runs/telemetry.csv`

The output path is relative to the working directory.

Columns:

- elapsed_seconds
- battery_percent
- temperature_c
- mode

The initial state is always recorded. A run with 20 updates produces
21 data records plus one header row.

Each run replaces the previous recording.
Generated recordings are excluded from Git.

## Run the ground-service API

```powershell
.\.venv\Scripts\python.exe -m uvicorn orbitalops.ground.api:app --reload --host 127.0.0.1 --port 8000
```

Interactive documentation:

http://127.0.0.1:8000/docs

Endpoints:

- `GET /health`: confirms that the web service responds.
- `GET /spacecraft/initial-state`: returns a static initial state.

A successful health response does not establish simulator connectivity
or telemetry freshness.

The server command is for local development, not production deployment.

## Test

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

At this milestone, 63 test cases pass in the author's local environment.

Coverage includes simulation rules, state validation, CSV content,
command-line parsing, and basic API responses. This does not mean
100% code coverage.

A TestClient dependency deprecation warning is currently under review.

## Simulation rules

| Setting | Value |
|---|---|
| Initial battery | 100% |
| Initial temperature | 20°C |
| LOW_POWER threshold | Battery at or below 95% |
| NORMAL drain | 0.5 percentage points/second |
| LOW_POWER drain | 0.1 percentage points/second |
| Temperature rise | 0.2°C/second |

The current mode controls consumption during an interval.
The updated battery determines the mode for the next interval.

## Project structure

- `src/orbitalops/simulation/`: spacecraft state and simulation rules.
- `src/orbitalops/telemetry/`: CSV writing.
- `src/orbitalops/ground/`: ground-service API.
- `src/orbitalops/cli.py`: command-line execution.
- `tests/`: automated tests.
- `pyproject.toml`: package metadata, dependencies, and tool configuration.

## Dependencies

`pyproject.toml` is the maintained declaration of direct dependencies.

`requirements-dev.txt` is a historical environment snapshot from before
the package restructure. It is not a portable lockfile and is not the
current setup entry point.

## Known limitations

- Fictional rates and thresholds; not a physical spacecraft model.
- No charging, orbital dynamics, or thermal balance.
- Empty battery does not cause a simulated shutdown.
- Mode depends only on battery level.
- No live telemetry ingestion, dashboard, or command authentication.
- CSV recording is not crash-proof logging.
- Dependency versions are not yet locked for reproducible resolution.
- Passing tests do not establish flight readiness or certification.

## Recorded telemetry API

`GET /recordings/latest` reads `runs/telemetry.csv` relative to
the server's working directory.

The response identifies the data as recorded, not live, and includes
the record count and validated spacecraft states.

Responses:
- 200: valid recording.
- 404: recording is missing.
- 500: recording is invalid or cannot be read.

## Recording publication

The simulator writes each run to a temporary file before replacing
the previous recording.

The previous completed recording remains available while a new run
is being written. If writing fails, the previous recording is preserved.

This does not guarantee durability after power loss.
Concurrent simulator runs are not yet coordinated.

## Frontend dashboard

The frontend uses React, TypeScript, and Vite.

From the frontend directory:

```powershell
npm ci --include=optional
npm run dev
```

Start the Python API separately from the project root.

Open:

http://127.0.0.1:5173

The dashboard displays recorded telemetry, not live spacecraft status.
Its development server proxies `/api` requests to FastAPI.

Build the frontend:

```powershell
npm run build
```

A matching Windows x64 TypeScript compiler package is currently
declared explicitly as an optional dependency to address an
installation issue on the development machine.

## Frontend tests

From the frontend directory:

```powershell
npm test
```

Watch mode:

```powershell
npm run test:watch
```

The frontend currently has five component tests covering:
- Loading feedback.
- Display of recorded telemetry.
- Missing recordings.
- Unexpected response formats.
- Recovery after a failed request.

Tests use jsdom and mock network requests. They do not verify the
real FastAPI connection, Vite proxy, or rendering in an actual browser.

## Recorded telemetry charts

The dashboard displays battery and temperature history against
simulated time.

Charts:
- Use SVG without an additional charting library.
- Support single-state recordings.
- Include accessible descriptions.
- Automatically scale their vertical axes.
- Do not indicate safe operating ranges.

The frontend currently has eight component tests.
These tests do not replace real-browser or end-to-end testing.

## Mode-transition timeline

The dashboard reconstructs mode transitions by comparing adjacent
recorded states.

Each transition is labelled with the timestamp of the new state.
The initial mode is not treated as a transition.

This is not an independently recorded flight-computer event log.

The frontend currently has 12 tests.

## API response contracts

Successful API responses use explicit Pydantic models.

The models define field types, numeric bounds, recognised modes,
and the recorded-data label. Recording responses also require the
record count to match the number of states.

Simulation-state and CSV validation remain separate from API
response validation.

Current test counts:
- Python: 79
- Frontend: 12

## Local verification

After installing Python and frontend dependencies, run from the
project root:

```powershell
.\scripts\verify.ps1
```

The script checks Python dependency consistency, runs both test
suites, and builds the frontend. It stops if a check fails.

It does not replace real-browser or end-to-end testing.

## Public demo mode

The dashboard supports two explicit data-source modes:

- `api`: requests recorded telemetry from FastAPI.
- `demo`: requests a bundled sample recording.

An unset mode defaults to `api`. There is no automatic fallback.

For local demo mode, create `frontend/.env.local`:

```dotenv
VITE_DATA_SOURCE=demo
```

Restart the development server after changing this setting.
Production changes require a rebuild.

The public demo is not connected to a running simulator.
Its sample data is fictional and is committed at:

`frontend/public/demo/recording.json`

To regenerate the sample from a validated local CSV:

```powershell
.\.venv\Scripts\python.exe scripts/export_demo.py
```

The frontend currently has 18 tests.