import argparse
import math
import time
from pathlib import Path
from orbitalops.telemetry.recording import completed_recording

from orbitalops.simulation.spacecraft import (
    SpacecraftState,
    advance_simulation,
    select_mode,
)
from orbitalops.telemetry.csv_writer import (
    write_telemetry_header,
    write_telemetry_row,
)


def non_negative_integer(text):
    """Parse a whole number that is zero or greater."""
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "must be a whole number"
        ) from None

    if value < 0:
        raise argparse.ArgumentTypeError(
            "must be zero or greater"
        )

    return value


def non_negative_delay(text):
    """Parse a finite delay that is zero or greater."""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "must be a number"
        ) from None

    if not math.isfinite(value) or value < 0:
        raise argparse.ArgumentTypeError(
            "must be finite and zero or greater"
        )

    return value


def parse_arguments(argv=None):
    parser = argparse.ArgumentParser(
        description="Run the OrbitalOps satellite simulator."
    )

    parser.add_argument(
        "--steps",
        type=non_negative_integer,
        default=20,
        help="number of one-second simulation updates (default: 20)",
    )

    parser.add_argument(
        "--delay",
        type=non_negative_delay,
        default=1.0,
        help="real seconds to wait between updates (default: 1)",
    )

    return parser.parse_args(argv)


def display_telemetry(state):
    print(
        f"T+{state.elapsed_seconds:03d}s | "
        f"Battery: {state.battery_percent:5.1f}% | "
        f"Temperature: {state.temperature_c:5.1f} C | "
        f"Mode: {state.mode}"
    )


def main():
    args = parse_arguments()

    spacecraft_name = "ORBITAL-01"
    initial_battery_percent = 100.0

    state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=initial_battery_percent,
        temperature_c=20.0,
        mode=select_mode(initial_battery_percent),
    )

    # Store generated files beside this script, in a runs folder.
    output_directory = Path.cwd() / "runs"
    output_directory.mkdir(parents=True, exist_ok=True)

    output_path = output_directory / "telemetry.csv"

    print("OrbitalOps — Satellite Mission Simulator")
    print(f"Spacecraft: {spacecraft_name}")
    print("Demo only — not connected to real spacecraft")
    print(f"Telemetry file: {output_path}")
    print("The completed run will replace the previous recording.")
    print("-" * 70)

    with completed_recording(output_path) as telemetry_file:
        write_telemetry_header(telemetry_file)

        display_telemetry(state)
        write_telemetry_row(telemetry_file, state)

        for _ in range(args.steps):
            time.sleep(args.delay)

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