# Thermodynamic thresholds

Calibration uses Kelmarsh 2021 turbines 1–6, excluding the case window
`2021-01-03T16:00:00` to `2021-01-04T04:00:00` on Kelmarsh-1.
Running samples require `Power (kW) > 0` and `Rotor speed (RPM) > 0`.
The lower-bound rule is enabled only after 60 minutes of continuous running.

| Statistic | Value |
| --- | --- |
| Running samples | 261881 |
| `|dT|` samples | 244760 |
| `|dT|` median / p99 / p99.9 / max | 0.8950 / 5.0510 / 9.2939 / 40.0100 °C per 10 min |
| `T_front - T_amb` samples | 232618 |
| `T_front - T_amb` min / p1 / median | 21.6250 / 36.6100 / 59.0150 °C |
| False kills at ε=3 / 4 / 5 | 0 / 0 / 0 |
| Longest running flatline with varying load/wind/Tamb | {'samples': 51, 'minutes': 500, 'start': '2021-05-04T03:20:00', 'end': '2021-05-04T11:40:00', 'power_span': 318.9650438810645, 'wind_span': 5.374400520324702, 'tamb_span': 2.3350000381469727} |

Frozen values:

- `ε = 3.0 °C`
- `ΔTmax = 9.2939 °C / 10 min` (99.9th percentile of `|dT|`)
- flatline band = ±0.1 °C, because 10-minute averages never repeat exactly
- flatline lower bound = 510 minutes, and only when wind, power, or ambient temperature also moves

Case-window rescan:

- rows: 72
- missing temperature timestamps: 2021-01-03T22:30:00, 2021-01-03T22:40:00, 2021-01-03T22:50:00, 2021-01-03T23:00:00, 2021-01-03T23:10:00, 2021-01-03T23:20:00
- lower-bound hits: none
- `|dT|` hits above `ΔTmax`: none
- max front-bearing temperature before dropout: 74.33 °C
- minimum power during dropout: 226.94 kW
