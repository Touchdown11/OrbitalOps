import csv


FIELD_NAMES = [
    "elapsed_seconds",
    "battery_percent",
    "temperature_c",
    "mode",
]


def write_telemetry_header(stream):
    """Write column names to an open text stream."""
    writer = csv.writer(stream)
    writer.writerow(FIELD_NAMES)


def write_telemetry_row(stream, state):
    """Write one spacecraft state to an open text stream."""
    writer = csv.writer(stream)

    writer.writerow(
        [
            state.elapsed_seconds,
            state.battery_percent,
            state.temperature_c,
            state.mode,
        ]
    )