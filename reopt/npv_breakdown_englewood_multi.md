# REopt NPV breakdown: Englewood corrected multi-outage run

Run: `englewood_abb6_corrected_multi` (REopt API v3, REopt.jl 1.0.1, 2026-11-18).
Files: `reopt/api_notebook/presets/englewood_abb6_corrected_multi.json`, `reopt/api_notebook/results/englewood_abb6_corrected_multi_results.json`.
All numbers below are read from that results JSON. Every sum was recomputed and ties to the reported NPV within rounding.

Source pins: REopt.jl commit [`35abb01`](https://github.com/NREL/REopt.jl/tree/35abb019e29532ef45d4a61c8dcecd2b8cdb74da) (master as of 2026-10-28, `Project.toml` version 1.0.1, same as the API run's `reopt_version`). Links below are line permalinks into that commit. The repo is now hosted as NatLabRockies/REopt.jl; the NREL URLs redirect.

## 1. Result

| | $ |
|---|---|
| LCC (with PV + battery), `Financial.lcc` | 3,540,839 |
| LCC BAU (grid only), `Financial.lcc_bau` | 2,967,184 |
| **NPV = LCC_bau − LCC** | **−573,655** |

Definition: [`results.jl#L287`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/results/results.jl#L287) `opt["Financial"]["npv"] = round(lcc_bau - lcc, digits=2)`. Docstring: [`results.jl#L147`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/results/results.jl#L147) ("Net Present Value of the optimal scenario").

LCC is the optimizer's objective value, `Costs`, built at [`reopt.jl#L512-L535`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt.jl#L512-L535):

```
LCC = capital costs (tech + storage, net of incentives, incl. replacements)
    + (fixed O&M + variable O&M + storage O&M) × (1 − owner_tax)
    + fuel × (1 − offtaker_tax)                      [0 here]
    + CHP standby × (1 − offtaker_tax)               [0 here]
    + electric bill × (1 − offtaker_tax)             [bill = energy + demand + fixed + min-charge adder − export credit]
    − production incentive × (1 − owner_tax)         [0 here]
    + off-grid other costs                            [0 here]
    + outage terms (expected outage cost + MG upgrade + MG fuel)  [added at reopt.jl#L547-L549; all 0 here]
```
BAU is a second, separate solve with no PV or storage (`BAUScenario`, [`bau_scenario.jl`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/bau_scenario.jl)), so `lcc_bau` is just the present value of the grid bill.

## 2. Term-by-term reconciliation

### 2a. LCC with PV + battery

| Term | Results JSON key | $ | How it is computed | Source |
|---|---|---|---|---|
| PV capital | `lifecycle_generation_tech_capital_costs` | 1,066,943 | 602.1123 kW × $1,772/kW | [`reopt.jl#L403-L405`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt.jl#L403-L405) |
| Battery capital | `lifecycle_storage_capital_costs` | 950,040 | 534.19 kW × $527 + 2,404.76 kWh × $278 | [`reopt.jl#L418-L421`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt.jl#L418-L421) |
| **Capital total** | `lifecycle_capital_costs` | **2,016,983** | sum; equals `initial_capital_costs`, so no incentives and no discounted replacements | [`financial.jl#L124-L130`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/results/financial.jl#L124-L130) |
| PV O&M | `PV.lifecycle_om_cost_after_tax` | 175,777 | 602.1123 kW × $18/kW-yr × pwf_om 16.2185 | [`reopt.jl#L445-L447`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt.jl#L445-L447) |
| Battery O&M | (792,108 − 175,777) | 616,331 | 4% × $950,041 initial cost = $38,002/yr × pwf_om 16.2185 | [`reopt.jl#L434`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt.jl#L434) |
| **O&M total** | `lifecycle_om_costs_after_tax` | **792,108** | year-1 $48,839.64 × 16.2185 | [`financial.jl#L82-L91`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/results/financial.jl#L82-L91) |
| Energy charges | `ElectricTariff.lifecycle_energy_cost_after_tax` | 268,666 | year-1 $18,128.27 × pwf_e 14.8203 | [`electric_utility_constraints.jl#L463-L466`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/constraints/electric_utility_constraints.jl#L463-L466) |
| Demand charges | `lifecycle_demand_cost_after_tax` | 392,607 | year-1 $26,491.24 × 14.8203 | [`#L486`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/constraints/electric_utility_constraints.jl#L486) |
| Fixed (customer) charge | `lifecycle_fixed_cost_after_tax` | 164,311 | year-1 $11,087 × 14.8203 | [`#L488`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/constraints/electric_utility_constraints.jl#L488) |
| Min-charge adder | `lifecycle_min_charge_adder_after_tax` | 0 | not binding | [`#L511-L518`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/constraints/electric_utility_constraints.jl#L511-L518) |
| Export credit | `lifecycle_export_benefit_after_tax` | −93,836 | year-1 $6,332 × 14.8203 (147,703 kWh at ~$0.043/kWh, i.e. PG energy rate under net metering) | [`#L457-L460`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/constraints/electric_utility_constraints.jl#L457-L460) |
| **Bill total** | `lifecycle_elecbill_after_tax` | **731,748** | 268,666 + 392,607 + 164,311 + 0 − 93,836 | [`financial.jl#L103`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/results/financial.jl#L103) |
| Battery replacement | `replacements_present_cost_after_tax` | 0 | replace costs set to $0 (see section 4) | [`electric_storage.jl#L504-L531`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/energy_storage/electric_storage.jl#L504-L531) |
| Incentives, tax, fuel, outage cost | various | 0 | see section 4 | |
| **LCC** | `lcc` | **3,540,839** | 2,016,983 + 792,108 + 731,748 | |

### 2b. LCC BAU (no PV, no battery)

| Term | $ |
|---|---|
| Energy charges (`lifecycle_energy_cost_after_tax_bau`) | 761,004 |
| Demand charges | 2,041,869 |
| Fixed charge | 164,311 |
| Export credit | 0 |
| Capital, O&M | 0 |
| **LCC BAU** | **2,967,184** |

### 2c. NPV as savings minus cost

| | $ |
|---|---|
| Energy-charge savings (761,004 − 268,666) | +492,339 |
| Demand-charge savings (2,041,869 − 392,607) | +1,649,262 |
| Fixed-charge savings (same in both) | 0 |
| Export credits | +93,836 |
| **Gross lifecycle benefit** | **+2,235,437** |
| Capital (PV 1,066,943 + battery 950,040) | −2,016,983 |
| O&M (PV 175,777 + battery 616,331) | −792,108 |
| **NPV** | **−573,655** |

Demand savings are 74% of the benefit. Peak grid demand falls from 788 kW to 179 kW. Battery O&M (4%/yr of $950k, escalated 2.5%/yr) costs $616k, 65% of the battery's capital cost.

Year-1 check: bill 200,211 → 55,707 (saving 144,505) + export 6,332 − O&M 48,840 = 101,997 = `year_one_total_operating_cost_savings`. Payback 17.6 yr and IRR 3.1% (below the 6.24% discount rate) are consistent with a negative NPV.

## 3. Escalation and discounting

Present worth factors (25 yr, end-of-year, escalation starts in year 1; [`utils.jl#L11-L36`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/utils.jl#L11-L36), built at [`reopt_inputs.jl#L1128-L1139`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt_inputs.jl#L1128-L1139)):

- `pwf_e` = Σ ((1.0166)/(1.0624))^n, n = 1..25 = **14.8203** (utility bill, rate escalation 1.66%/yr)
- `pwf_om` = Σ ((1.025)/(1.0624))^n, n = 1..25 = **16.2185** (O&M, escalation 2.5%/yr)
- Both use discount rate 6.24%. The factor is rounded to 5 decimals. I recomputed both and reproduced every lifecycle figure above to within $6.

PV degradation (0.5%/yr) enters through the levelization factor ([`utils.jl#L54-L80`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/utils.jl#L54-L80)), which is multiplied into PV production in the load balance ([`load_balance.jl#L8`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/constraints/load_balance.jl#L8)). So the "year-1" dispatch in the results is a levelized one, and lifecycle bill = year-1 × `pwf_e` holds exactly. It is not a literal year-1 simulation: `PV.year_one_energy_produced_kwh` is 964,327 and `annual_energy_produced_kwh` (levelized) is 918,877.

Cash-flow view: `offtaker_discounted_annual_free_cashflows` sums to −3,540,835 (= −LCC, $4 rounding) and the BAU series sums to −2,967,185. Year 0 is −2,016,983 (capex), years 1–25 are −(bill + O&M), escalating.

## 4. Zero or excluded terms in this run

| Term | Value | Whose input | Effect |
|---|---|---|---|
| Tax rates (offtaker, owner) | 0 | **Gavin** (tax-exempt school) | Bill and O&M are not tax-shielded; no depreciation shield. Default is 26%. |
| Federal ITC (PV, battery) | 0 | **Gavin** | No credit. Default 30%. |
| MACRS and bonus depreciation | 0 | **Gavin** | None. Also moot at 0% tax. |
| State/utility IBI, rebates, production incentive | 0 | REopt default (0) | None. |
| Third-party ownership | false | **Gavin** | One cash flow stream; owner = offtaker rates; `third_party_factor` = 1. [`financial.jl#L36-L47`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/financial.jl#L36-L47) |
| Battery replacement | 0 | preset sets `replace_cost_*` = 0 at year 10 (same as REopt defaults) | No mid-life battery or inverter cost. A real replacement would lower NPV. |
| Outage cost in NPV | 0 | `value_of_lost_load_per_kwh` = 0 in the API echo, `microgrid_upgrade_cost_fraction` = 0 | Outage is a hard constraint, not a priced cost. See below. |
| Fuel, CHP, generator, off-grid costs | 0 | none modeled | None. |
| Emissions costs | not in NPV | REopt default (`include_climate_in_objective` = false) | `lifecycle_emissions_cost_climate/health` are reported (BAU 287,603 vs 85,857) but are not part of `lcc` or `npv`. [`reopt.jl#L550-L557`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt.jl#L550-L557) |

**How the outage enters NPV.** It enters only through sizing. `Site.min_resil_time_steps = 6` plus the outage at step 4262 forces unserved load = 0 for those 6 steps ([`outage_constraints.jl#L52-L58`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/constraints/outage_constraints.jl#L52-L58), [`reopt.jl#L478-L480`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt.jl#L478-L480)). The outage priced terms (`ExpectedOutageCost` etc., [`reopt.jl#L547-L549`](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/reopt.jl#L547-L549)) are 0. The resilience requirement is therefore paid for in capex and O&M, and no avoided-outage value is credited. Without the outage the same inputs give NPV +$192k (PV 198 kW, battery 129 kW / 481 kWh), so the requirement costs about $766k of NPV here.

## 5. Input provenance

**Gavin-specified:** load (ComStock 69593, 1,178,976 kWh/yr); critical load fraction 0.925; outage start step 4262, 6 h, `min_resil_time_steps` 6, multi-outage form with `soc_min_applies_during_outages` = false; tariff PSCo Schedule PG (`69bdaaa62fd47e7aa2021d1b`, "needs review later"); tax rates 0; ITC 0; MACRS 0; no third-party ownership; battery `can_net_meter` false; PV costs/O&M and battery costs/O&M (he chose to adopt the REopt-default numbers, no separate "own" costs); roof 175,000 ft², PV 0.01 kW/ft² on the roof (caps PV at 1,750 kW; the optimum of 602 kW is not capped); `net_metering_limit_kw` 900 (set in the preset).

**REopt defaults used (reference-only values, not Gavin's choices):** discount rate 6.24%; elec escalation 1.66%; O&M escalation 2.5%; analysis period 25 yr; PV degradation 0.5%; PV tilt/azimuth/losses/DC-AC 1.2; storage efficiencies (97.5% internal, 96% inverter/rectifier), `soc_min_fraction` 0.2, `soc_init_fraction` 0.5; battery O&M 4%/yr of installed cost; battery replacement year 10 (cost set 0). The `$1,772/kW` PV, `$527/kW + $278/kWh` battery and `$18/kW-yr` PV O&M are REopt Large-Commercial defaults that Gavin kept on 2026-11-18.

## 6. Documentation references

Reachable and checked:
- REopt.jl source and docstrings (the published docs are generated from these): links above. Input docstrings: [`financial.jl` (core)](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/core/financial.jl#L1-L47); output docstrings: [`financial.jl` (results)](https://github.com/NREL/REopt.jl/blob/35abb019e29532ef45d4a61c8dcecd2b8cdb74da/src/results/financial.jl#L1-L30).
- NLR developer portal REopt API landing page and v3 overview: <https://developer.nlr.gov/docs/energy-optimization/reopt/v3/>. It contains no field-level definitions; it points to the REopt.jl docs and the [V3 input/output changes wiki](https://github.com/NatLabRockies/REopt-Analysis-Scripts/wiki/3.-V3-input-and-output-changes).

Not verified (blocked from this cloud session; host does not resolve):
- REopt.jl hosted docs (Methods/Inputs/Outputs pages): <https://natlabrockies.github.io/REopt.jl/dev/> (previously `nrel.github.io/REopt.jl`).
- REopt web-tool user manual and NREL technical report PDFs (`reopt.nrel.gov`, `docs.nrel.gov`). I did not cite specific pages from them. Add them from a machine with access if you want page-level references.

## 7. Caveats

- Source pinned to master as of 2026-10-28 (v1.0.1). The API server's exact commit is not reported in the results, only the version string.
- The export rate (~$0.043/kWh) is inferred from year-1 export benefit ÷ exported kWh; I did not trace the URDB record's sell/NEM terms.
- Tariff choice (PG) is flagged for review; demand charges drive 74% of the benefit, so NPV is highly tariff-sensitive.
