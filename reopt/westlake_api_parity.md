# Westlake v2: API vs web tool parity (2026-11-18)

Script: `api_notebook/westlake_parity.py`. Every input set explicitly from the web-tool report (PDF read earlier), not REopt defaults: DOE SecondarySchool scaled to 1,471,680 kWh, 39.65/-104.98, Xcel PG URDB label 69bdaaa62fd47e7aa2021d1b, PV $1,772/kW + $18/kW-yr, 500-800 kW, rooftop fixed (array_type 1), tilt 20, DC/AC 1.2, battery $527/kW + $278/kWh, 4% O&M, $0 replacement, 30% ITC, 5-yr 100% bonus MACRS, 26% tax, 6.24%, 25 yr, 1.66% / 2.5% escalation.
Caveat: the original 17-page PDF is not in the project files; web-side numbers are from `westlake_reopt_v2_pv_battery_costs.md`. The web run's exact tariff record is unknown (current USURDB PG record used).

| Item | Web v2 | API | Match |
|---|---|---|---|
| BAU year-1 bill | $220,964 | $220,964 | exact |
| BAU 25-yr LCC | $2,423,305 | $2,423,305 | exact |
| PV size | 500 kW (min bound) | 500 kW | yes |
| PV production | 763,045 kWh | 800,787 kWh | **+4.9%** |
| PV LCOE | $0.058 | $0.058 | yes |
| Battery | 198 kW / 894 kWh | 208 kW / 1,028 kWh | **differs ~5% kW, 15% kWh** |
| Upfront capital | $1,238,922 | $1,281,575 | +3.4% (battery) |
| Year-1 bill with system | $115,762 | $115,229 | -0.5% |
| Year-1 O&M | $23,117 | $24,823 | +7% |
| NPV | $245,098 | $208,729 | **-15%** |
| Payback / IRR | 9.09 yr / 9.5% | 9.52 yr / 9.0% | close |

Interpretation: load and tariff basis reproduce exactly (BAU bill and LCC identical), so the API pipeline is set up correctly. Remaining gap traces to PV production (API ~5% higher: different hosted version 1.0.1 vs web tool v2, PVWatts resource/loss handling) which shifts optimal battery and NPV. Not resolved; would need the web run's saved inputs (`GET /job/<web run_uuid>/results`) to diff directly. If Gavin has the web run_uuid, the exact input diff takes one call.
