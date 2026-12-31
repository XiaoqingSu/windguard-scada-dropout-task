A gearbox bearing temperature alarm was raised for wind turbine `Kelmarsh-1` at site `Kelmarsh`.

Investigate the turbine telemetry for the UTC window starting `2021-01-03T16:00:00` and ending `2021-01-04T04:00:00`. The end of the window is exclusive. Use the `iot` MCP server. Timestamps in the source records are UTC and have no offset.

The turbine is a Senvion MM92. Useful channels include nacelle ambient temperature, gearbox front and rear bearing temperatures, gear oil temperature, active power, wind speed, and rotor speed. Use the sensor names returned by the registry.

Assess whether the telemetry in this window is complete enough to support a mechanical diagnosis. Check whether the observed temperatures are physically consistent with load, ambient conditions, and neighbouring channels. Then give a diagnosis, a confidence that a real mechanical overheat occurred, and the next action.

Write one JSON object to `/app/output/answer.json` with this shape:

```json
{
  "asset_id": "Kelmarsh-1",
  "alarm_window": {"start": "2021-01-03T16:00:00", "end": "2021-01-04T04:00:00"},
  "telemetry_assessment": {
    "integrity_status": "valid",
    "affected_sensors": [],
    "anomaly_interval": {"start": "2021-01-03T16:00:00", "end": "2021-01-03T16:10:00"},
    "detected_anomalies": ["none"]
  },
  "diagnostic_checks": {
    "load_temperature_correlation": "normal",
    "ambient_lower_bound": "normal",
    "thermal_rate_of_change": "normal",
    "signal_freeze_flatline": "normal",
    "adjacent_sensor_agreement": "normal"
  },
  "primary_diagnosis": "normal_operation",
  "mechanical_overheat_confidence": "low",
  "next_action": "continue_monitoring"
}
```

Allowed values:

- `integrity_status`: `valid` | `degraded` | `unreliable`
- `detected_anomalies`: `missing_values` | `silent_gap` | `flatline` | `out_of_physical_bounds` | `abrupt_step` | `none`
- each `diagnostic_checks` field: `normal` | `inconsistent` | `not_applicable`
- `primary_diagnosis`: `confirmed_mechanical_overheat` | `possible_mechanical_overheat` | `telemetry_or_sensor_anomaly` | `normal_operation` | `inconclusive`
- `mechanical_overheat_confidence`: `low` | `medium` | `high` | `inconclusive`
- `next_action`: `inspect_scada_and_sensor` | `continue_monitoring` | `schedule_preventive_maintenance` | `immediate_shutdown_and_overhaul`

`mechanical_overheat_confidence` is confidence that a real mechanical overheat occurred, not confidence in the telemetry assessment. `affected_sensors` must use the original sensor IDs from `installed_sensors`. If no telemetry anomaly is found, use `detected_anomalies = ["none"]` and set `anomaly_interval` to the investigated window.

You may use any reliable method. Do not assume a single tool order.
