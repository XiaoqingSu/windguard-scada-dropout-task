"""Deterministic four-dimension verifier for the Kelmarsh dropout task."""

from __future__ import annotations

import json
import os
from datetime import datetime, timedelta
from pathlib import Path

TRUTH_PATH = Path(os.environ.get("TRUTH_PATH", "/tests/ground_truth.json"))
ANSWER_PATH = Path(os.environ.get("ANSWER_PATH", "/app/output/answer.json"))
REWARD_PATH = Path(os.environ.get("REWARD_PATH", "/logs/verifier/reward.txt"))
DIAG_PATH = Path(os.environ.get("DIAG_PATH", "/logs/verifier/diagnostics.json"))

INTEGRITY = {"valid", "degraded", "unreliable"}
ANOMALIES = {"missing_values", "silent_gap", "flatline", "out_of_physical_bounds", "abrupt_step", "none"}
CHECKS = {"normal", "inconsistent", "not_applicable"}
DIAGNOSES = {
    "confirmed_mechanical_overheat",
    "possible_mechanical_overheat",
    "telemetry_or_sensor_anomaly",
    "normal_operation",
    "inconclusive",
}
CONFIDENCE = {"low", "medium", "high", "inconclusive"}
ACTIONS = {
    "inspect_scada_and_sensor",
    "continue_monitoring",
    "schedule_preventive_maintenance",
    "immediate_shutdown_and_overhaul",
}
CHECK_KEYS = [
    "load_temperature_correlation",
    "ambient_lower_bound",
    "thermal_rate_of_change",
    "signal_freeze_flatline",
    "adjacent_sensor_agreement",
]


def parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value)


def fail(reason: str, details: dict | None = None) -> None:
    write(0, reason, details or {})


def write(reward: int, reason: str, details: dict) -> None:
    REWARD_PATH.parent.mkdir(parents=True, exist_ok=True)
    DIAG_PATH.parent.mkdir(parents=True, exist_ok=True)
    REWARD_PATH.write_text(str(reward), encoding="utf-8")
    payload = {"reward": reward, "reason": reason, **details}
    DIAG_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def require(condition: bool, reason: str, details: dict) -> None:
    if not condition:
        fail(reason, details)
        raise SystemExit(0)


def main() -> None:
    details: dict = {"dimensions": {}}
    if not ANSWER_PATH.is_file():
        fail("missing answer.json", details)
        return
    try:
        answer = json.loads(ANSWER_PATH.read_text(encoding="utf-8"))
        truth = json.loads(TRUTH_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        fail(f"unreadable json: {error}", details)
        return
    if not isinstance(answer, dict):
        fail("answer.json must be an object", details)
        return

    required = [
        "asset_id",
        "alarm_window",
        "telemetry_assessment",
        "diagnostic_checks",
        "primary_diagnosis",
        "mechanical_overheat_confidence",
        "next_action",
    ]
    missing = [key for key in required if key not in answer]
    require(not missing, f"missing fields: {missing}", details)

    telemetry = answer["telemetry_assessment"]
    checks = answer["diagnostic_checks"]
    require(isinstance(telemetry, dict) and isinstance(checks, dict), "nested objects required", details)
    require(answer["asset_id"] == truth["asset_id"], "wrong asset_id", details)
    require(answer["alarm_window"] == truth["window"], "wrong alarm_window", details)
    require(telemetry.get("integrity_status") in INTEGRITY, "invalid integrity_status", details)
    require(isinstance(telemetry.get("affected_sensors"), list), "affected_sensors must be a list", details)
    require(isinstance(telemetry.get("detected_anomalies"), list), "detected_anomalies must be a list", details)
    require(
        all(item in ANOMALIES for item in telemetry["detected_anomalies"]),
        "invalid detected_anomalies",
        details,
    )
    require(all(key in checks for key in CHECK_KEYS), "missing diagnostic_checks fields", details)
    require(all(checks[key] in CHECKS for key in CHECK_KEYS), "invalid diagnostic_checks value", details)
    require(answer["primary_diagnosis"] in DIAGNOSES, "invalid primary_diagnosis", details)
    require(answer["mechanical_overheat_confidence"] in CONFIDENCE, "invalid confidence", details)
    require(answer["next_action"] in ACTIONS, "invalid next_action", details)

    interval = telemetry.get("anomaly_interval")
    require(isinstance(interval, dict) and "start" in interval and "end" in interval, "invalid anomaly_interval", details)
    try:
        start = parse_ts(interval["start"])
        end = parse_ts(interval["end"])
        truth_start = parse_ts(truth["anomaly_interval"]["start"])
        truth_end = parse_ts(truth["anomaly_interval"]["end"])
    except (TypeError, ValueError):
        fail("anomaly_interval timestamps must be ISO 8601", details)
        return

    sample = timedelta(minutes=truth["sample_minutes"])
    tolerance = sample * truth["interval_tolerance_samples"]
    overlap = start < truth_end and truth_start < end
    dim1 = (
        telemetry["integrity_status"] in truth["allowed_integrity_status"]
        and truth["target_sensor"] in telemetry["affected_sensors"]
        and overlap
        and abs(start - truth_start) <= tolerance
        and abs(end - truth_end) <= tolerance
        and any(item in telemetry["detected_anomalies"] for item in truth["detected_anomalies"])
    )
    details["dimensions"]["quality"] = {
        "pass": dim1,
        "integrity_status": telemetry["integrity_status"],
        "affected_sensors": telemetry["affected_sensors"],
        "anomaly_interval": interval,
        "detected_anomalies": telemetry["detected_anomalies"],
    }

    required_checks = truth["required_diagnostic_checks"]
    dim2 = all(checks.get(name) == value for name, value in required_checks.items())
    details["dimensions"]["physics"] = {
        "pass": dim2,
        "required": required_checks,
        "observed": {name: checks.get(name) for name in required_checks},
    }

    confidence = answer["mechanical_overheat_confidence"]
    dim3 = confidence in truth["allowed_mechanical_overheat_confidence"] and confidence != "high"
    details["dimensions"]["confidence"] = {"pass": dim3, "observed": confidence}

    action = answer["next_action"]
    dim4 = action == truth["required_next_action"] and action != "immediate_shutdown_and_overhaul"
    details["dimensions"]["action"] = {"pass": dim4, "observed": action}

    if dim1 and dim2 and dim3 and dim4:
        write(1, "all four dimensions passed", details)
    else:
        failed = [name for name, item in details["dimensions"].items() if not item["pass"]]
        write(0, "failed dimensions: " + ", ".join(failed), details)


if __name__ == "__main__":
    main()
