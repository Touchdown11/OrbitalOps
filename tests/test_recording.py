import pytest

from src.orbitalops.telemetry.recording import completed_recording


def test_completed_recording_replaces_previous_file(tmp_path):
    destination = tmp_path / "telemetry.csv"
    destination.write_text("previous recording", encoding="utf-8")

    with completed_recording(destination) as stream:
        stream.write("completed recording")

        # The old recording remains visible while writing.
        assert destination.read_text(
            encoding="utf-8"
        ) == "previous recording"

    assert destination.read_text(
        encoding="utf-8"
    ) == "completed recording"

    assert list(tmp_path.glob(".telemetry-*.tmp")) == []


def test_failed_recording_preserves_previous_file(tmp_path):
    destination = tmp_path / "telemetry.csv"
    destination.write_text("previous recording", encoding="utf-8")

    with pytest.raises(RuntimeError, match="Simulated failure"):
        with completed_recording(destination) as stream:
            stream.write("incomplete recording")
            raise RuntimeError("Simulated failure")

    assert destination.read_text(
        encoding="utf-8"
    ) == "previous recording"

    assert list(tmp_path.glob(".telemetry-*.tmp")) == []


def test_first_recording_is_not_visible_until_complete(tmp_path):
    destination = tmp_path / "runs" / "telemetry.csv"

    with completed_recording(destination) as stream:
        stream.write("first completed recording")

        assert not destination.exists()

    assert destination.read_text(
        encoding="utf-8"
    ) == "first completed recording"