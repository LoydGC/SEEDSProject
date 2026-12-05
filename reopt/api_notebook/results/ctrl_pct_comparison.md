# Microgrid controller as % of total project cost: CANDIDATE (not adopted)

Status (Gavin 2026-12-04): **not integrated.** Baseline, ASSUMPTIONS.md and the deck are unchanged; Gavin decides later whether this is usable.

Source: NREL Microgrid Cost Study Phase I, TP-5D00-67821, Sec. 3.3.1 pp. 26-27: controller cost is 0.5%-21% of total cost, median 7%, n=21 of 80 projects (https://docs.nlr.gov/docs/fy19osti/67821.pdf).

## Method
- Controller = r/(1-r) x gross PV+storage capex (before incentives, excl. Solar*Rewards deposit), so it is r of total.
- REopt has no lump-sum field; `Financial.microgrid_upgrade_cost_fraction` f multiplies net-present PV+storage capex (`lifecycle_generation_tech_capital_costs + lifecycle_storage_capital_costs`; verified against the existing runs). So f = target / K_net, iterated on the solved sizes by `run_ctrl_pct.py` (seeded from the existing run; 7% and 0.5% converged in one pass because sizing did not move).
- Controller stays **not ITC-eligible**, same as the $155k/MW preset (judgement call: a controller could arguably qualify as part of the storage system; that would be +25.5% x ~$172k = ~$44k).

## Results (REopt API, 5% discount, storage ITC 25.5%, PG)
| Case | f | PV kWdc | Batt kW / kWh | Controller | Share of total | REopt NPV |
|---|---|---|---|---|---|---|
| `_5pct` $155k/MW (deck basis) | 0.05635 | 803.2 | 507.7 / 2,128 | $116.9k | 4.9% | $517.0k |
| `_5pct` 7% | 0.082842 | 803.2 | 507.7 / 2,128 | $171.8k | 7.0% | $462.1k |
| IQ/DIC+deposit $155k/MW | 0.05635 | 803.2 | 507.7 / 2,128 | $113.1k | 4.7% | $587.5k |
| IQ/DIC+deposit 7% | 0.085593 | 803.2 | 507.7 / 2,128 | $171.8k | 7.0% | $528.8k |
| IQ/DIC+deposit 0.5% | 0.005714 | 813.9 | 506.3 / 2,116 | $11.6k | 0.5% | $689.2k |
| IQ/DIC+deposit 21% (REopt, **not converged**) | 0.306767 | 808.3 | 624.6 / 2,896 | $263.5k | 9.3% | $89.9k |

With the post-processed DR (+$54.5k): `_5pct` 7% = +$516.6k (deck currently +$571.5k).

## 21% caveat
At f=0.31 the optimizer changes the design (larger battery) and REopt applies the controller cost only to the storage capex, so the realized share stalls at 9.3% and the loop does not converge (6 passes). That run is not a valid 21% case. Frozen-size alternative (sizing as in the 7% case, controller $606.7k = 21%/79% x $2.282M): NPV ~ 462.1 - (606.7 - 171.8) = **~$27k** on `_5pct`, **~$94k** on IQ/DIC+deposit. Approximate (no re-sizing), but it brackets the high end.

Files: `presets/*_ctrl*pct.json`, `results/*_ctrl*pct.xlsx` (+ `_iterations.json`, `_request.json`). Full result JSONs are not committed (kept in the project files).
