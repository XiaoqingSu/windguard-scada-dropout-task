"""Run the reference diagnosis against the local slice, without MCP."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "solution"))

import solve  # noqa: E402


def local_history() -> list[dict]:
    return json.loads((ROOT / "environment" / "seed" / "data" / "iot_records.json").read_text(encoding="utf-8"))


def main() -> None:
    rows = local_history()
    runs = solve.missing_temp_runs(rows)
    start, end, affected = max(runs, key=lambda item: (item[1] - item[0], item[0]))
    answer = {
        "asset_id": solve.ASSET,
        "alarm_window": {"start": solve.START, "end": solve.END},
        "telemetry_assessment": {
            "integrity_status": "degraded",
            "affected_sensors": affected,
            "anomaly_interval": {
                "start": start.strftime("%Y-%m-%dT%H:%M:%S"),
                "end": end.strftime("%Y-%m-%dT%H:%M:%S"),
            },
            "detected_anomalies": ["missing_values"],
        },
        "diagnostic_checks": {
            "load_temperature_correlation": solve.check_load_corr(rows, start, end),
            "ambient_lower_bound": solve.check_lower_bound(rows),
            "thermal_rate_of_change": solve.check_rate(rows),
            "signal_freeze_flatline": solve.check_flatline(rows),
            "adjacent_sensor_agreement": solve.check_adjacent(rows, start, end),
        },
        "primary_diagnosis": "telemetry_or_sensor_anomaly",
        "mechanical_overheat_confidence": "low",
        "next_action": "inspect_scada_and_sensor",
    }
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "authoring" / "reference_answer.json"
    out.write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
