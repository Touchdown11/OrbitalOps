import json
from dataclasses import asdict
from pathlib import Path

from orbitalops.ground.schemas import RecordingResponse
from orbitalops.telemetry.csv_reader import read_telemetry


def main():
    project_root = Path(__file__).resolve().parent.parent

    source = project_root / "runs" / "telemetry.csv"
    destination = (
        project_root
        / "frontend"
        / "public"
        / "demo"
        / "recording.json"
    )

    states = read_telemetry(source)

    recording = RecordingResponse.model_validate(
        {
            "source": "recorded_csv",
            "is_live": False,
            "record_count": len(states),
            "states": [asdict(state) for state in states],
        }
    )

    # Complete validation and JSON conversion before writing the file.
    content = json.dumps(
        recording.model_dump(mode="json"),
        indent=2,
        allow_nan=False,
    )

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content + "\n", encoding="utf-8")

    print(f"Exported {recording.record_count} records.")
    print(f"Demo file: {destination}")


if __name__ == "__main__":
    main()