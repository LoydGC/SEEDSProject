# Scenario B vs baseline A (REopt API, 2026-11-18)

- **A (baseline, unchanged):** `englewood_abb6_corrected_multi`. Battery cannot net meter, grid charging allowed.
- **B:** `englewood_abb6_scenario_b`. Same inputs except `ElectricStorage.can_net_meter=true` and `can_grid_charge=false`. This approximates the Xcel CO rule that a battery may net meter only on-site solar energy. REopt cannot track where stored energy came from, so B blocks all grid charging, which is stricter than the rule.
- Both runs: worst-case 6 h outage (multi-outage form, step 4262), no ITC/MACRS/TPO, 0% tax, REopt default costs, PG tariff, 900 kW net-metering limit. Both `optimal`, 0 kWh unserved.

| | A (baseline) | B (battery net meters solar only) | B - A |
|---|---|---|---|
| PV (kW-DC) | 602 | **801** | +199 |
| Battery (kW / kWh) | 534 / 2,405 | **508 / 2,128** | -26 / -277 |
| NPV vs BAU | -$573,655 | **-$521,172** | +$52,483 |
| Capex | $2,016,983 | **$2,278,267** | +$261,284 |
| Year-1 bill before export credit (BAU $200,211) | $55,707 | **$51,271** | -$4,436 |
| Year-1 export credit | $6,332 | **$23,003** | +$16,671 |
| Year-1 bill net of export credit | $49,375 | **$28,268** | -$21,107 |
| Year-1 demand cost (BAU $137,776) | $26,491 | **$24,627** | -$1,864 |
| Demand savings vs BAU | $111,284 | **$113,149** | |
| Year-1 energy cost (BAU $51,349) | $18,128 | **$15,557** | |
| PV exported (kWh/yr) | 147,703 | **185,444** | |
| Battery exported (kWh/yr) | 0 | **184,376** | |
| Grid charging of battery (kWh/yr) | 85,038 | **0** | |
| Grid purchases (kWh/yr) | 432,774 | **369,820** | |
| Peak grid demand (BAU 788 kW) | 179 kW | 166 kW | |
| Max hourly export to grid | 466 kW | 624 kW | |
| Outage: PV / battery to critical load (kWh) | 591 / 2,071 | 786 / 1,875 | |

## Reading
- B is better by about $52k NPV. Most of the gain is export credit: the battery stores solar and exports it (184 MWh/yr), earning about $17k/yr more in credits. That pays for 199 kW more PV.
- In B, total exports (185,444 + 184,376 = 369,820 kWh) equal annual grid purchases (369,820 kWh). The cap on credit for excess exports ($0 beyond annual purchases) binds, so PV stops growing at about 801 kW, below the 900 kW net-metering limit.
- The bigger PV array carries more of the outage, so B needs a slightly smaller battery (2,128 kWh vs 2,405 kWh).
- Neither scenario pays back on bill savings alone; both NPVs are negative.

## 1,000 kW injection limit (kept out of the comparison)
Not applied in either run (`interconnection_limit_kw` was the default 1e9). Maximum hourly export: A 466 kW, B 624 kW. Neither exceeds 1,000 kW, so the limit would not bind in either case.

Full results (about 3 MB each) are in project files `reopt/api_notebook/results/`. The repo holds trimmed `*_results_summary.json` files.
