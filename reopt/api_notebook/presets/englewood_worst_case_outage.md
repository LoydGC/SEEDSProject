# Worst-case 6 h outage windows (69593 load, 2018)

Method (`../worst_case_outage.py`): for every 6 h window, unserved critical energy = sum of max(0, 0.925 x load_t - PV_t) for a reference PV size, where PV_t is the PVWatts v8 hourly profile per kW-DC (Englewood, tilt 20, az 180, losses 14%, DC:AC 1.2, TMY). Worst case = the window that maximizes this (energy the battery must supply). With PV = 0 it is the max raw critical energy.
Windows use the 2018 calendar; step = hour index + 1 (Jan 1 00:00 = step 1); end step is inclusive. Top 3 shown, at least 24 h apart.
Caveats: load is 2018 actual weather but PV is TMY, so cloudy-day coincidence is not captured. Hour-beginning timestamps assumed for both series. The worst window depends on PV size, which is itself an optimization output.

## PV reference 792 kW (as-run resilience PV) - used in the corrected preset
| # | Window (2018) | Steps | Unserved (kWh) | Critical energy (kWh) | PV (kWh) |
|---|---|---|---|---|---|
| 1 | Wed Jun 27, 13:00-19:00 | 4262-4267 | 1,846 | 2,662 | 816 |
| 2 | Thu Jun 28, 13:00-19:00 | 4286-4291 | 1,719 | 3,172 | 1,453 |
| 3 | Tue Jun 5, 11:00-17:00 | 3732-3737 | 1,692 | 3,281 | 1,589 |

## PV reference 400 kW
Thu Jun 28 11:00-17:00 (steps 4284-4289) 2,865 kWh; Tue Jun 5 11:00-17:00 (3732-3737) 2,479 kWh; Wed Jun 27 11:00-17:00 (4260-4265) 2,436 kWh.

## No PV (max raw critical energy)
Thu Jun 28 11:00-17:00 (4284-4289) 4,162 kWh; Wed Jun 27 11:00-17:00 (4260-4265) 3,410 kWh; Thu Jun 14 11:00-17:00 (3948-3953) 3,397 kWh.

## Notes
- All worst windows are summer weekday afternoons (cooling-driven load), not night. Night load is far lower (about 65-100 kW).
- The as-run window (Jun 28, 10:00-16:00, steps 4283-4288) needed 1,077 kWh from storage at 792 kW PV, versus 1,846 kWh for the worst case.
- Alternative: REopt multi-outage with `outage_start_time_steps` over the top candidates (see `_meta.multi_outage_alternative` in the corrected preset).
