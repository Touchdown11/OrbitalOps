import csv
from io import StringIO

import pytest

from src.orbitalops.simulation.spacecraft import (
    SpacecraftState,
    advance_simulation,
    select_mode,
)
from src.orbitalops.telemetry.csv_writer import (
    write_telemetry_header,
    write_telemetry_row,
)


def test_header_contains_expected_columns():
    stream = StringIO(newline="")

    write_telemetry_header(stream)

    stream.seek(0)
    rows = list(csv.reader(stream))

    assert rows == [
        [
            "elapsed_seconds",
            "battery_percent",
            "temperature_c",
            "mode",
        ]
    ]


def test_single_state_is_recorded():
    state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=100.0,
        temperature_c=20.0,
        mode="NORMAL",
    )

    stream = StringIO(newline="")
    write_telemetry_header(stream)
    write_telemetry_row(stream, state)

    stream.seek(0)
    rows = list(csv.DictReader(stream))

    assert len(rows) == 1

    row = rows[0]

    assert int(row["elapsed_seconds"]) == 0
    assert float(row["battery_percent"]) == pytest.approx(100.0)
    assert float(row["temperature_c"]) == pytest.approx(20.0)
    assert row["mode"] == "NORMAL"


def test_twenty_second_recording_contains_all_states():
    state = SpacecraftState(
        elapsed_seconds=0,
        battery_percent=100.0,
        temperature_c=20.0,
        mode=select_mode(100.0),
    )

    stream = StringIO(newline="")
    write_telemetry_header(stream)
    write_telemetry_row(stream, state)

    for _ in range(20):
        state = advance_simulation(state)
        write_telemetry_row(stream, state)

    stream.seek(0)
    rows = list(csv.DictReader(stream))

    assert len(rows) == 21

    assert [int(row["elapsed_seconds"]) for row in rows] == list(
        range(21)
    )

    assert rows[9]["mode"] == "NORMAL"
    assert rows[10]["mode"] == "LOW_POWER"

    final_row = rows[-1]

    assert float(final_row["battery_percent"]) == pytest.approx(94.0)
    assert float(final_row["temperature_c"]) == pytest.approx(24.0)
    assert final_row["mode"] == "LOW_POWER"