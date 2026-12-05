# REopt pipeline end-to-end validation

Date: 2026-11-19. Baseline: preset `englewood_abb6_b_itc_sr_mgc_5pct`. No inputs or baseline numbers were changed.
Files in this folder: `validate_pipeline.py` (read-only checker), `validate_output.txt` (its full output), `live_run.py`, `live_http_log.json` (all 50 HTTP calls of the live run, key redacted), `live_run_summary.json`.

Code under test is the PR 2 notebook copy at `/mnt/project-files/reopt/api_notebook/` (same bytes as branch `claude/project-thread-ganb2k`). **`main` does not have it**: `main`'s `reopt_client.py` is the older version that puts the key in the URL (`params={"API_KEY": ...}`) and uses host `developer.nrel.gov`. Merge PR 2 before anyone uses `main`.

## Verdict

| Stage | Result |
|---|---|
| 1. Inputs | Correct. 65 of 65 preset keys echoed back by the server with identical values. 22 of 23 settled inputs match. One mismatch: the 1,000 kW interconnection limit is not applied (already logged in ASSUMPTIONS.md as "not applied"). |
| 2. API interaction | Correct. Live re-run of the baseline today (run `ab6a7e21-fc5c-4ca5-afc0-8a5fc875ed72`) reproduced PV 803.2011 kWdc, battery 507.71 kW / 2,127.92 kWh, NPV $517,048.36 to the cent. |
| 3. Response | JSON, `status: optimal`, no errors, `has_stacktrace: false`. Five warning groups, none affecting sizing or NPV. |
| 4. Use of the JSON | Capex, LCC, NPV identity, energy balances, bills, demand charges, workbook cells and deck figures all recompute. **One real discrepancy: REopt's reported NPV ($517,048) is $18,801 higher than the NPV implied by its own annual cash flows ($498,247).** The workbook hides it (details in 4.3). |

## Discrepancies, ranked

1. **NPV $517,048 vs $498,247 from REopt's own cash flows (gap $18,801).** The gap equals the gap in the Solar*Rewards production incentive: REopt reports its 20-year PV as $712,457, but 0.045 $/kWh x its own year-1 kWh x 0.5%/yr degradation, discounted at 5%, is $693,660 (gap $18,796). The workbook reconciles to REopt within $5 only because it solves a degradation of 0.158%/yr "to match REopt's lifecycle incentive" (input is 0.5%). The workbook's "Reconciles within $100? YES" is therefore by construction for this line. If the cash-flow view is right, headline NPV is about $498K and NPV with DR about $553K instead of $517K and $572K. Cause not confirmed (likely how REopt.jl levelizes production for the incentive term inside the optimization). Needs a decision from Gavin on which number the deck quotes.
2. **Deck says "1,000 kW interconnection limit" (slides 2 and 10); the run applies none.** Server applied `interconnection_limit_kw = 1e9`. In the saved dispatch the maximum hourly export is 623.8 kW (0 hours above 900 or 1,000 kW), so the limit would not have bound at hourly resolution. PV inverter about 667 kWac plus battery 508 kW is about 1,175 kW of export capability, which is the open flag already in ASSUMPTIONS.md.
3. **Export credit exceeds the with-system energy charge.** Annual exports equal annual imports exactly (366,670 kWh each, the net-metering cap binding). Battery-to-grid is 184,990 kWh/yr, more than direct PV export (181,679 kWh). Credit is $22,874 (about $0.0624/kWh) against with-system energy charges of $15,429, so about $7.4K/yr offsets demand and fixed charges. Months Feb, Apr, May, Oct export more than they import. ASSUMPTIONS.md describes Xcel's rule as monthly 1:1 kWh credit with year-end excess at AHIC; REopt's treatment is annual and applied to the whole bill. Not checked against the Xcel tariff text. Sensitivity worth running before this is presented as settled.
4. **Controller cost realized $116,856 vs $114,700 target (+$2,156, 1.9%).** The 0.05635 fraction was calibrated on the earlier `b_itc_sr` sizing; REopt applies it to PV gross capex plus battery capex net of discounted ITC (recomputed to $0.003 below). Sizing and NPV are as run; only the target label is off.
5. **Summary sheet capital rows do not add up.** PV $1,423,272 + Battery $650,480 = $2,073,752 versus Initial capital cost $2,399,253. The $325,501 difference is the controller ($116,856) plus the PV of the battery ITC netted inside the battery row ($208,645). The battery row is net of ITC while the total is gross. Headline unaffected. The Cash Flow note also prints the battery ITC as "26%" (format rounding of 25.5%).
6. **Saved baseline JSON has zeroed emissions.** The Cambium lookup failed in the saved run (warning `core_electric_utility.jl_284`), so CO2 and renewable-fraction outputs are zero. The live re-run's lookup succeeded. Emissions are not in the objective (`include_climate_in_objective: false`), so NPV and sizing are unaffected, but do not quote emissions from the saved file.
7. **No `_request.json` was saved for the `_5pct` run** (earlier presets have one). Section 1 therefore diffs the preset against the inputs the server echoed back, which is stronger evidence than a saved request copy.
8. **Preset load path is absolute** (`/mnt/project-files/comstock-69593/reopt_upload_69593_hourly_kw.csv`). `load_preset` works only where that mount exists; on Gavin's PC pass `load_csv=` explicitly.
9. **Client has no retry or backoff.** A 4xx/5xx during polling raises immediately (`get_results`). Memory notes already record rate-limit trouble when several runs poll at once. Unknown status strings (for example `Optimizing...`) keep polling, which is correct.

Informational: hourly peak 788.03 kW versus the 15-minute peak 800.17 kW used in ASSUMPTIONS and the deck (known hourly-vs-15-min caveat). Hourly means of the 15-minute file equal the upload CSV exactly.

---

## 1. Inputs

How the request is built (`reopt_client.py:110-134`): `load_preset()` reads `presets/<name>.json`, drops every top-level key starting with `_` (the `_meta` block), then injects `ElectricLoad.loads_kw` from the CSV named in `_meta.load_csv` and refuses anything other than 8,760 values. `submit()` posts that dict unchanged.

### 1a. Preset as posted versus inputs the server echoed back

```
keys sent: 65; echoed: 65; value mismatches: 0; server-added defaults: 138
```

Every key sent came back with the identical value (list values compared with `allclose`). The 138 added keys are REopt defaults (for example `Settings.solver_name = "HiGHS"`, `PV.degradation_fraction = 0.005`, `ElectricUtility.interconnection_limit_kw = 1e9`, `Settings.time_steps_per_hour = 1`). Source: `results/englewood_abb6_b_itc_sr_mgc_5pct_results.json`, `inputs`.

### 1b. Settled inputs (ASSUMPTIONS.md) versus value the server applied

```
PASS  Tariff URDB label (Schedule PG): 69bdaaa62fd47e7aa2021d1b | applied 69bdaaa62fd47e7aa2021d1b
PASS  Tariff name returned by URDB: Primary General Service (Schedule PG)
PASS  Discount rate (offtaker): 0.05 | applied 0.05
PASS  Storage ITC (30% x 0.85): 0.255 | applied 0.255
PASS  PV ITC: 0.0 | PV MACRS/storage MACRS: (0, 0) | tax rate 0.0 | third-party ownership False
PASS  Solar*Rewards $/kWh 0.045 | years 20
PASS  Critical load fraction 0.925 | min resilience steps 6 | outage start [4262] | duration [6]
PASS  Battery can_grid_charge False | can_net_meter True | net metering limit 900 kW
PASS  PV $1,772/kW | battery $527/kW + $278/kWh | microgrid fraction 0.05635 | load year 2018
FAIL  Interconnection limit kW (ASSUMPTIONS s2: 1,000 kW, "not applied"): expected 1000 | applied 1000000000.0
```

(Full list of 23 checks in `validate_output.txt`.) Time step 4262 is Wed 2018-06-27 13:00, matching the documented worst-case window.

### 1c. Load profile: ComStock 69593 to upload CSV to server

```
CSV rows: 8760 | echo rows: 8760 | identical: True
15-min rows: 35040 | hourly means of 15-min file == upload CSV: True | max abs diff: 0.0
PASS  annual kWh (ASSUMPTIONS 1,178,976): 1,178,976.0408
hourly peak 788.03 kW at step 4288; 15-min peak 800.17 kW (ASSUMPTIONS: 800.17)
PASS  server BAU grid purchases == load: 1,178,976.0400
PASS  critical load = 0.925 x load (max abs err): 0.0000
```

## 2. API interaction

Code (`reopt_client.py`):

```python
BASE = os.environ.get("REOPT_BASE_URL", "https://developer.nlr.gov/api/reopt/stable")   # :6
TERMINAL_OK = {"optimal"}                                                                # :7
TERMINAL_BAD = {"error", "infeasible", "timed-out", "timed out", "unbounded"}            # :8
headers = {**kw.pop("headers", {}), "X-Api-Key": _key()}                                 # :30 key in header, not URL
r = _request("POST", f"{base}/job", json=scenario, timeout=120)                          # :39 submit
body["run_uuid"]                                                                         # :45 returned id
r = _request("GET", f"{base}/job/{run_uuid}/results", timeout=120)                       # :49 poll/fetch
res.pop("api_key", None)                                                                 # :53 strip echoed key
```

Key handling: `_key()` reads `os.environ["REOPT_API_KEY"]` only and raises if absent; `_mask()` redacts the key from any raised error text; `get_results` deletes the `api_key` field the API echoes back. Checks: no `api_key` field in the saved baseline JSON, and no key-like string in the validation folder.

Status handling in `poll()`: `optimal` returns; any status in `TERMINAL_BAD` raises with the API `messages`; anything else (including `Optimizing...`) keeps polling every 5 s until a 1,800 s timeout.

### Live run (today, same preset, sent through the same client functions)

The run used the preset exactly as saved. Environment had the key as `REOPT_API_KEY` and outbound access to `developer.nlr.gov` (the old `developer.nrel.gov` host is blocked here, which the client no longer uses).

```
POST  https://developer.nlr.gov/api/reopt/stable/job          -> 201 application/json  (52 bytes: {"run_uuid": ...})
GET   .../job/ab6a7e21-fc5c-4ca5-afc0-8a5fc875ed72/results    -> 200, status "Optimizing..." x48 (133 KB each)
GET   .../results                                             -> 200, status "optimal" (2.03 MB)
50 HTTP calls: POST 201 x1, GET 200 x49. Elapsed 536.7 s (about 9 minutes).
```

Request headers in the log: `{'X-Api-Key': '<redacted>'}` only. Live versus saved baseline (run `b4a643f6-47b0-4b24-b242-b75b190f1c52`, created 2026-11-18):

| | Saved | Live |
|---|---|---|
| PV kWdc | 803.2011 | 803.2011 |
| Battery kW / kWh | 507.71 / 2,127.92 | 507.71 / 2,127.92 |
| NPV | 517,048.36 | 517,048.36 |
| Initial capex | 2,399,253.0328 | 2,399,253.0328 |
| LCC | 2,860,917.7116 | 2,860,917.7116 |

Across 266 output fields only 18 differ, all Cambium emissions/renewable-fraction fields (the saved run's lookup failed and produced zeros; the live one succeeded). Inputs differ only in the two Cambium series. The pipeline is reproducible.

## 3. Response

`Content-Type: application/json`. Top-level keys:

```
['run_uuid', 'api_version', 'user_uuid', 'webtool_uuid', 'job_type', 'status', 'created', 'reopt_version', 'portfolio_uuid', 'inputs', 'outputs', 'messages']
status: optimal | api_version 3 | reopt_version 1.0.1
inputs : Financial, ElectricLoad, Site, Settings, PV, ElectricTariff, ElectricUtility, ElectricStorage
outputs: Financial, ElectricTariff, ElectricUtility, ElectricLoad, Site, PV, ElectricStorage, Outages
messages: errors {} | warnings (below) | has_stacktrace False
```

Keys the pipeline reads (`reopt_client.summarize`, `excel_export.export`): `outputs.PV.size_kw`, `outputs.ElectricStorage.size_kw/size_kwh`, `outputs.Financial.{npv,lcc,lcc_bau,initial_capital_costs,lifecycle_*,offtaker_annual_free_cashflows}`, `outputs.ElectricTariff.{year_one_*,monthly_*,energy_rate_series}`, `outputs.ElectricUtility.*`, the 8,760-length dispatch series in `PV`, `ElectricStorage`, `ElectricUtility`, `ElectricLoad`, and `outputs.Outages.*` for the islanded window.

Warnings in the saved baseline (none is an error):

| Source | Text | Effect |
|---|---|---|
| `core_electric_utility.jl_284` | Could not look up Cambium CO2 / renewable fraction profile; factors set to zero | Emissions outputs zeroed in the saved file only; none in the objective |
| `core_reopt.jl_363` | Adding binary variables to model production-based incentives | Explains the slow solve (Solar*Rewards) |
| `core_reopt.jl_745` | Adding binary variable to model outages | Same |
| `constraints_electric_utility_constraints.jl_73` | Binary for net metering choice | Same |
| `core_electric_utility.jl_337` | Stochastic outage modeling: emissions/RE calculations do not consider outages | Informational |

## 4. Use of the JSON

### 4.1 Headline numbers straight from the response

```
pv_kw 803.2011 | batt_kw 507.71 | batt_kwh 2127.92 | npv 517048.36 | capex 2399253.0328 | lcc 2860917.7116
```

### 4.2 Independent recomputation from the raw JSON

```
PASS  PV capex = kW x $1,772:                       1,423,272.3492 vs 1,423,272.3240
PASS  Battery gross capex = 527*kW + 278*kWh:         859,124.9300 vs   859,124.9300
PASS  Microgrid upgrade = 0.05635 x (PV gross + battery net of discounted ITC): 116,855.9533 vs 116,855.9564
PASS  Initial capex = PV + battery + controller:    2,399,253.2356 vs 2,399,253.0328
PASS  After-incentive capex = capex - 25.5% x battery: 2,180,176.1757 vs 2,180,176.1757
PASS  Lifecycle capital = capex - ITC discounted 1 yr at 5%: 2,190,608.4069 vs 2,190,608.4258
PASS  NPV = LCC_BAU - LCC:                            517,048.3573 vs 517,048.3600
PASS  LCC = capital + O&M + bills - PBI:            2,860,917.7116 vs 2,860,917.7116
PASS  PV year-1 kWh = size x sum(production factor): 1,286,385.2700 vs 1,286,385.0000
PASS  PV split (storage+load+grid+curtailed) = annual_energy_produced_kwh: 1,222,198.7230 vs 1,222,198.4800
PASS  Grid purchases = grid-to-load + grid-to-battery:  366,669.7400 vs 366,669.6400
PASS  Hourly load balance (grid+PV+battery - load): max abs 1.4e-03 kW
PASS  Peak grid demand = max grid import: 166.4 kW
PASS  BAU energy cost = sum(load x tariff rate):       $51,349 vs $51,349
PASS  BAU demand cost = sum(monthly max x ($5.79 + TOU rate)): $137,776 vs $137,776
PASS  System demand cost (monthly max grid import):    $24,627 vs $24,627
PASS  System energy cost (grid import x energy rate):  $15,429 vs $15,429
PASS  BAU bill = energy + demand + fixed: $51,349 + $137,776 + $11,087 = $200,211
Outage 2018-06-27 13:00-19:00: critical 2,661.5 kWh served by PV 786.0 + battery 1,875.5 kWh; unserved 0.0 kWh
```

PV dispatch series are degradation-levelized (annual sum 1,222,198 kWh = 0.9501 x the undegraded year-1 1,286,385 kWh), as ASSUMPTIONS.md notes.

### 4.3 Where the recomputation fails

```
FAIL  NPV recomputed from REopt's own annual free cash flows: 498,247.4271 vs 517,048.3600  (diff -18,800.9329)
FAIL  PV of 20-yr PBI, 0.045 x year-1 kWh x 0.5%/yr degradation: 693,660.4726 vs 712,456.7991  (diff -18,796.3265)
```

Arithmetic: `sum((cf[i] - bau[i]) / 1.05**i)` over `offtaker_annual_free_cashflows` and `_bau` gives $498,247. The reported `lcc_bau - lcc = $517,048` is internally consistent with the component line items (row "LCC = capital + O&M + bills - PBI" passes), so the inconsistency sits inside REopt between the PBI value in the objective ($712,457) and the PBI embedded in the cash-flow lists ($693,660, which equals the plain degraded calculation). The workbook's Cash Flow sheet solves `Effective PV degradation = 0.001583` to close this (`excel_export._eff_deg`), giving NPV $517,043 and "Reconciles YES".

### 4.4 Workbook versus JSON

```
PASS  Summary PV size 803.2011 | Battery 507.7100 kW | 2,127.9200 kWh | NPV 517,048.36 | Initial capex 2,399,253.03 | LCC 2,860,917.71
PASS  PV production 1,222,198.48 | Grid purchases 366,669.64 | Peak grid demand 166.398
Cash Flow NPV (sum of discounted cash flow): 517,043.21 | REopt NPV 517,048.36 | difference -5.15
PV of demand response (31 $/kW-yr x 406 kW x 5 yr at 5%): 54,490.79 (recomputed 54,490.7934)
NPV including demand response: 571,534.00 (= 517,043.21 + 54,490.79)
Dispatch 8760: 8,760 rows; sum load 1,178,976.0; sum PV-to-load 608,463.1 (JSON 608,463.1)
formula cells: 550; formula cells with no cached value: 0
```

Cached values are present (the workbook opens with numbers, not blanks). Workbook NPV including DR is $571,534; if the cash-flow NPV of $498,247 is used instead it is $552,738.

### 4.5 Deck

Slides 2, 6, 9, 10 carry 803 kWdc and 508 kW / 2,128 kWh; slide 6 carries "$2.4M capital cost" (2,399,253), "11.5 yr simple payback" (REopt `simple_payback_years` 11.47), "$172k year-1 bill savings" (workbook 171,943) and the $572K NPV including DR. Slide 22 carries $711K (NPV incl. DR and avoided outage). The raw REopt NPV $517K does not appear in the deck text. Slides 2 and 10 state a 1,000 kW interconnection limit (discrepancy 2).

## Reproduce

```
python3 -I reopt/api_notebook/validation/pipeline_check/validate_pipeline.py [preset] [results_json] [workbook_xlsx]
REOPT_API_KEY=... python3 -I live_run.py <output_dir>   # live re-run, key from env only
```
