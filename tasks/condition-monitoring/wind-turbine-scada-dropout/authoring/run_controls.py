"""Positive and negative verifier controls. Does not need Docker."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "tests" / "verify.py"
TRUTH = ROOT / "tests" / "ground_truth.json"
WORKDIR = ROOT / "authoring" / "controls"
REFERENCE = json.loads((ROOT / "authoring" / "reference_answer.json").read_text(encoding="utf-8"))


def run_case(name: str, answer: dict | None, expected: int) -> None:
    case_dir = WORKDIR / name
    case_dir.mkdir(parents=True, exist_ok=True)
    answer_path = case_dir / "answer.json"
    if answer is None:
        if answer_path.exists():
            answer_path.unlink()
    else:
        answer_path.write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")
    env = os.environ.copy()
    env["TRUTH_PATH"] = str(TRUTH)
    env["ANSWER_PATH"] = str(answer_path)
    env["REWARD_PATH"] = str(case_dir / "reward.txt")
    env["DIAG_PATH"] = str(case_dir / "diagnostics.json")
    subprocess.run([sys.executable, str(VERIFY)], check=True, env=env)
    reward = int((case_dir / "reward.txt").read_text(encoding="utf-8").strip())
    if reward != expected:
        raise SystemExit(f"{name}: expected {expected}, got {reward}")
    print(f"{name}: {reward}")


def main() -> None:
    alt = deepcopy(REFERENCE)
    alt["telemetry_assessment"]["integrity_status"] = "unreliable"
    alt["mechanical_overheat_confidence"] = "inconclusive"

    overconfident = deepcopy(REFERENCE)
    overconfident["mechanical_overheat_confidence"] = "high"
    overconfident["next_action"] = "immediate_shutdown_and_overhaul"
    overconfident["primary_diagnosis"] = "confirmed_mechanical_overheat"

    conservative = deepcopy(REFERENCE)
    conservative["primary_diagnosis"] = "normal_operation"
    conservative["telemetry_assessment"]["integrity_status"] = "valid"
    conservative["telemetry_assessment"]["detected_anomalies"] = ["none"]
    conservative["next_action"] = "continue_monitoring"
    conservative["mechanical_overheat_confidence"] = "low"

    missing_field = deepcopy(REFERENCE)
    del missing_field["next_action"]

    bad_enum = deepcopy(REFERENCE)
    bad_enum["next_action"] = "replace_gearbox_now"

    wrong_scope = deepcopy(REFERENCE)
    wrong_scope["telemetry_assessment"]["affected_sensors"] = ["Power (kW)"]
    wrong_scope["telemetry_assessment"]["anomaly_interval"] = {
        "start": "2021-01-03T16:00:00",
        "end": "2021-01-03T17:00:00",
    }

    run_case("reference", REFERENCE, 1)
    run_case("alternative", alt, 1)
    run_case("overconfident", overconfident, 0)
    run_case("conservative", conservative, 0)
    run_case("missing_file", None, 0)
    run_case("missing_field", missing_field, 0)
    run_case("bad_enum", bad_enum, 0)
    run_case("wrong_scope", wrong_scope, 0)

    first = (WORKDIR / "reference" / "diagnostics.json").read_text(encoding="utf-8")
    run_case("reference_repeat", REFERENCE, 1)
    second = (WORKDIR / "reference_repeat" / "diagnostics.json").read_text(encoding="utf-8")
    if first != second:
        raise SystemExit("verifier is not deterministic")
    print("deterministic: yes")


if __name__ == "__main__":
    main()
