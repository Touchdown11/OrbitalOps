import csv
from pathlib import Path

from orbitalops.simulation.spacecraft import SpacecraftState
from orbitalops.telemetry.csv_writer import FIELD_NAMES


def read_telemetry(path):
    """Read and validate a complete OrbitalOps CSV recording."""
    states = []

    with Path(path).open(
        mode="r",
        newline="",
        encoding="utf-8",
    ) as stream:
        reader = csv.DictReader(stream)

        if reader.fieldnames != FIELD_NAMES:
            raise ValueError("Unexpected telemetry columns")

        for record_number, row in enumerate(reader, start=1):
            try:
                # DictReader uses None for missing or extra columns.
                if None in row or any(
                    value is None for value in row.values()
                ):
                    raise ValueError("Incorrect number of columns")

                state = SpacecraftState(
                    elapsed_seconds=int(row["elapsed_seconds"]),
                    battery_percent=float(row["battery_percent"]),
                    temperature_c=float(row["temperature_c"]),
                    mode=row["mode"],
                )

                expected_time = len(states)

                if state.elapsed_seconds != expected_time:
                    raise ValueError(
                        f"Expected timestamp {expected_time}, "
                        f"received {state.elapsed_seconds}"
                    )

            except (TypeError, ValueError) as error:
                raise ValueError(
                    f"Invalid telemetry record {record_number}: {error}"
                ) from error

            states.append(state)

    if not states:
        raise ValueError("Recording contains no telemetry records")

    return states