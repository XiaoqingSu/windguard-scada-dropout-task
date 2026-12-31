"""Reference diagnosis using only the IoT MCP server."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path


SITE = "Kelmarsh"
ASSET = "Kelmarsh-1"
START = "2021-01-03T16:00:00"
END = "2021-01-04T04:00:00"
SAMPLE = timedelta(minutes=10)
TARGET = "Front bearing temperature (°C)"
AMBIENT = "Nacelle ambient temperature (°C)"
REAR = "Rear bearing temperature (°C)"
OIL = "Gear oil temperature (°C)"
POWER = "Power (kW)"
ROTOR = "Rotor speed (RPM)"
TEMPS = [AMBIENT, TARGET, REAR, OIL]
EPS = 3.0
DT_MAX = 9.293947394752935
FLAT_TOL = 0.1
FLAT_MINUTES = 510
OUTPUT = Path("/app/output/answer.json")


def parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value)


def history() -> list[dict]:
    from mcp_client import call

    rows: list[dict] = []
    cursor = None
    while True:
        query = {
            "site_name": SITE,
            "asset_id": ASSET,
            "start": START,
            "end": END,
            "limit": 1000,
        }
        if cursor:
            query["cursor"] = cursor
        page = call("iot", "history", **query)
        rows.extend(page["observations"])
        if not page.get("has_more"):
            return rows
        cursor = page["next_cursor"]


def running(row: dict) -> bool:
    power = row.get(POWER)
    rotor = row.get(ROTOR)
    return power is not None and rotor is not None and power > 0 and rotor > 0


def missing_temp_runs(rows: list[dict]) -> list[tuple[datetime, datetime, list[str]]]:
    runs = []
    start = None
    last = None
    sensors: set[str] = set()
    for row in rows:
        ts = parse_ts(row["timestamp"])
        missing = [name for name in TEMPS if row.get(name) is None]
        if missing and running(row):
            if start is None:
                start = ts
                sensors = set(missing)
            else:
                sensors.update(missing)
            last = ts
        elif start is not None and last is not None:
            runs.append((start, last + SAMPLE, sorted(sensors)))
            start = None
            last = None
            sensors = set()
    if start is not None and last is not None:
        runs.append((start, last + SAMPLE, sorted(sensors)))
    return runs


def continuous_running_lengths(rows: list[dict]) -> list[int]:
    lengths = []
    current = 0
    prev = None
    for row in rows:
        ts = parse_ts(row["timestamp"])
        if running(row) and (prev is None or ts - prev == SAMPLE):
            current += 1
        elif running(row):
            if current:
                lengths.append(current)
            current = 1
        else:
            if current:
                lengths.append(current)
            current = 0
        prev = ts
    if current:
        lengths.append(current)
    return lengths


def check_lower_bound(rows: list[dict]) -> str:
    run = 0
    prev = None
    saw = False
    for row in rows:
        ts = parse_ts(row["timestamp"])
        if running(row) and (prev is None or ts - prev == SAMPLE):
            run += 1
        elif running(row):
            run = 1
        else:
            run = 0
        prev = ts
        target = row.get(TARGET)
        tamb = row.get(AMBIENT)
        if run >= 6 and target is not None and tamb is not None:
            saw = True
            if target < tamb - EPS:
                return "inconsistent"
    return "normal" if saw else "not_applicable"


def check_rate(rows: list[dict]) -> str:
    prev = None
    saw = False
    for row in rows:
        ts = parse_ts(row["timestamp"])
        target = row.get(TARGET)
        if prev is not None:
            prev_ts, prev_target = prev
            if ts - prev_ts == SAMPLE and target is not None and prev_target is not None:
                saw = True
                if abs(target - prev_target) > DT_MAX:
                    return "inconsistent"
        prev = (ts, target)
    return "normal" if saw else "not_applicable"


def check_flatline(rows: list[dict]) -> str:
    run = 1
    prev_val = None
    prev_ts = None
    longest = 0
    for row in rows:
        ts = parse_ts(row["timestamp"])
        val = row.get(TARGET)
        if not running(row) or val is None:
            run = 1
            prev_val = None
            prev_ts = ts
            continue
        if prev_val is not None and prev_ts is not None and ts - prev_ts == SAMPLE and abs(val - prev_val) <= FLAT_TOL:
            run += 1
            longest = max(longest, (run - 1) * 10)
        else:
            run = 1
        prev_val = val
        prev_ts = ts
    if longest >= FLAT_MINUTES:
        return "inconsistent"
    return "normal"


def check_adjacent(rows: list[dict], anomaly_start: datetime, anomaly_end: datetime) -> str:
    before_ok = False
    during_missing = False
    for row in rows:
        ts = parse_ts(row["timestamp"])
        if ts < anomaly_start and running(row) and row.get(TARGET) is not None and row.get(OIL) is not None:
            before_ok = True
        if anomaly_start <= ts < anomaly_end and running(row):
            if row.get(TARGET) is None or row.get(OIL) is None or row.get(REAR) is None:
                during_missing = True
    if before_ok and during_missing:
        return "inconsistent"
    return "normal"


def check_load_corr(rows: list[dict], anomaly_start: datetime, anomaly_end: datetime) -> str:
    before_hot = False
    during_power = False
    during_temp_missing = False
    for row in rows:
        ts = parse_ts(row["timestamp"])
        if ts < anomaly_start and running(row) and (row.get(TARGET) or 0) >= 70:
            before_hot = True
        if anomaly_start <= ts < anomaly_end and running(row):
            during_power = True
            if row.get(TARGET) is None:
                during_temp_missing = True
    if before_hot and during_power and during_temp_missing:
        return "inconsistent"
    return "normal"


def main() -> None:
    from mcp_client import call

    call("iot", "sites")
    call("iot", "asset_ids", site_name=SITE)
    call("iot", "asset_detail", site_name=SITE, asset_id=ASSET)
    installed = call("iot", "installed_sensors", site_name=SITE, asset_id=ASSET)
    call("iot", "measured_sensors", site_name=SITE, asset_id=ASSET)
    call("iot", "stream_extent", site_name=SITE, asset_id=ASSET, start=START, end=END)
    call("iot", "sensor_coverage", site_name=SITE, asset_id=ASSET)
    call("iot", "sensor_stats", site_name=SITE, asset_id=ASSET, start=START, end=END)
    rows = history()
    sensors = installed.get("sensors") or installed.get("installed_sensors") or []
    runs = missing_temp_runs(rows)
    if not runs:
        answer = {
            "asset_id": ASSET,
            "alarm_window": {"start": START, "end": END},
            "telemetry_assessment": {
                "integrity_status": "valid",
                "affected_sensors": [],
                "anomaly_interval": {"start": START, "end": END},
                "detected_anomalies": ["none"],
            },
            "diagnostic_checks": {
                "load_temperature_correlation": check_load_corr(rows, parse_ts(START), parse_ts(END)),
                "ambient_lower_bound": check_lower_bound(rows),
                "thermal_rate_of_change": check_rate(rows),
                "signal_freeze_flatline": check_flatline(rows),
                "adjacent_sensor_agreement": "normal",
            },
            "primary_diagnosis": "possible_mechanical_overheat",
            "mechanical_overheat_confidence": "medium",
            "next_action": "schedule_preventive_maintenance",
        }
    else:
        start, end, affected = max(runs, key=lambda item: (item[1] - item[0], item[0]))
        affected = [name for name in affected if not sensors or name in sensors]
        answer = {
            "asset_id": ASSET,
            "alarm_window": {"start": START, "end": END},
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
                "load_temperature_correlation": check_load_corr(rows, start, end),
                "ambient_lower_bound": check_lower_bound(rows),
                "thermal_rate_of_change": check_rate(rows),
                "signal_freeze_flatline": check_flatline(rows),
                "adjacent_sensor_agreement": check_adjacent(rows, start, end),
            },
            "primary_diagnosis": "telemetry_or_sensor_anomaly",
            "mechanical_overheat_confidence": "low",
            "next_action": "inspect_scada_and_sensor",
        }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
