import time
from pathlib import Path

from spacecraft import (
    SpacecraftState,
    advance_simulation,
    select_mode,
)
from telemetry import (
    write_telemetry_header,
    write_telemetry_row,
)


def display_telemetry(state):
    print(
        f"T+{state.elapsed_seconds:03d}s | "
        f"Battery: {state.battery_percent:5.1f}% | "
        f"Temperature: {state.temperature_c:5.1f} C | "
        f"Mode: {state.mode}"
    )


def main():
    spacecraft_name = "ORBITAL-01"
    initial_battery_percent = 100.0

    state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=initial_battery_percent,
        temperature_c=20.0,
        mode=select_mode(initial_battery_percent),
    )

    number_of_steps = 20

    # Store generated files beside this script, in a runs folder.
    output_directory = Path(__file__).resolve().parent / "runs"
    output_directory.mkdir(parents=True, exist_ok=True)

    output_path = output_directory / "telemetry.csv"

    print("OrbitalOps — Satellite Mission Simulator")
    print(f"Spacecraft: {spacecraft_name}")
    print("Demo only — not connected to real spacecraft")
    print(f"Telemetry file: {output_path}")
    print("Note: each run replaces this telemetry file.")
    print("-" * 70)

    with output_path.open(
        mode="w",
        newline="",
        encoding="utf-8",
    ) as telemetry_file:
        write_telemetry_header(telemetry_file)

        display_telemetry(state)
        write_telemetry_row(telemetry_file, state)

        for _ in range(number_of_steps):
            time.sleep(1)

            previous_state = state
            state = advance_simulation(state)

            if state.mode != previous_state.mode:
                print(
                    f"EVENT at T+{state.elapsed_seconds:03d}s: "
                    f"{previous_state.mode} -> {state.mode}"
                )

            display_telemetry(state)
            write_telemetry_row(telemetry_file, state)

    print("-" * 70)
    print("Simulation complete.")
    print(f"Telemetry saved to: {output_path}")


if __name__ == "__main__":
    main()