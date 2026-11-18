# REopt hosted API from Python: approach notes

**Status: context only.** Not wired into SEEDS. REopt defaults are never adopted into the DIY model (standing rule). No live API call was made; no API key was used.

**Source reliability**
- Endpoint list/flow: from the REopt-Analysis-Scripts wiki "4. API endpoints" page (read via a mirror) and the NREL developer rate-limits page.
- Gavin's linked page ("2. Run analyses using the API") could NOT be read: github.com returned 403 from this sandbox and WebFetch was rate-limited. Re-read it directly before relying on this.
- Input field names below are from memory of REopt v3 (mirrors REopt.jl). Verify against `GET /stable/help`.

## 1. How it works
- Root: `https://developer.nrel.gov/api/reopt` (NREL is now NatLabRockies/NLR; the developer-portal domain may have moved. Verify the current host and key signup URL).
- Use `/stable/` (points to v3).
- Auth: `?API_KEY=<key>` query parameter. `DEMO_KEY` exists but has much lower limits. Free personal key from the developer portal.
- Rate limit: default 1,000 requests/hour per key (NREL standard; contact them for more).
- Flow:
  1. `POST /stable/job?API_KEY=...` with scenario JSON → returns `run_uuid` (or input validation errors/warnings).
  2. Poll `GET /stable/job/<run_uuid>/results` until `status` is `optimal` (or an error status).
  3. Optional: `GET /stable/job/<run_uuid>/proforma` (Excel).
  4. Optional: `POST /stable/erp` with `reopt_run_uuid` and overrides (Outage, Generator, ElectricStorage, PV sizes), then `GET /stable/erp/<erp_run_uuid>/results` for resilience metrics.
- Helper endpoints: `/help` (all inputs, limits, dependencies), `/invalid_urdb`, `/annual_kwh`, `/simulated_load`, `/emissions_profile`, `/generator_efficiency`, `/chp_defaults`, `/user/<uuid>/summary`.
- No Julia install needed; Python only needs `requests`.

## 2. Inputs (JSON, sections mirror REopt.jl)
Verify names via `/help`.
- Custom load: `ElectricLoad.loads_kw` (8760 or 15-min-resolution list; `year`; `critical_loads_kw` for custom critical load).
- Custom tariff: `ElectricTariff` with URDB label, or custom energy/demand rates (`tou_energy_rates_per_kwh`, `monthly_demand_rates`, `urdb_response`, blended rates).
- Costs: `PV.installed_cost_per_kw`, `om_cost_per_kw`; `ElectricStorage.installed_cost_per_kw`, `installed_cost_per_kwh`, replacement/inverter costs; bounds via `min_kw`/`max_kw`/`min_kwh`/`max_kwh`.
- Finance/incentives: `Financial` (discount rate, analysis years, tax rates, escalation) and per-tech `federal_itc_fraction`, MACRS, rebates. Can be zeroed out.
- Resilience: `ElectricUtility.outage_start_time_step`, `outage_end_time_step` (or multiple outage windows), `Site.min_resil_time_steps`, and ERP overrides.
- Overriding defaults: any default can be overwritten by passing the field explicitly. Defaults only fill fields you omit, so a fully specified scenario avoids them. Check the returned `inputs` echo to confirm nothing defaulted silently.

## 3. Outputs
- `outputs`: `PV.size_kw`, `ElectricStorage.size_kw/size_kwh`, hourly dispatch (to load, to grid, to battery), SOC, grid purchases, `ElectricTariff` costs (energy/demand), `Financial` (NPV, capex, LCC, payback, IRR), `Outages` results when outage inputs are given, emissions.
- `messages` with warnings/errors, and an echo of inputs (including applied defaults).
- Proforma Excel; ERP survivability probabilities.

## 4. Limitations
- Black-box formulation: cannot add custom constraints (e.g. Gavin's "6 h critical load via EITHER solar OR battery" logic). Only REopt's built-in outage/min-resilience constraints.
- Can't change objective (it minimizes lifecycle cost).
- Data (load, location, tariff) is sent to an external government-hosted service. Check what is acceptable for project data before any call.
- Rate limits, queue time, model/version changes under `/stable/`, and size limits on inputs. Pin a version path for reproducibility.
- Results depend on the REopt formulation; useful as a benchmark only, if Gavin asks.

## 5. Minimal Python example (not run)
```python
import os, time, requests

BASE = "https://developer.nrel.gov/api/reopt/stable"   # verify host
KEY = os.environ["REOPT_API_KEY"]                      # never hardcode

scenario = {
    "Site": {"latitude": 39.65, "longitude": -104.98},  # placeholder
    "ElectricLoad": {"loads_kw": load_8760, "year": 2017},  # your list
    "ElectricTariff": {"urdb_label": "<label>"},        # or custom rates
    "PV": {"installed_cost_per_kw": ..., "federal_itc_fraction": 0.0},
    "ElectricStorage": {"installed_cost_per_kw": ..., "installed_cost_per_kwh": ...},
}

r = requests.post(f"{BASE}/job", params={"API_KEY": KEY}, json=scenario, timeout=60)
r.raise_for_status()
uuid = r.json()["run_uuid"]

while True:
    res = requests.get(f"{BASE}/job/{uuid}/results", params={"API_KEY": KEY}, timeout=60).json()
    status = res.get("status")
    if status and status != "Optimizing...":
        break
    time.sleep(5)

print(status, res["outputs"]["PV"]["size_kw"], res["outputs"]["ElectricStorage"]["size_kw"])
```
(Status strings for in-progress vs. done are from memory; confirm.)

## 6. Alternatives
- REopt.jl local (Julia): same model, no rate limits or external data, can inspect/modify the JuMP model.
- Python wrapper `reoptpy`-style/`REopt-Analysis-Scripts` batch tools wrap the same API.

## 7. Open items for Gavin
- Whether to use the API at all (needs a free key and approval to send project data).
- Re-read the wiki page I couldn't access.
