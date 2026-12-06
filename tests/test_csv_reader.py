import pytest

from orbitalops.telemetry.csv_reader import read_telemetry


HEADER = (
    "elapsed_seconds,battery_percent,temperature_c,mode\n"
)


def test_reads_valid_recording(tmp_path):
    path = tmp_path / "telemetry.csv"

    path.write_text(
        HEADER
        + "0,100.0,20.0,NORMAL\n"
        + "1,99.5,20.2,NORMAL\n",
        encoding="utf-8",
    )

    states = read_telemetry(path)

    assert len(states) == 2
    assert states[0].elapsed_seconds == 0
    assert states[1].elapsed_seconds == 1
    assert states[1].battery_percent == pytest.approx(99.5)
    assert states[1].temperature_c == pytest.approx(20.2)
    assert states[1].mode == "NORMAL"


def test_rejects_unexpected_columns(tmp_path):
    path = tmp_path / "telemetry.csv"

    path.write_text(
        "time,battery\n0,100\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Unexpected telemetry columns"):
        read_telemetry(path)


def test_rejects_invalid_battery(tmp_path):
    path = tmp_path / "telemetry.csv"

    path.write_text(
        HEADER + "0,150.0,20.0,NORMAL\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid telemetry record 1"):
        read_telemetry(path)


def test_rejects_header_only_recording(tmp_path):
    path = tmp_path / "telemetry.csv"
    path.write_text(HEADER, encoding="utf-8")

    with pytest.raises(ValueError, match="no telemetry records"):
        read_telemetry(path)


def test_rejects_timestamp_gap(tmp_path):
    path = tmp_path / "telemetry.csv"

    path.write_text(
        HEADER
        + "0,100.0,20.0,NORMAL\n"
        + "2,99.0,20.4,NORMAL\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Expected timestamp 1"):
        read_telemetry(path)


def test_missing_file_raises_file_not_found(tmp_path):
    path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        read_telemetry(path)