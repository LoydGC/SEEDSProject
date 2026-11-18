# Blind validation: Englewood abb6 REopt API study (Scenarios A and B)

Validator: independent ("blind") review, 2026-11-18. Earlier write-ups (`*_run_summary.md`, `*_vs_a.md`, `validation/COMPARISON.md`, `NOTES.md`, `npv_breakdown*.md`) were not read or used. Everything below was checked against primary sources:

- the request JSONs actually sent, and the `inputs` the server echoed back in the results JSONs
- the results JSONs, parsed in Python
- the presets and the load CSV
- the Excel workbooks, read with openpyxl twice: `data_only=False` for formulas and `data_only=True` for cached values
- `excel_export.py`, `reopt_client.py`, `run_preset.py` and `worst_case_outage.py`
- REopt.jl source at tag **v1.0.1** (commit `35abb019`), the version the API reported (`reopt_version: "1.0.1"`, `api_version: 3`)

Runs:

| | Scenario A (`englewood_abb6_corrected_multi`) | Scenario B (`englewood_abb6_scenario_b`) |
|---|---|---|
| run_uuid | 595265c2-0078-4e35-bf05-fad30a6572b9 | c29ac624-7c17-4b9d-86da-b722936f5487 |
| PV | 602.11 kW-DC | 800.87 kW-DC |
| Battery | 534.19 kW / 2,404.76 kWh | 507.71 kW / 2,127.92 kWh |
| REopt NPV | -$573,654.78 | -$521,171.62 |

Reproducible check script: `check_blind.py`, in this folder. It is read-only and takes about 20 s. Run it with `python3 check_blind.py [api_notebook_dir] [load_csv]`.

**Labeling rule used throughout:** "REopt default" means a value equal to REopt.jl v1.0.1's (or the API's) built-in default. That holds whether the server filled it in or the preset sent it explicitly. None of these are Gavin's assumptions. Gavin's assumptions are only the ones listed in the brief.

---

## Headline: independent NPV recomputation

| | Independent (Python, from results components) | NPV from REopt's own annual free cash flows | REopt reported `Financial.npv` | Workbook `Cash Flow!B57` (cached; same value when its formulas are re-evaluated in Python) |
|---|---|---|---|---|
| **A** | **-$573,651.17** | -$573,650.12 | **-$573,654.78** | **-$573,651.17** |
| **B** | **-$521,165.92** | -$521,165.71 | **-$521,171.62** | **-$521,165.92** |

The differences are $3.61 for A and $5.70 for B. Two things cause them:

- REopt rounds `year_one_export_benefit_before_tax` to whole dollars (`src/results/electric_tariff.jl` L73).
- Capex differs at the cent level (`lifecycle_*_capital_costs` vs size x cost).

How the independent NPV is built:

- **Formula:** NPV = LCC_BAU - LCC.
- **LCC:** capex + year-1 O&M x pwf_om + (year-1 bill - export credit) x pwf_e.
- **pwf_e = 14.820255:** the annuity of ((1.0166/1.0624)^t), t = 1..25.
- **pwf_om = 16.218549:** the annuity of ((1.025/1.0624)^t).
- **Source of the annuity formula:** `annuity()` in REopt.jl `src/core/utils.jl` L11-18, which assumes escalation starts in year 1. The factors are set up in `src/core/reopt_inputs.jl` L1128-1138. pwf_e uses the offtaker discount rate; pwf_om uses the owner discount rate.

---

## Findings, ranked by severity

### Critical
None. Every input that was sent matches Gavin's stated assumptions. The REopt NPV reproduces independently, and the workbook NPV is built from its components by formulas.

### High

**H1. The "worst-case" outage covers only one start hour. Both systems would fail the neighbouring windows, and for A the window is no longer the worst at the PV size REopt chose.**

- **What.** The outage step is correct: step 4262 is Wed 2018-06-27 13:00-19:00, the assumption as stated. But the window was chosen with `worst_case_outage.py` against a 792 kW PV reference, before sizing. I re-ranked every 6-hour window with:
  - REopt's own `PV.production_factor_series`;
  - the as-sized PV, times the levelization factor 0.95287 that REopt applies during outages;
  - the same metric as the script, sum of max(0, 0.925*load - PV).
- **Evidence for A (602 kW PV).**
  - Step 4262 needs 2,071 kWh from the battery. It ranks only #5.
  - Step **4284 (Thu 06-28 11:00-17:00)** needs **2,301 kWh** with a peak hourly shortfall of **578 kW**.
  - The battery can deliver at most 2,404.76 x 0.948 = **2,279 kWh**, at **534 kW**. It would leave load unserved on both energy and power.
  - Step 3732 (06-05 11:00) needs 538 kW, which is also more than 534 kW.
- **Evidence for B (801 kW PV).** Step 4262 is #1 on energy (1,875 kWh). But windows 4284, 4286 and 3732 need 527-529 kW, more than the **507.7 kW** inverter.
- **Evidence for both.** In the results, the outage SOC reaches exactly 0.000 in the last hour, and the battery kW equals the step-4262 peak shortfall (A: 534 kW vs 534 kW). In other words, the sizing just covers this one start time.
- **REopt.jl.** `add_min_hours_crit_ld_met_constraint` (`src/constraints/outage_constraints.jl` L52-58) applies only to the listed `outage_start_time_steps`. `add_dv_UnservedLoad_constraints` (L39-49) uses critical load at `tz+ts-1` (1-based) and PV x `levelization_factor`.
- **Fix (recommendation).** Either:
  - list several starts in `outage_start_time_steps`, for example 4262, 4284, 4286, 3732, 4260 (already drafted in the preset's `_meta.multi_outage_alternative`), with `min_resil_time_steps=6`; or
  - re-run `worst_case_outage.py` at the as-sized PV and rank windows by peak kW shortfall as well as energy.

  Report the resilience claim as "meets the Jun 27 13:00 window", not "meets the worst case", until this is done.

**H2. The financial basis is entirely REopt defaults, sent explicitly, and the commercial 6.24% discount rate is questionable for a tax-exempt school.**

- **What.** The preset sends these values, and each one equals the REopt.jl v1.0.1 default:
  - `offtaker/owner_discount_rate_fraction 0.0624`
  - `elec_cost_escalation_rate_fraction 0.0166`
  - `om_cost_escalation_rate_fraction 0.025`
  - `analysis_years 25`

  The defaults are in `src/core/financial.jl` L5-16, which reads `sector_dependent_defaults.json` for `Site.sector = "commercial/industrial"` (itself a **REopt default**; `src/core/site.jl` L13). In the preset these values sit beside Gavin's real assumptions with no "default" label. So the workbook's yellow cells (`Cash Flow!B3:B5`) look like project inputs.
- **Why it matters.** The NPV is very sensitive to the discount rate. Holding sizes and dispatch fixed (this is not a re-optimization):

  | Discount rate | NPV A | NPV B |
  |---|---|---|
  | 3% | +$31k | +$218k |
  | 4% | -$190k | -$52k |
  | 6.24% | -$574k | -$521k |

  REopt's IRR is 3.1% for A and 3.8% for B. 6.24% is a commercial cost of capital. A school district usually uses a municipal-borrowing or OMB-style rate.
- **Fix (recommendation).**
  - In the preset and workbook, label these four values "REopt default (commercial/industrial)".
  - Have Gavin choose a discount rate for a public, tax-exempt owner, and re-run the optimization. The table above is indicative only, because sizing would change.

### Medium

**M1. Battery O&M at 4%/yr of capex, $0 replacement and no degradation are all REopt v1.0.1 defaults, and together they are the largest lifecycle cost after capex.**

- **Evidence.**
  - Sent: `ElectricStorage.om_cost_fraction_of_installed_cost 0.04`, `replace_cost_per_kw/kwh/constant 0`, replacement years 10/10/10.
  - Server default: `model_degradation=false`.
  - All match `src/core/energy_storage/electric_storage.jl` L182-188 and L198.
  - O&M is applied as `pwf_om x 0.04 x ElectricStorageCapCost` (`src/core/reopt.jl` L434).
  - Battery O&M is $38,002/yr in A, a lifecycle present value of **$616,332** (65% of battery capex). In B it is $557,350. PV O&M is $175,777 (A) and $233,801 (B).
  - `replacements_present_cost_after_tax = 0`.
- **Why it matters.** With $0 replacement and no capacity fade, the 4% has to stand in for augmentation over 25 years. That is plausible under the ATB 2025 convention, but it is an assumption nobody on the project has made.
- **Fix (recommendation).** Label all of these "REopt default". Get a vendor O&M or augmentation quote, or run a sensitivity (for example 2.5% O&M plus an explicit year-10 or year-15 replacement).

**M2. About 66-74% of savings come from demand charges. That depends on perfect-foresight dispatch, an hourly model, and the URDB record representing PG demand billing correctly.**

- **Evidence.**
  - Year-1 demand savings are $111,284 (A, 74%) and $113,149 (B, 66%).
  - The grid peak falls from 788 kW to 179 kW (A) and 166 kW (B).
  - URDB record `69bdaaa62fd47e7aa2021d1b`: "Primary General Service (Schedule PG)", effective 2026-01-01. `tou_demand_rate_series` is non-zero in all 8,760 hours ($18.63 winter, $24.42 summer). So the demand charge is on the all-hours monthly maximum, plus a $5.79/kW facility charge. No ratchet or minimum is represented.
  - `dispatch_strategy "optimized"` (sent; equals the **REopt default**) means perfect foresight of load and PV for the whole year (`electric_storage.jl` docstring L219-221).
  - `time_steps_per_hour 1` (**REopt default**): demand is billed on hourly averages. Xcel bills on 15-minute intervals, and the 15-minute ComStock file exists but was not used.
- **Fix (recommendation).**
  - Check the PG tariff text for ratchets, minimum billing demand and the demand interval. The tariff is already flagged provisional.
  - Consider a 15-minute run (`time_steps_per_hour=4`, 35,040 loads), and/or derate demand savings, for example by comparing against `dispatch_strategy "peak_shaving_look_behind"` at fixed sizes.

**M3. Scenario B: REopt does not count the battery toward the 900 kW NEM limit, and B's combined export capability exceeds the 1,000 kW injection limit.**

- **Evidence.**
  - REopt.jl `src/constraints/electric_utility_constraints.jl` L79-86: "BESS can export but is not included in net_metering_limit_kw or interconnection_limit_kw". The NEM-size test sums only `dvSize` of PV, in kW-DC.
  - In B, PV is 800.9 kW-DC (about 667 kW-AC at DC:AC 1.2) and battery is 507.7 kW. That is about **1,175 kW of AC export capability**.
  - The actual peak hourly export is 623.8 kW. Annual exports (PV 185,444 + battery 184,376 kWh) **exactly equal** annual purchases (369,820 kWh). The NEM annual cap, constraint 9c at L30-43, is binding.
  - In A the battery cannot export. A's peak export is 466 kW.
- **Fix (recommendation).** Confirm whether Xcel CO counts storage inverter nameplate toward the NEM or interconnection limit. If it does, B needs either a battery export cap or a smaller system. The 1,000 kW limit is intentionally not applied (Gavin), so this is a heads-up, not an input error.

### Low

**L1. The export-credit mismatch is not only rounding, contrary to the workbook note.**

- **What.** Hourly exports x the hourly energy rate give $6,337.95 (A) and $23,025.58 (B). REopt reports `year_one_export_benefit_before_tax` = $6,332 and $23,003.
- **Cause.** With HiGHS, which is not in `INDICATOR_COMPATIBLE_SOLVERS` (`src/REopt.jl` L113), the NEM benefit is a free variable bounded by an inequality, `NEM_benefit >= pwf_e * sum(rate*export)` (`electric_utility_constraints.jl` L127-136). It is solved to `optimality_tolerance 0.001` (**REopt default**). So REopt slightly under-credits exports. Whole-dollar rounding in `results/electric_tariff.jl` L73 adds to this.
- **Effect.**
  - NPV understated by about $88 (A) and $335 (B).
  - Inside the workbook, `Monthly Y1!O16` (total savings, from the hourly computation) differs from `Summary!B22` (from REopt) by $5.95 and $22.58. `Monthly Y1!I19` shows this.
  - The note in `Cash Flow` and `Monthly Y1` ("REopt rounding") is inaccurate.
- **Fix (recommendation).** Reword the note: "REopt credits slightly less than hourly exports x rate (solver tolerance on the NEM benefit variable, plus rounding)".

**L2. "Year-1" labels: the dispatch and bills reflect levelized (degradation-averaged) PV, not year 1.**

- **What.** The PV dispatch series sum to 918,877 kWh (A), which is **0.95287** x the year-1 production of 964,327 kWh. This is REopt's `levelization_factor` (`src/core/utils.jl` L54-80, applied to every use of `dvRatedProduction`). B is the same at 0.95287.
- **Effect.**
  - `Monthly Y1`, `Dispatch 8760` ("Grid-connected year-1 dispatch") and the year-1 bill all describe an average-degradation year.
  - The `Cash Flow` yearly rows escalate that average-year saving, so year-by-year timing is smoothed: year 1 is understated and late years overstated. The NPV is unaffected (the levelization is built to make it exact), and the Summary labels production as "avg", which is correct.
- **Fix (recommendation).** Rename to "Representative year (REopt levelized PV, factor 0.953)", or add the note.

**L3. Workbook editable inputs: what changes and what doesn't.**

- **What.** The `Cash Flow` sheet says "Edit blue inputs". But changing sizes, rates or the discount rate does not re-run dispatch or sizing, and the bill savings stay fixed at REopt's optimum. The sheet also uses one discount rate (B3) for everything. REopt uses the owner rate for O&M and replacements and the offtaker rate for bills (`reopt_inputs.jl` L1128-1138); the two are equal today.
- **Fix (recommendation).** Add "what-if only; not a re-optimization". Either reference the owner discount rate separately or note that the sheet assumes owner = offtaker.

**L4. `run_preset.py --no-outage` is wrong for multi-outage presets.**

- **What.** It removes only `outage_start_time_step` and `outage_end_time_step`. For A and B the "_no_outage" variant would still send `outage_start_time_steps`, `outage_durations`, `outage_probabilities` and `Site.min_resil_time_steps`. It was not used for A or B, so this is latent.
- **Fix (recommendation).** Also pop the three multi-outage keys and set `Site.min_resil_time_steps = 0`.

**L5. Preset `_meta` text is stale and contradicts the payload, in both A and B.**

The `_meta` block says the following, all of which disagree with the payload:
- `assumptions_to_verify` describes steps 4283-4288 (Jun 28 10:00).
- It also says "Web 'Battery can net meter = Yes' mapped to ElectricStorage.can_net_meter" and "Third Party Ownership = Yes", whereas the payload has A `can_net_meter false` and `third_party_ownership false`.
- `decisions` says "with the single-outage form used here the 20% soc_min still applies", but these presets use the multi-outage form.

The payload itself is correct. **Fix (recommendation):** prune `_meta` so it describes the run as sent.

**L6. Outage starting SOC follows REopt's convention, which is conservative here.**

- **What.** REopt sets the islanded starting SOC to at most `dvStoredEnergy[tz]`, the grid-connected SOC at the *end* of the first outage hour (`add_MG_storage_dispatch_constraints`, `outage_constraints.jl` L319-323).
- **Evidence.** Implied outage start SOC is 0.908 (A) and 0.930 (B). The grid SOC at the end of step 4261 was 1.000 in both.
- **Effect.** The battery is credited with about 9% (A) and 7% (B) less energy than it physically had at 13:00. That is conservative: it slightly oversizes the battery for this window.
- **Fix (recommendation).** Info for the write-up. No input change is needed.

### Info

- **I1. Server-filled REopt defaults that matter** (from `inputs` in the results; not in the request; identical for A and B):
  - `PV.degradation_fraction 0.005`.
  - `PV.radius 0`, `production_factor_series []`: REopt calls PVWatts with TMY weather at 39.64679, -104.98093. The PV profile is TMY while the load is AMY 2018 (Buckley AFB), so cloudy-day coincidence is not captured.
  - `PV.inv_eff 0.96`, `gcr 0.4`.
  - `PV.can_wholesale true` and `can_export_beyond_nem_limit true`, but `ElectricTariff.wholesale_rate []` and `export_rate_beyond_net_metering_limit []` (both 0). So any export beyond NEM, or beyond annual purchases, earns $0. That is conservative against Xcel's avoided-cost payment for annual excess.
  - `ElectricStorage.can_wholesale false`, `can_export_beyond_nem_limit false`.
  - `ElectricUtility.interconnection_limit_kw 1e9` (consistent with "not applied").
  - `allow_simultaneous_export_import true`. There were 0 hours with both import and export in A and in B.
  - `Settings.add_soc_incentive true`: a small objective term that keeps SOC high (`reopt.jl` L571-575).
  - `Settings.optimality_tolerance 0.001`, `solver_name HiGHS`, `time_steps_per_hour 1`.
  - `Financial.value_of_lost_load_per_kwh 0.0` (the API default; REopt.jl's own struct default is 1.00, `financial.jl` L17). No effect, because `min_resil_time_steps` forces full service and `lifecycle_outage_cost = 0`.
  - `microgrid_upgrade_cost_fraction 0.0`.
  - `ElectricStorage.size_class 3`, chosen from load: max(788 - 134.6, 134.6) = 653 kW, which is in 400-10,000 (`electric_storage.jl` L752-783).
  - `optimize_soc_init_fraction false`.
  - `Site.sector "commercial/industrial"`.
- **I2. Values sent explicitly that equal REopt v1.0.1 defaults.** Label them "REopt default", not as assumptions.
  - PV `installed_cost_per_kw 1772` and `om_cost_per_kw 18`: Large Commercial class 3 average, `data/pv/pv_defaults.json`. With no explicit cost, REopt would use the same average (`pv.jl` `get_pv_cost_params`, STEP 2).
  - Battery `527 $/kW + 278 $/kWh`, constant 0: class 3, `data/energy_storage/electric_storage/electric_storage_defaults.json`.
  - Efficiencies 0.975/0.96/0.96, giving charge 0.948 and discharge 0.948 (`electric_storage.jl` L172-174, L195-196).
  - `soc_min_fraction 0.2`, `soc_init_fraction 0.5`, `soc_min_applies_during_outages false` (L205-207). The last one is also Gavin's decision.
  - O&M and replacement values (M1).
  - The financial rates (H2).
  - PV `losses 0.14`, `tilt 20`, `azimuth 180`, `dc_ac_ratio 1.2`, `array_type 1`, `module_type 0`, `kw_per_square_foot 0.01`, `location roof`.
  - `dispatch_strategy optimized`, `min_kw/min_kwh 0`, `min_duration_hours 0`.
- **I3. NEM credit basis.** REopt credits NEM exports at the hourly energy rate, $0.04076 off-peak and $0.08303 for 17:00-21:00, capped at annual purchases (`src/core/electric_tariff.jl` L306-343; constraint 9c). B's battery stores midday PV and exports it in the $0.08303 window. Confirm this matches Xcel CO's TOU net-metering netting.
- **I4. Repo vs shared folder.**
  - All runner, export and preset files and both workbooks are **byte-identical** between the PR 2 branch `claude/project-thread-jxk4yz` (head `3eba6c6`) and the shared folder: `excel_export.py`, `reopt_client.py`, `run_preset.py`, `worst_case_outage.py`, `requirements.txt`, the notebook, all presets and request JSONs, both `.xlsx`.
  - Only in the shared folder: `westlake_parity.py` and the four `*_results.json` (about 2.9 MB each). These are the primary evidence and are not in the repo, so a reviewer cannot reproduce from the PR alone.
  - `validation/agentA/reopt_a.py` and `agentB/reopt_b.py` differ only in host: `developer.nrel.gov` in the repo vs `developer.nlr.gov` (and an env override) in the shared folder.
- **I5.** The model treats the outage as a separate islanded scenario. The grid-connected dispatch and bills run through the outage hours unchanged. That is expected in the multi-outage form; see the `core_electric_utility.jl_337` warning in `messages`.

---

## Verified OK (with numbers)

**Inputs vs Gavin's assumptions (A and B):**
- **Load:**
  - 8,760 values; `inputs.ElectricLoad.loads_kw` equals the CSV hour by hour (max abs diff < 1e-6).
  - Sum **1,178,976.04 kWh**, peak 788.03 kW, `year 2018`.
  - The hourly CSV is the exact mean of the period-ending 15-minute ComStock series (max abs diff 1e-13), so hour h covers h:00-h+1:00.
  - Weekend days in the load fall on 2018 calendar Saturdays and Sundays (daily means Mon-Fri 3,492-3,694 kWh vs Sat/Sun 2,380/2,334 kWh), so the tariff's weekday alignment is right.
- **Critical load:** `critical_load_fraction 0.925`; `critical_load_series_kw` = 0.925 x load in every hour.
- **Outage:**
  - Multi-outage form only (single-outage keys `None`): `outage_start_time_steps [4262]`, `outage_durations [6]`, `outage_probabilities [1.0]`, `min_resil_time_steps 6`.
  - REopt steps are **1-based** (`src/core/electric_utility.jl` L60-63: "Outage indexing begins at 1"). Step 4262 is hour index 4261, which is **Wed 2018-06-27 13:00-19:00**.
  - The outage critical loads [582.6, 614.4, 624.6, 580.6, 114.8, 144.5] kW match 0.925 x load at steps 4262-4267.
  - The workbook `Summary` and `Dispatch 8760` sheets also label step 4262 as 2018-06-27 13:00, and the outage flag covers exactly 6 hours.
- **Battery during outage:** `soc_min_applies_during_outages false`. The outage SOC goes down to **0.000** (A: 0.759 -> 0.000; B: 0.801 -> 0.000), so draining below 20% is in effect. That is honored only in the multi-outage form (`outage_constraints.jl` L341).
- **Tax and incentives:** tax rates 0/0; PV and battery ITC 0; MACRS 0 years and 0 bonus for both; `third_party_ownership false`.
- **Tariff:** `urdb_label 69bdaaa62fd47e7aa2021d1b`, which resolves to Public Service Co of Colorado, "Primary General Service (Schedule PG)".
- **Limits:** `net_metering_limit_kw 900`; PV 602.1 kW (A) and 800.9 kW (B) are both under 900. The interconnection limit is not applied (1e9).
- **Scenario A:** battery `can_net_meter false`, `can_grid_charge true`. Battery export is 0 kWh; grid-to-battery is 85,038 kWh.
- **Scenario B:** battery `can_net_meter true`, `can_grid_charge false`. Grid-to-battery is 0 kWh; battery export is 184,376 kWh.
- **Presets vs requests:** each preset (minus `_meta`) is identical to its saved request (minus `loads_kw`). A and B differ only in the two battery flags.

**Results reconciliation:**
- **Capex:**
  - A: 602.1123 x 1,772 + 534.19 x 527 + 2,404.76 x 278 = $2,016,984 (REopt $2,016,983).
  - B: $2,278,267 (REopt $2,278,267).
- **Year-1 O&M:**
  - A: PV $10,838 + battery 4% x $950,041 = $48,839.68 (REopt $48,839.64).
  - B: $48,780.66.
- **Lifecycle O&M:** $792,108.70 (REopt $792,108.09) for A, $791,151.50 for B.
- **Lifecycle bill:** (bill - export) x pwf_e = $731,742.84 (REopt $731,747.73) for A, $418,932.45 (REopt $418,938.05) for B.
- **LCC:** LCC_BAU = $200,211.45 x 14.820255 = $2,967,184.77 (REopt $2,967,184.41). REopt LCC = capital + O&M + bill exactly, and NPV = LCC_BAU - LCC exactly.
- **Year-1 bill rebuilt from hourly grid purchases x hourly energy rate, and from monthly maximum grid kW x facility rate and x TOU demand rate:**
  - A: energy $18,128.24 (REopt $18,128.27); facility demand $5,601.60 (REopt $5,601.57); TOU demand $20,889.81 (REopt $20,889.68).
  - B: energy $15,556.91.
  - BAU energy cost $51,348.93 and BAU demand cost match. Fixed charge is $923.91/month.
- **Energy balance:** PV->load + battery->load + grid->load = load in every hour (max error 0.0014 kW). PV curtailment is 0.
- **PV dispatch:** total PV dispatch <= size x production factor x 0.95287 in every hour.
- **Battery SOC:**
  - Grid-connected SOC stays within [0.200, 1.000].
  - Recomputing SOC hour by hour from `soc_init 0.5` with charge and discharge efficiency 0.9479 reproduces `soc_series_fraction` (max error 0.001).
  - Charge and discharge never exceed the kW rating.
- **NEM:**
  - Annual export <= annual purchases. A: 147,703 <= 432,773 kWh. B: 369,820 = 369,820 (binding).
  - No hour has both import and export.
- **Outage balance:** critical load = PV->load + battery discharge + unserved in every outage hour. Unserved is 0. PV->load equals all available levelized PV.

**Workbook (`*.xlsx`, openpyxl with formulas and with cached values):**
- **The `Cash Flow` reconciliation is genuine, not a plug.**
  - All 26 x 11 body cells are formulas that reference labeled input cells.
  - Capex is in year 0 and undiscounted.
  - Bill savings and export credit are x (1 + 1.66%)^y from year 1, matching REopt's annuity with escalation in year 1.
  - O&M is per kW (PV) and 4% x battery capital (battery), x (1 + 2.5%)^y.
  - Replacements are a nominal amount in the replacement year x the discount factor. That matches REopt's `effective_cost`, which discounts replacements at the owner rate without escalation (`utils.jl` L116). Both are $0 here.
  - The discount factor is 1/(1.0624)^y.
  - Signs: costs are negative, savings positive.
  - REopt's NPV (`B23`) is used only in the comparison cell `B59`.
  - The cached `B57` (A -$573,651.17, B -$521,165.92) equals my Python re-evaluation of the sheet's formulas to the cent.
- **`Monthly Y1`:** BAU and system energy, demand and fixed costs per month match the REopt monthly series to $0.01. BAU total is $200,211.36 (fixed charge rounding: $11,086.92 vs $11,087). The export column matches the hourly computation.
- **`Dispatch 8760`:** load, PV->load, SOC, grid import and export match the results series in all 8,760 rows (max abs diff 6e-14).

---

## Reproducible check script

`check_blind.py` is in this folder. It is read-only, needs Python 3 with openpyxl, and reads only the primary files. It prints OK/FAIL per check, the list of server-filled defaults, the independent NPV, the bill rebuild, the energy and SOC balance, the outage checks, the workbook checks, the worst-case-window re-ranking (H1) and the discount sensitivity (H2).

The four expected FAIL lines are the export-credit and monthly-savings differences explained in L1. REopt.jl source was read from github.com/NREL/REopt.jl at tag v1.0.1.
