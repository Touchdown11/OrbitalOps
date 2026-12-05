import time

from spacecraft import (
    SpacecraftState,
    advance_simulation,
    select_mode,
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

    print("OrbitalOps — Satellite Mission Simulator")
    print(f"Spacecraft: {spacecraft_name}")
    print("Demo only — not connected to real spacecraft")
    print("-" * 70)

    display_telemetry(state)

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

    print("-" * 70)
    print("Simulation complete.")


if __name__ == "__main__":
    main()