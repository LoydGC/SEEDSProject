# Live validation (2026-11-18, hosted API https://developer.nlr.gov/api/reopt/stable)

Server reported `api_version` 3, `reopt_version` 1.0.1. Key via `REOPT_API_KEY` env var (not stored).

## Synthetic scenario (100 kW base + 300 kW weekdays 8-16, Denver coords, flat $0.10/kWh + $15/kW-mo, PV $1500/kW, batt $400/kW + $300/kWh, no incentives, 7%, 25 yr)

| Run | Load year | PV kW | Batt kW / kWh | NPV | Capex | Yr1 energy | Yr1 demand |
|---|---|---|---|---|---|---|---|
| Script A (as written) | 2023 | 322.75 | 40.47 / 70.49 | 91,500 | 521,456 | 105,368 | 65,121 |
| Script A (year set to 2022) | 2022 | 315.63 | 32.94 / 49.53 | 96,650 | 501,483 | 106,479 | 65,610 |
| Script B | 2022 | 315.63 | 32.94 / 49.53 | 96,650 | 501,483 | 106,479 | 65,610 |
| Notebook helper (`reopt_client`) fed B's scenario | 2022 | 315.63 | 32.94 / 49.53 | 96,650 | 501,483 | 106,479 | 65,610 |

- A vs B differ **only** because of `ElectricLoad.year` (2023 vs 2022 shifts weekday alignment of the loads). With the year aligned, A, B and the notebook helper agree to every printed digit. Setup is validated.
- Server echoed inputs identical between A(2022) and notebook run.

## Previously unverified items - resolved
- Status strings seen: `Optimizing...` while running, `optimal` when done. Error/infeasible strings still not observed (no failing run triggered).
- `Financial.npv` is present. Also `lcc`, `lcc_bau`, `initial_capital_costs`, `simple_payback_years`, `internal_rate_of_return`.
- `ElectricTariff.year_one_energy_cost_before_tax` and `year_one_demand_cost_before_tax` exist and match script names. Checked: energy = 1,064,791 kWh x $0.10 = $106,479 exactly.
- `blended_annual_demand_rate` is $/kW-month applied to each month's grid peak: sum of monthly grid peaks x 15 = $65,610 exactly.
- "No incentives" encoding (ITC 0, macrs_option_years 0, bonus 0, tax rate 0) is accepted and echoed back unchanged; NPV consistent with no incentives.
- Auth: `api_key` query param works on POST and GET. Keyless request returns 403 `API_KEY_MISSING`.
- Host: developer.nlr.gov works. Scripts' old developer.nrel.gov default replaced.
- Hosted REopt.jl: 1.0.1. PV `installed_cost_per_kw`, `om_cost_per_kw`, `min_kw` all accepted.
- Server fills defaults not in the scenario (e.g. PV tilt 20, azimuth 180, losses 0.14, degradation 0.005, elec escalation 0.0166, O&M escalation 0.025, CO2/health costs, storage efficiencies, soc_min 0.2). Review `applied_inputs(res)` every run.
- Cosmetic: storage size-class warning appears when result is outside the size class range (costs were user-specified so it can be ignored).

## Fixes made
- `reopt_b.py`: base URL now env `REOPT_BASE_URL`, default developer.nlr.gov. `reopt_a.py` default host updated.
- `reopt_client.py`: key param lowercase `api_key` (matches validated scripts).
