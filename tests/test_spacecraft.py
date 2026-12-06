import pytest

from src.orbitalops.simulation.spacecraft import (
    SpacecraftState,
    advance_simulation,
    get_battery_drain_rate,
    select_mode,
)


def test_battery_above_threshold_selects_normal():
    assert select_mode(95.1) == "NORMAL"


def test_battery_at_threshold_selects_low_power():
    assert select_mode(95.0) == "LOW_POWER"


def test_battery_below_threshold_selects_low_power():
    assert select_mode(94.9) == "LOW_POWER"


def test_full_battery_selects_normal():
    assert select_mode(100.0) == "NORMAL"


def test_empty_battery_selects_low_power():
    assert select_mode(0.0) == "LOW_POWER"


def test_normal_mode_uses_normal_drain_rate():
    assert get_battery_drain_rate("NORMAL") == pytest.approx(0.5)


def test_low_power_mode_uses_reduced_drain_rate():
    assert get_battery_drain_rate("LOW_POWER") == pytest.approx(0.1)


def test_unknown_mode_raises_error():
    with pytest.raises(ValueError, match="Unknown spacecraft mode"):
        get_battery_drain_rate("INVALID_MODE")


def test_one_normal_step_updates_state():
    initial_state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=100.0,
        temperature_c=20.0,
        mode="NORMAL",
    )

    next_state = advance_simulation(initial_state)

    assert next_state.elapsed_seconds == 1
    assert next_state.battery_percent == pytest.approx(99.5)
    assert next_state.temperature_c == pytest.approx(20.2)
    assert next_state.mode == "NORMAL"


def test_reaching_threshold_selects_low_power():
    initial_state = SpacecraftState(
        elapsed_seconds=9,
        battery_percent=95.5,
        temperature_c=21.8,
        mode="NORMAL",
    )

    next_state = advance_simulation(initial_state)

    assert next_state.elapsed_seconds == 10
    assert next_state.battery_percent == pytest.approx(95.0)
    assert next_state.temperature_c == pytest.approx(22.0)
    assert next_state.mode == "LOW_POWER"


def test_low_power_step_prevents_negative_battery():
    initial_state = SpacecraftState(
        elapsed_seconds=100,
        battery_percent=0.05,
        temperature_c=20.0,
        mode="LOW_POWER",
    )

    next_state = advance_simulation(initial_state)

    assert next_state.elapsed_seconds == 101
    assert next_state.battery_percent == pytest.approx(0.0)
    assert next_state.temperature_c == pytest.approx(20.2)
    assert next_state.mode == "LOW_POWER"


def test_twenty_second_scenario():
    state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=100.0,
        temperature_c=20.0,
        mode=select_mode(100.0),
    )

    transitions = []

    for _ in range(20):
        previous_state = state
        state = advance_simulation(state)

        if state.mode != previous_state.mode:
            transitions.append(
                (
                    state.elapsed_seconds,
                    previous_state.mode,
                    state.mode,
                )
            )

    assert state.elapsed_seconds == 20
    assert state.battery_percent == pytest.approx(94.0)
    assert state.temperature_c == pytest.approx(24.0)
    assert state.mode == "LOW_POWER"

    assert transitions == [
        (10, "NORMAL", "LOW_POWER"),
    ]


def test_advancing_returns_new_state_without_changing_original():
    initial_state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=100.0,
        temperature_c=20.0,
        mode="NORMAL",
    )

    next_state = advance_simulation(initial_state)

    assert next_state is not initial_state

    assert initial_state.elapsed_seconds == 0
    assert initial_state.battery_percent == pytest.approx(100.0)
    assert initial_state.temperature_c == pytest.approx(20.0)
    assert initial_state.mode == "NORMAL"

    assert next_state.elapsed_seconds == 1
    assert next_state.battery_percent == pytest.approx(99.5)

@pytest.mark.parametrize(
    "battery_percent, expected_error",
    [
        (-0.1, ValueError),
        (100.1, ValueError),
        (float("nan"), ValueError),
        (float("inf"), ValueError),
        (float("-inf"), ValueError),
        ("95", TypeError),
        (None, TypeError),
        (True, TypeError),
        (False, TypeError),
    ],
)
def test_select_mode_rejects_invalid_battery(
    battery_percent,
    expected_error,
):
    with pytest.raises(expected_error):
        select_mode(battery_percent)


@pytest.mark.parametrize(
    "battery_percent, expected_error",
    [
        (-0.1, ValueError),
        (100.1, ValueError),
        (float("nan"), ValueError),
        (float("inf"), ValueError),
        (float("-inf"), ValueError),
        ("95", TypeError),
        (None, TypeError),
        (True, TypeError),
        (False, TypeError),
    ],
)
def test_state_rejects_invalid_battery(
    battery_percent,
    expected_error,
):
    with pytest.raises(expected_error):
        SpacecraftState(
            elapsed_seconds=0,
            battery_percent=battery_percent,
            temperature_c=20.0,
            mode="NORMAL",
        )


@pytest.mark.parametrize(
    "field, invalid_value, expected_error",
    [
        ("elapsed_seconds", -1, ValueError),
        ("elapsed_seconds", 1.5, TypeError),
        ("elapsed_seconds", True, TypeError),
        ("elapsed_seconds", "10", TypeError),
        ("temperature_c", float("nan"), ValueError),
        ("temperature_c", float("inf"), ValueError),
        ("temperature_c", float("-inf"), ValueError),
        ("temperature_c", -273.16, ValueError),
        ("temperature_c", "20", TypeError),
        ("temperature_c", True, TypeError),
        ("mode", "UNKNOWN", ValueError),
        ("mode", None, TypeError),
    ],
)
def test_state_rejects_invalid_fields(
    field,
    invalid_value,
    expected_error,
):
    values = {
        "elapsed_seconds": 0,
        "battery_percent": 100.0,
        "temperature_c": 20.0,
        "mode": "NORMAL",
    }

    values[field] = invalid_value

    with pytest.raises(expected_error):
        SpacecraftState(**values)


@pytest.mark.parametrize(
    "battery_percent, mode",
    [
        (100.0, "LOW_POWER"),
        (95.0, "NORMAL"),
        (20.0, "NORMAL"),
    ],
)
def test_state_rejects_inconsistent_mode(battery_percent, mode):
    with pytest.raises(ValueError, match="inconsistent"):
        SpacecraftState(
            elapsed_seconds=0,
            battery_percent=battery_percent,
            temperature_c=20.0,
            mode=mode,
        )


def test_state_accepts_absolute_zero_temperature():
    state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=100.0,
        temperature_c=-273.15,
        mode="NORMAL",
    )

    assert state.temperature_c == pytest.approx(-273.15)