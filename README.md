# WindGuard SCADA dropout Harbor task

Public task package for [AssetOpsBench issue 804](https://github.com/ibm-foundation/AssetOpsBench/issues/804).

Task path:

```text
tasks/condition-monitoring/wind-turbine-scada-dropout/
```

## What the task asks

A Kelmarsh turbine shows a gearbox bearing temperature alarm. The agent must inspect IoT telemetry, judge whether the evidence is complete enough for a mechanical diagnosis, and write `/app/output/answer.json`.

## Data and license

- Code: Apache-2.0 (`LICENSE`)
- Derived Kelmarsh slice: CC BY 4.0 (`environment/seed/data/LICENSE-DATA`)
- Source: Plumley, Charlie; Takeuchi, Roberta; Cubico Sustainable Investments Ltd. Kelmarsh wind farm data, Zenodo 16807551 v4, DOI [10.5281/zenodo.16807551](https://doi.org/10.5281/zenodo.16807551)

This package vendors a small 2021 slice. It does not vendor the full yearly archives.

## Reuse and runtime boundary

The task reuses the AssetOpsBench IoT MCP server and isolation topology. It does not modify AssetOpsBench runtime code. Compose starts CouchDB and `iot-mcp` only.

## Reproduce

Windows PowerShell, from an AssetOpsBench checkout for the runtime image, then from this repository:

```powershell
docker build -f runtime/base/Dockerfile -t assetopsbench/runtime:base .
uv venv .venv-harbor --python 3.12
uv pip install --python .venv-harbor\Scripts\python.exe harbor==0.25.0
.\.venv-harbor\Scripts\harbor.exe run -p tasks/condition-monitoring/wind-turbine-scada-dropout -a oracle --jobs-dir jobs/oracle
.\.venv-harbor\Scripts\harbor.exe run -p tasks/condition-monitoring/wind-turbine-scada-dropout -a nop --jobs-dir jobs/nop
```

Unix:

```sh
docker build -f runtime/base/Dockerfile -t assetopsbench/runtime:base .
uv venv .venv-harbor --python 3.12
uv pip install --python .venv-harbor/bin/python harbor==0.25.0
.venv-harbor/bin/harbor run -p tasks/condition-monitoring/wind-turbine-scada-dropout -a oracle --jobs-dir jobs/oracle
.venv-harbor/bin/harbor run -p tasks/condition-monitoring/wind-turbine-scada-dropout -a nop --jobs-dir jobs/nop
```

Local verifier controls that do not need Harbor:

```powershell
py -3.12 tasks/condition-monitoring/wind-turbine-scada-dropout/authoring/local_solve.py
py -3.12 tasks/condition-monitoring/wind-turbine-scada-dropout/authoring/run_controls.py
```

## Scoring

See the task `README.md`. The mechanical gate is a binary reward. Diagnostic details go to `/logs/verifier/diagnostics.json`.
