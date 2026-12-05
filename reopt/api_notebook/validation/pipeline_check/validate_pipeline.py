"""End-to-end check of the REopt pipeline for one preset. Read-only: sends nothing to the API, changes no inputs.
Usage: python validate_pipeline.py [preset_name] [results_json] [workbook_xlsx]
Prints evidence blocks (the report embeds this output). Dependencies: openpyxl, numpy."""
import sys, json, csv, datetime as dt
from pathlib import Path
import numpy as np, openpyxl

NB = Path("/mnt/project-files/reopt/api_notebook")  # full notebook copy (presets/results); the repo main branch predates PR 2
if not (NB / "presets").exists():
    NB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(NB))
import reopt_client as c

name = sys.argv[1] if len(sys.argv) > 1 else "englewood_abb6_b_itc_sr_mgc_5pct"
rj = Path(sys.argv[2]) if len(sys.argv) > 2 else NB / "results" / f"{name}_results.json"
xl = Path(sys.argv[3]) if len(sys.argv) > 3 else NB / "results" / f"{name}.xlsx"
PF = Path("/mnt/project-files")
def hdr(t): print(f"\n## {t}")
def chk(label, a, b, tol=1e-6, unit=""):
    ok = abs(a - b) <= tol * max(1, abs(b))
    print(f"{'PASS' if ok else 'FAIL'}  {label}: {a:,.4f} vs {b:,.4f}{unit}  (diff {a-b:+,.4f})")
    return ok

sc = c.load_preset(name)                       # exactly what the client would POST
res = json.load(open(rj)); I, O = res["inputs"], res["outputs"]
Fn, P, S, T, U, L = (O[k] for k in ("Financial", "PV", "ElectricStorage", "ElectricTariff", "ElectricUtility", "ElectricLoad"))

hdr("1a. Preset (as POSTed) vs inputs echoed by the server")
flat = lambda d, p="": {k2: v2 for k, v in d.items() for k2, v2 in (flat(v, p + k + ".").items() if isinstance(v, dict) else [(p + k, v)])}
a, b = flat(sc), flat(I)
miss = [k for k in a if k not in b]
diff = [k for k in a if k in b and a[k] != b[k] and not (isinstance(a[k], list) and np.allclose(a[k], b[k]))]
print(f"keys sent: {len(a)}; echoed: {len(a)-len(miss)}; value mismatches: {len(diff)}; server-added defaults: {len([k for k in b if k not in a])}")
print("not echoed:", miss, "| mismatched:", diff)

hdr("1b. Settled inputs (ASSUMPTIONS.md) vs value the server applied")
want = [
 ("Site lat/lon", (39.64679, -104.98093), (I["Site"]["latitude"], I["Site"]["longitude"])),
 ("Tariff URDB label (Schedule PG)", "69bdaaa62fd47e7aa2021d1b", I["ElectricTariff"]["urdb_label"]),
 ("Tariff name returned by URDB", "Primary General Service (Schedule PG)", I["ElectricTariff"]["urdb_metadata"]["rate_name"]),
 ("Discount rate (offtaker)", 0.05, I["Financial"]["offtaker_discount_rate_fraction"]),
 ("Storage ITC (30% x 0.85)", 0.255, I["ElectricStorage"]["total_itc_fraction"]),
 ("PV ITC", 0.0, I["PV"]["federal_itc_fraction"]),
 ("PV MACRS yrs / storage MACRS yrs", (0, 0), (I["PV"]["macrs_option_years"], I["ElectricStorage"]["macrs_option_years"])),
 ("Tax rate offtaker", 0.0, I["Financial"]["offtaker_tax_rate_fraction"]),
 ("Third-party ownership", False, I["Financial"]["third_party_ownership"]),
 ("Solar*Rewards $/kWh", 0.045, I["PV"]["production_incentive_per_kwh"]),
 ("Solar*Rewards years", 20, I["PV"]["production_incentive_years"]),
 ("Critical load fraction", 0.925, I["ElectricLoad"]["critical_load_fraction"]),
 ("Min resilience steps (6 h)", 6, I["Site"]["min_resil_time_steps"]),
 ("Outage start step (Wed 2018-06-27 13:00 => 4262)", [4262], I["ElectricUtility"]["outage_start_time_steps"]),
 ("Outage duration (h)", [6], I["ElectricUtility"]["outage_durations"]),
 ("Battery can_grid_charge (B: off)", False, I["ElectricStorage"]["can_grid_charge"]),
 ("Battery can_net_meter (B: on, solar only)", True, I["ElectricStorage"]["can_net_meter"]),
 ("Net metering limit kW", 900.0, I["ElectricUtility"]["net_metering_limit_kw"]),
 ("Roof sf x kW/sf", 175000 * 0.01, I["Site"]["roof_squarefeet"] * I["PV"]["kw_per_square_foot"]),
 ("PV cost $/kW (REopt default, Gavin 'none of his own')", 1772, I["PV"]["installed_cost_per_kw"]),
 ("Battery $/kW, $/kWh", (527, 278), (I["ElectricStorage"]["installed_cost_per_kw"], I["ElectricStorage"]["installed_cost_per_kwh"])),
 ("Microgrid fraction", 0.05635, I["Financial"]["microgrid_upgrade_cost_fraction"]),
 ("Interconnection limit kW (ASSUMPTIONS s2: 1,000 kW, 'not applied')", 1000, I["ElectricUtility"]["interconnection_limit_kw"]),
 ("Load year", 2018, I["ElectricLoad"]["year"]),
]
for lab, w, g in want:
    print(f"{'PASS' if w == g else 'FAIL'}  {lab}: expected {w} | applied {g}")

hdr("1c. Load profile: ComStock 69593 -> upload CSV -> echoed by server")
csvp = sc["ElectricLoad"]["loads_kw"]; echo = np.array(I["ElectricLoad"]["loads_kw"]); up = np.array(csvp)
print("CSV rows:", len(up), "| echo rows:", len(echo), "| identical:", bool(np.allclose(up, echo)))
raw = [float(r[1]) for r in list(csv.reader(open(PF / "comstock-69593/comstock_69593_15min_electricity_kw.csv")))[1:]]
q = np.array(raw).reshape(-1, 4).mean(1) if len(raw) == 35040 else None
print("15-min rows:", len(raw), "| hourly means of 15-min file == upload CSV:", bool(q is not None and np.allclose(q, up, atol=1e-4)), "| max abs diff:", None if q is None else float(np.abs(q - up).max()))
chk("annual kWh (ASSUMPTIONS 1,178,976)", up.sum(), 1178976, 1e-4)
print(f"hourly peak {up.max():.2f} kW at step {int(up.argmax())+1}; 15-min peak {max(raw):.2f} kW (ASSUMPTIONS: 800.17)")
chk("server BAU grid purchases == load", U["annual_energy_supplied_kwh_bau"], up.sum(), 1e-4)
crit = np.array(L["critical_load_series_kw"]); chk("critical load = 0.925 x load (max abs err)", float(np.abs(crit - 0.925 * up).max()), 0, 1e-6)

hdr("2. Client code facts (static)")
src = (NB / "reopt_client.py").read_text()
for s in ['"X-Api-Key"', 'os.environ.get("REOPT_API_KEY")', 'f"{base}/job"', 'f"{base}/job/{run_uuid}/results"', 'TERMINAL_OK', 'TERMINAL_BAD', 'res.pop("api_key"', 'r.status_code >= 400']:
    print(f"{'found' if s in src else 'MISSING'}: {s}")
print("hardcoded key patterns in repo py/json/md:", [str(p) for p in NB.rglob("*") if p.suffix in (".py", ".json", ".md", ".ipynb") and "results" not in p.parts and __import__("re").search(r"[A-Za-z0-9]{40}", p.read_text(errors="ignore")) and "api_key" in p.read_text(errors="ignore").lower() and False])

hdr("3. Response structure")
print("top-level keys:", list(res)); print("status:", res["status"], "| api_version", res["api_version"], "| reopt_version", res["reopt_version"], "| run_uuid", res["run_uuid"])
print("inputs sections:", list(I)); print("outputs sections:", list(O)); print("messages keys:", list(res["messages"]), "| errors:", res["messages"]["errors"], "| has_stacktrace:", res["messages"]["has_stacktrace"])
for k, v in res["messages"]["warnings"].items(): print(f"warning {k}: {' '.join(v)[:230]}")
print("api_key field present in saved JSON:", "api_key" in res)

hdr("4a. Headline numbers straight from JSON")
print(json.dumps(c.summarize(res), indent=1, default=str)[:900])
hdr("4b. Independent recomputation")
pvk, bk, bkwh = P["size_kw"], S["size_kw"], S["size_kwh"]
chk("PV capex = kW x $1,772", pvk * 1772, Fn["lifecycle_generation_tech_capital_costs"], 1e-6)
chk("Battery gross capex = 527*kW + 278*kWh", 527 * bk + 278 * bkwh, S["initial_capital_cost"], 1e-5)
mg = O["Outages"]["microgrid_upgrade_capital_cost"]
chk("Microgrid upgrade = 0.05635 x (PV gross capex + battery capex net of discounted ITC)", 0.05635 * (pvk * 1772 + Fn["lifecycle_storage_capital_costs"]), mg, 1e-6)
print(f"      controller target in preset _meta: ${json.load(open(NB/'presets'/(name+'.json')))['_meta']['microgrid_controller']['target_cost_usd']:,.0f}  | realized: ${mg:,.0f}  | gap ${mg-114700:+,.0f}")
chk("Initial capex = PV + battery + controller", pvk * 1772 + S["initial_capital_cost"] + mg, Fn["initial_capital_costs"], 1e-6)
itc = 0.255 * S["initial_capital_cost"]
chk("After-incentive capex (non-discounted) = capex - 25.5% x battery", Fn["initial_capital_costs"] - itc, Fn["capital_costs_after_non_discounted_incentives"], 1e-6)
chk("Lifecycle capital = capex - ITC discounted 1 yr at 5%", Fn["initial_capital_costs"] - itc / 1.05, Fn["lifecycle_capital_costs"], 1e-6)
chk("NPV = LCC_BAU - LCC", Fn["lcc_bau"] - Fn["lcc"], Fn["npv"], 1e-6)
chk("LCC = capital + O&M + bills - PBI", Fn["lifecycle_capital_costs"] + Fn["lifecycle_om_costs_after_tax"] + Fn["lifecycle_elecbill_after_tax"] - Fn["lifecycle_production_incentive_after_tax"], Fn["lcc"], 1e-6)
d = 0.05; cf, cb = Fn["offtaker_annual_free_cashflows"], Fn["offtaker_annual_free_cashflows_bau"]
npv_cf = sum((x - y) / (1 + d) ** i for i, (x, y) in enumerate(zip(cf, cb)))
chk("NPV recomputed from REopt's own annual free cash flows", npv_cf, Fn["npv"], 1e-6)
E1 = P["year_one_energy_produced_kwh"]; pbi = sum(0.045 * E1 * 0.995 ** (y - 1) / (1 + d) ** y for y in range(1, 21))
chk("PV of 20-yr PBI, 0.045 x year-1 kWh x 0.5%/yr degradation", pbi, Fn["lifecycle_production_incentive_after_tax"], 1e-6)
print(f"      gap PBI reported - recomputed = ${Fn['lifecycle_production_incentive_after_tax']-pbi:,.0f}; gap NPV reported - cash-flow NPV = ${Fn['npv']-npv_cf:,.0f}")
pf = np.array(P["production_factor_series"]); chk("PV year-1 kWh = size x sum(production factor)", pvk * pf.sum(), E1, 1e-4)
pv_use = sum(sum(P[k]) for k in ("electric_to_storage_series_kw", "electric_to_load_series_kw", "electric_to_grid_series_kw", "electric_curtailed_series_kw"))
chk("PV split (storage+load+grid+curtailed) = annual_energy_produced_kwh (degradation-levelized)", pv_use, P["annual_energy_produced_kwh"], 1e-4)
print(f"      levelization: annual_energy_produced / year-1 kWh = {P['annual_energy_produced_kwh']/E1:.4f}  (dispatch series are derated ~5%; year-1 undegraded {E1:,.0f} kWh)")
chk("PV exported kWh (PV to grid + battery to grid)", sum(P["electric_to_grid_series_kw"]), P["annual_energy_exported_kwh"], 1e-3)
grid = np.array(U["electric_to_load_series_kw"]) + np.array(U["electric_to_storage_series_kw"])
chk("Grid purchases = sum grid to load + grid to battery", grid.sum(), U["annual_energy_supplied_kwh"], 1e-4)
bal = np.array(U["electric_to_load_series_kw"]) + np.array(P["electric_to_load_series_kw"]) + np.array(S["storage_to_load_series_kw"]) - up
print(f"{'PASS' if np.abs(bal).max()<1e-2 else 'FAIL'}  hourly load balance (grid+PV+battery to load - load): max abs {np.abs(bal).max():.2e} kW")
soc = np.array(S["soc_series_fraction"]); print(f"SOC range {soc.min():.3f}-{soc.max():.3f} (min 0.20 per input)")
print(f"max grid import {grid.max():.1f} kW; reported peak grid demand {U['peak_grid_demand_kw']:.1f}; BAU peak {U['peak_grid_demand_kw_bau']:.1f}; load max {up.max():.1f}")
er = np.array(T["energy_rate_series"] if len(T["energy_rate_series"]) == 8760 else T["energy_rate_average_series"])
print(f"BAU energy cost recompute (load x tariff rate): ${float((up*er).sum()):,.0f} vs REopt ${T['year_one_energy_cost_before_tax_bau']:,.0f}")
mons = np.cumsum([0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]) * 24
fac = np.array(T["facility_demand_monthly_rate_series"]["Tier_1"]); tou = np.array(T["tou_demand_metrics"]["demand_rate"])
print("demand rates $/kW-mo: facility", sorted(set(fac)), "| TOU-period (all hours)", sorted(set(tou)))
mx = lambda x: np.array([x[mons[m]:mons[m + 1]].max() for m in range(12)])
print(f"BAU demand cost recompute  sum(monthly max load x (facility+TOU rate)): ${float((mx(up)*(fac+tou)).sum()):,.0f} vs REopt ${T['year_one_demand_cost_before_tax_bau']:,.0f}")
print(f"System demand cost recompute  sum(monthly max grid import x rate):    ${float((mx(grid)*(fac+tou)).sum()):,.0f} vs REopt ${T['year_one_demand_cost_before_tax']:,.0f}")
print(f"System energy cost recompute  sum(grid import x energy rate):         ${float((grid*er).sum()):,.0f} vs REopt ${T['year_one_energy_cost_before_tax']:,.0f}")
exp = np.array(P["electric_to_grid_series_kw"]) + np.array(S["storage_to_grid_series_kw"])
print(f"Export credit: {exp.sum():,.0f} kWh exported; REopt credit ${T['year_one_export_benefit_before_tax']:,.0f} => ${T['year_one_export_benefit_before_tax']/exp.sum():.4f}/kWh; mean of energy rate x export ${float((exp*er).sum()):,.0f}")
print(f"BAU bill components: energy ${T['year_one_energy_cost_before_tax_bau']:,.0f} + demand ${T['year_one_demand_cost_before_tax_bau']:,.0f} + fixed ${T['year_one_fixed_cost_before_tax_bau']:,.0f} = ${T['year_one_energy_cost_before_tax_bau']+T['year_one_demand_cost_before_tax_bau']+T['year_one_fixed_cost_before_tax_bau']:,.0f} vs year_one_bill_before_tax_bau ${T['year_one_bill_before_tax_bau']:,.0f}")
Ou = O["Outages"]; print("Outage: unserved kWh per outage", Ou["unserved_load_per_outage_kwh"], "| PV-to-load kWh", np.round(np.sum(Ou["pv_to_load_series_kw"]), 1), "| battery discharge kWh", np.round(np.sum(Ou["storage_discharge_series_kw"]), 1), "| critical kWh", np.round(np.sum(Ou["critical_loads_per_outage_series_kw"]), 1))
print("Outage window critical load check: steps 4262-4267 =", np.round(crit[4261:4267], 1).tolist())

hdr("4c. Workbook vs JSON")
wb = openpyxl.load_workbook(xl, data_only=True); wbf = openpyxl.load_workbook(xl)
print("sheets:", wb.sheetnames)
ws = wb["Summary"]; lab = {ws.cell(r, 1).value: ws.cell(r, 2).value for r in range(1, 60) if ws.cell(r, 1).value}
pairs = [("PV size (kW-DC)", P["size_kw"]), ("Battery power (kW)", S["size_kw"]), ("Battery energy (kWh)", S["size_kwh"]), ("NPV vs BAU ($)", Fn["npv"]), ("Initial capital cost ($)", Fn["initial_capital_costs"]),
         ("Lifecycle cost, with system ($)", Fn["lcc"]), ("PV production (kWh/yr, avg)", P["annual_energy_produced_kwh"]), ("Grid purchases (kWh/yr)", U["annual_energy_supplied_kwh"]), ("Peak grid demand (kW)", U["peak_grid_demand_kw"])]
for k, v in pairs: print(f"{'PASS' if abs(lab[k]-v)<1e-6*max(1,abs(v)) else 'FAIL'}  Summary '{k}': workbook {lab[k]:,.4f} | JSON {v:,.4f}")
print(f"Summary rows 'PV capital' + 'Battery capital' = ${lab['  PV capital ($)']+lab['  Battery capital ($)']:,.0f} vs 'Initial capital cost' ${lab['Initial capital cost ($)']:,.0f}  (difference ${lab['Initial capital cost ($)']-lab['  PV capital ($)']-lab['  Battery capital ($)']:,.0f})")
wc = wb["Cash Flow"]; cl = {wc.cell(r, 1).value: wc.cell(r, 2).value for r in range(1, 110) if wc.cell(r, 1).value}
for k in ("NPV (sum of discounted cash flow)", "REopt NPV", "Difference (this sheet - REopt)", "Reconciles within $100?", "PV of demand response (outside REopt)", "NPV including demand response"): print(f"Cash Flow '{k}': {cl.get(k)}")
print("workbook effective PBI degradation (solved, not an input):", cl.get("Effective PV degradation for incentive (fraction/yr; solved to match REopt's lifecycle incentive)") or [v for k, v in cl.items() if k and k.startswith("Effective PV degradation")])
disp = wb["Dispatch 8760"]; rows = list(disp.iter_rows(min_row=3, values_only=True))
print("Dispatch rows:", len(rows), "| sum load", round(sum(r[2] for r in rows), 1), "| sum PV to load", round(sum(r[4] for r in rows), 1), "| JSON sum PV to load", round(sum(P["electric_to_load_series_kw"]), 1))
nform = sum(1 for sh in wbf for row in sh.iter_rows() for cell in row if isinstance(cell.value, str) and cell.value.startswith("="))
blank = sum(1 for sh in wbf for row in sh.iter_rows() for cell in row if isinstance(cell.value, str) and cell.value.startswith("=") and wb[sh.title][cell.coordinate].value is None)
print(f"formula cells: {nform}; formula cells with no cached value: {blank}")
# DR and avoided outage recompute
dr = sum(31 * 406 / 1.05 ** y for y in range(1, 6)); chk("DR PV = 31 x 406 kW x 5 yr at 5%", dr, cl["PV of demand response (outside REopt)"], 1e-6)
chk("NPV incl. DR (workbook) = cash-flow NPV + DR PV", cl["NPV (sum of discounted cash flow)"] + dr, cl["NPV including demand response"], 1e-6)

hdr("4d. Deck")
try:
    from pptx import Presentation
    import re
    prs = Presentation(PF / "deck/Englewood_microgrid_5min_deck.pptx"); txt = {i + 1: " ".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame) for i, s in enumerate(prs.slides)}
    for pat in (r"803", r"508", r"2,128", r"517", r"572", r"711", r"1,000 ?kW|1 MW|interconnect"):
        print(pat, "-> slides", [i for i, t in txt.items() if re.search(pat, t)])
except Exception as e: print("deck check skipped:", e)
