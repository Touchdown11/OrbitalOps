from dataclasses import dataclass
import math


# Fictional simulation settings.
LOW_POWER_THRESHOLD_PERCENT = 95.0

NORMAL_DRAIN_PER_SECOND = 0.5
LOW_POWER_DRAIN_PER_SECOND = 0.1

TEMPERATURE_RISE_PER_SECOND = 0.2

def validate_battery_percent(battery_percent):
    """Reject unsupported types and invalid battery measurements."""
    if type(battery_percent) not in (int, float):
        raise TypeError(
            "Battery percent must be an int or float, not a boolean"
            " or another type"
        )

    if not 0.0 <= battery_percent <= 100.0:
        raise ValueError(
            "Battery percent must be finite and between 0 and 100"
        )

    if not math.isfinite(battery_percent):
        raise ValueError(
            "Battery percent must be finite and between 0 and 100"
        )


@dataclass(frozen=True)
class SpacecraftState:
    elapsed_seconds: int
    battery_percent: float
    temperature_c: float
    mode: str

    def __post_init__(self):
        validate_battery_percent(self.battery_percent)

        # Time must be a whole number of simulated seconds.
        if type(self.elapsed_seconds) is not int:
            raise TypeError(
                "Elapsed seconds must be an integer"
            )

        if self.elapsed_seconds < 0:
            raise ValueError(
                "Elapsed seconds must be non-negative"
            )

        # Temperature must be numeric and finite.
        if type(self.temperature_c) not in (int, float):
            raise TypeError(
                "Temperature must be an int or float"
            )

        if not math.isfinite(self.temperature_c):
            raise ValueError(
                "Temperature must be finite"
            )

        if self.temperature_c < -273.15:
            raise ValueError(
                "Temperature cannot be below absolute zero"
            )

        # Mode must be recognised and consistent with the battery.
        if type(self.mode) is not str:
            raise TypeError(
                "Mode must be a string"
            )

        if self.mode not in ("NORMAL", "LOW_POWER"):
            raise ValueError(
                f"Unknown spacecraft mode: {self.mode}"
            )

        expected_mode = select_mode(self.battery_percent)

        if self.mode != expected_mode:
            raise ValueError(
                f"Mode {self.mode} is inconsistent with "
                f"battery {self.battery_percent}; "
                f"expected {expected_mode}"
            )


def select_mode(battery_percent):
    """Choose an operating mode from a valid battery level."""
    validate_battery_percent(battery_percent)

    if battery_percent <= LOW_POWER_THRESHOLD_PERCENT:
        return "LOW_POWER"

    return "NORMAL"


def get_battery_drain_rate(mode):
    """Return the battery drain rate for a recognised mode."""
    if mode == "NORMAL":
        return NORMAL_DRAIN_PER_SECOND

    if mode == "LOW_POWER":
        return LOW_POWER_DRAIN_PER_SECOND

    raise ValueError(f"Unknown spacecraft mode: {mode}")


def advance_simulation(state):
    """Return a new state after one simulated second."""
    time_step_seconds = 1

    drain_rate = get_battery_drain_rate(state.mode)

    next_battery_percent = max(
        0.0,
        state.battery_percent - drain_rate * time_step_seconds,
    )

    next_temperature_c = (
        state.temperature_c
        + TEMPERATURE_RISE_PER_SECOND * time_step_seconds
    )

    return SpacecraftState(
        elapsed_seconds=state.elapsed_seconds + time_step_seconds,
        battery_percent=next_battery_percent,
        temperature_c=next_temperature_c,
        mode=select_mode(next_battery_percent),
    )