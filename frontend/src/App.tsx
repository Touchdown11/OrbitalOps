import { useEffect, useState } from "react";
import "./App.css";
import TelemetryChart from "./components/TelemetryChart";
import { findModeTransitions } from "./recordingEvents";
import { dataSourceMode, recordingUrl } from "./dataSource";

type SpacecraftState = {
  elapsed_seconds: number;
  battery_percent: number;
  temperature_c: number;
  mode: "NORMAL" | "LOW_POWER";
};

type Recording = {
  source: "recorded_csv";
  is_live: false;
  record_count: number;
  states: SpacecraftState[];
};

function isSpacecraftState(value: unknown): value is SpacecraftState {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const state = value as Record<string, unknown>;

  return (
    typeof state.elapsed_seconds === "number" &&
    Number.isInteger(state.elapsed_seconds) &&
    state.elapsed_seconds >= 0 &&
    typeof state.battery_percent === "number" &&
    Number.isFinite(state.battery_percent) &&
    state.battery_percent >= 0 &&
    state.battery_percent <= 100 &&
    typeof state.temperature_c === "number" &&
    Number.isFinite(state.temperature_c) &&
    state.temperature_c >= -273.15 &&
    (state.mode === "NORMAL" || state.mode === "LOW_POWER")
  );
}

function isRecording(value: unknown): value is Recording {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const recording = value as Record<string, unknown>;
  const states = recording.states;

  return (
    recording.source === "recorded_csv" &&
    recording.is_live === false &&
    typeof recording.record_count === "number" &&
    Array.isArray(states) &&
    states.length > 0 &&
    recording.record_count === states.length &&
    states.every(isSpacecraftState)
  );
}

function App() {
  const [recording, setRecording] = useState<Recording | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [requestNumber, setRequestNumber] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function loadRecording() {
      setLoading(true);
      setError(null);

      // Do not leave old values visible as if refresh had succeeded.
      setRecording(null);

      try {
        const response = await fetch(recordingUrl,  {
          signal: controller.signal,
          cache: "no-store",
        });

        if (!response.ok) {
          if (response.status === 404) {
            throw new Error(
              dataSourceMode === "demo"
                ? "The bundled demo recording is missing."
                : "No recording is available. Run the simulator first.",
            );
          }

          throw new Error(
            `The recording could not be loaded (HTTP ${response.status}).`,
          );
        }

        const data: unknown = await response.json();

        if (!isRecording(data)) {
          throw new Error("The API returned an unexpected recording format.");
        }

        if (!controller.signal.aborted) {
          setRecording(data);
        }
      } catch (caught) {
        if (!controller.signal.aborted) {
          setError(
            caught instanceof Error
              ? caught.message
              : "An unexpected error occurred.",
          );
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    void loadRecording();

    return () => controller.abort();
  }, [requestNumber]);

  const finalState = recording
    ? recording.states[recording.states.length - 1]
    : undefined;

  const transitions = recording
  ? findModeTransitions(recording.states)
  : [];

  return (
    <main className="dashboard">
      <header className="page-header">
        <div>
          <p className="eyebrow">ORBITALOPS / GROUND SYSTEMS</p>
          <h1>Mission overview</h1>
          <p className="subtitle">
            ORBITAL-01 · Educational spacecraft simulator
          </p>
        </div>

        <button
          type="button"
          disabled={loading}
          onClick={() => setRequestNumber((value) => value + 1)}
        >
          {loading ? "Loading…" : "Refresh recording"}
        </button>
      </header>

      <section className="notice" aria-label="Data source">
        <strong>
          {dataSourceMode === "demo"
            ? "BUNDLED DEMO RECORDING — NOT LIVE"
            : "RECORDED DATA — NOT LIVE"}
        </strong>

        <p>
          {dataSourceMode === "demo"
            ? "Portfolio demonstration using a bundled sample recording. " +
              "This page is not connected to a running simulator."
            : "Showing a completed CSV recording. This page does not indicate " +
              "current spacecraft connectivity or telemetry freshness."}
        </p>
      </section>

      {loading && (
        <p className="status-message" role="status">
          Loading recorded telemetry…
        </p>
      )}

      {error && (
        <section className="error-message" role="alert">
          <h2>Recording unavailable</h2>
          <p>{error}</p>
          <p>
            {dataSourceMode === "demo"
              ? "Check that the deployed site includes the demo recording, then refresh."
              : "Check that the Python API is running, then try refreshing."}
          </p>
        </section>
      )}

      {recording && finalState && (
        <>
          <section className="summary" aria-label="Recording summary">
            <span>
              Records <strong>{recording.record_count}</strong>
            </span>
            <span>
              Final simulated time{" "}
              <strong>T+{finalState.elapsed_seconds}s</strong>
            </span>
            <span>
              Source{" "}
              <strong>
                {dataSourceMode === "demo"
                  ? "Bundled sample"
                  : "CSV recording via API"}
              </strong>
            </span>
          </section>

          <section className="metrics" aria-label="Final recorded state">
            <article className="metric-card">
              <h2>Battery</h2>
              <p className="metric-value">
                {finalState.battery_percent.toFixed(1)}
                <span>%</span>
              </p>
              <progress
                max={100}
                value={finalState.battery_percent}
                aria-label="Final recorded battery percentage"
              />
              <p className="metric-note">Final recorded charge</p>
            </article>

            <article className="metric-card">
              <h2>Temperature</h2>
              <p className="metric-value">
                {finalState.temperature_c.toFixed(1)}
                <span>°C</span>
              </p>
              <p className="metric-note">
                Simulated reading—not a safety assessment
              </p>
            </article>

            <article className="metric-card">
              <h2>Operating mode</h2>
              <p className="mode-value">{finalState.mode}</p>
              <p className="metric-note">Final recorded operating mode</p>
            </article>
          </section>
          
          <section className="chart-layout" aria-label="Recorded telemetry history">
            <TelemetryChart
              title="Battery history"
              unit="%"
              samples={recording.states.map((state) => ({
                time: state.elapsed_seconds,
                value: state.battery_percent,
              }))}
            />

            <TelemetryChart
              title="Temperature history"
              unit="°C"
              samples={recording.states.map((state) => ({
                time: state.elapsed_seconds,
                value: state.temperature_c,
              }))}
            />
          </section>

          <section className="event-panel" aria-label="Recorded mode transitions">
            <h2>Mode transitions</h2>

            <p className="metric-note">
              Reconstructed from changes between recorded states—not a separate
              flight-computer event log.
            </p>

            {transitions.length === 0 ? (
              <p>No mode transitions in this recording.</p>
            ) : (
              <ol className="event-list">
                {transitions.map((transition, index) => (
                  <li key={`${transition.elapsedSeconds}-${index}`}>
                    <span className="event-time">
                      T+{transition.elapsedSeconds}s
                    </span>
                    <span>
                      {transition.previousMode} → {transition.nextMode}
                    </span>
                  </li>
                ))}
              </ol>
            )}
          </section>
        </>
      )}

      <footer>
        Software-only portfolio prototype · Not for real flight operations
      </footer>
    </main>
  );
}

export default App;