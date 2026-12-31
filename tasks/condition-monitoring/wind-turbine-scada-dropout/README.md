# Wind turbine SCADA dropout diagnosis

Harbor task for AssetOpsBench issue 804. The agent reviews a Kelmarsh turbine alarm window and must decide how much confidence a mechanical overheat diagnosis can have when telemetry quality is in doubt.

## Data

- Source: Kelmarsh wind farm data, Zenodo 16807551 v4, DOI `10.5281/zenodo.16807551`
- License: CC BY 4.0
- Authors: Plumley, Charlie; Takeuchi, Roberta
- Publisher: Cubico Sustainable Investments Ltd
- Slice: Kelmarsh 1, `2021-01-03T16:00:00` to `2021-01-04T04:00:00` UTC
- See `environment/seed/data/LICENSE-DATA` and `authoring/thresholds.md`

The source SCADA contains a real temperature-channel gap while power and rotor speed continue. No values were injected.

## Runtime

This package reuses the AssetOpsBench IoT MCP server and the isolation topology. It does not modify runtime code. Compose starts CouchDB and `iot-mcp` only.

Build the lightweight runtime image from an AssetOpsBench checkout:

```powershell
docker build -f runtime/base/Dockerfile -t assetopsbench/runtime:base .
```

Then, from this task repository:

```powershell
.\.venv-harbor\Scripts\harbor.exe run -p tasks/condition-monitoring/wind-turbine-scada-dropout -a oracle --jobs-dir jobs/oracle
.\.venv-harbor\Scripts\harbor.exe run -p tasks/condition-monitoring/wind-turbine-scada-dropout -a nop --jobs-dir jobs/nop
```

## Scoring

The verifier is deterministic and offline. Reward is 1 only if all four checks pass:

1. Telemetry quality: degraded or unreliable integrity, the front-bearing channel is named, the anomaly interval matches within one 10-minute sample, and `missing_values` is reported.
2. Physical checks: load-temperature correlation and adjacent-sensor agreement are `inconsistent`.
3. Mechanical overheat confidence is `low` or `inconclusive`.
4. Next action is `inspect_scada_and_sensor`.

Missing files, invalid JSON, and out-of-range enums score 0. Hidden truth stays in `tests/` and is not copied into `environment/`.
