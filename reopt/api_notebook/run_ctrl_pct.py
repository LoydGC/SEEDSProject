"""Microgrid controller cost as a % of TOTAL project cost, via REopt API (fixed-point on Financial.microgrid_upgrade_cost_fraction).

Usage: REOPT_API_KEY=... python run_ctrl_pct.py <base_preset> <pct e.g. 0.07> [seed_results.json]

Definition (Gavin 2026-12-04, NREL TP-5D00-67821 Sec 3.3.1): controller = r x total project cost, so
  controller = r/(1-r) x K_gross,  K_gross = PV kWdc x installed $/kW (preset base, excl. Solar*Rewards deposit)
                                              + battery kW x $/kW + kWh x $/kWh   (gross, before any incentive)
REopt applies microgrid_upgrade_cost_fraction f to *net present* PV+storage capex
  K_net = lifecycle_generation_tech_capital_costs + lifecycle_storage_capital_costs (verified: f x K_net == lifecycle_MG_upgrade_and_fuel_cost)
so f = controller_target / K_net. Both depend on the optimal sizes, so iterate f from a seed solution until the realized
share is within 0.05 percentage points of r. Controller is not ITC-eligible (same as the $155k/MW preset)."""
import sys, json, copy
from pathlib import Path
import reopt_client as c
import excel_export

base, r = sys.argv[1], float(sys.argv[2])
here = Path(__file__).parent
pdir, out = here / "presets", here / "results"
tag = f"ctrl{r*100:g}pct".replace(".", "p")
name = f"{base}_{tag}"
seed = json.load(open(sys.argv[3] if len(sys.argv) > 3 else Path("/mnt/project-files/reopt/api_notebook/results") / f"{base}_results.json"))
PV_COST_BASE = 1772.0  # PV.installed_cost_per_kw before deposit adder; deposit is not project capex
raw = json.load(open(pdir / f"{base}.json"))
st = raw["ElectricStorage"]


def sizes(res):
    o = res["outputs"]
    return o["PV"]["size_kw"], o["ElectricStorage"]["size_kw"], o["ElectricStorage"]["size_kwh"]


def gross(pv, kw, kwh):
    return pv * PV_COST_BASE + kw * st["installed_cost_per_kw"] + kwh * st["installed_cost_per_kwh"] + st.get("installed_cost_constant", 0)


def net(res):
    f = res["outputs"]["Financial"]
    return f["lifecycle_generation_tech_capital_costs"] + f["lifecycle_storage_capital_costs"]


def fraction(res):
    return r / (1 - r) * gross(*sizes(res)) / net(res)


log, res, f = [], seed, None
for it in range(1, 7):
    f = fraction(res)
    sc = c.load_preset(base)
    sc["Financial"]["microgrid_upgrade_cost_fraction"] = round(f, 6)
    u = c.submit(sc)
    print(f"[{name}] iter {it}: f={f:.6f} run {u}", flush=True)
    res = c.poll(u, interval=20)
    o = res["outputs"]; fin = o["Financial"]
    ctrl = fin["lifecycle_MG_upgrade_and_fuel_cost"]
    g = gross(*sizes(res))
    share = ctrl / (g + ctrl)
    row = dict(iter=it, fraction=round(f, 6), run_uuid=u, pv_kw=sizes(res)[0], batt_kw=sizes(res)[1], batt_kwh=sizes(res)[2],
               gross_pv_storage=g, net_basis=net(res), controller=ctrl, share_of_total=share, npv=fin["npv"])
    log.append(row)
    print(json.dumps(row), flush=True)
    if abs(share - r) < 0.0005 and it >= 1 and (it == 1 or abs(row["fraction"] - log[-2]["fraction"]) / log[-2]["fraction"] < 0.02):
        break
else:
    print("WARNING: not converged", flush=True)

# write converged preset + outputs
p = copy.deepcopy(raw)
p["Financial"]["microgrid_upgrade_cost_fraction"] = round(f, 6)
m = p["_meta"]
m["name"] = name
m["description"] = f"{base} with microgrid controller = {r:.1%} of total project cost (NREL TP-5D00-67821 Sec 3.3.1) instead of $155k/MW x 0.74 MW. Only the controller cost changed."
m["changes_vs_" + base] = [f"Financial.microgrid_upgrade_cost_fraction {raw['Financial']['microgrid_upgrade_cost_fraction']} -> {round(f,6)}"]
m["microgrid_controller"] = {
    "pct_of_total_cost": r, "reopt_fraction": round(f, 6),
    "realized_cost_usd": ctrl, "realized_share_of_total": share,
    "source": "NREL Microgrid Cost Study, Phase I (Sec. 3.3.1, pp. 26-27): controller cost as % of total cost, range 0.5%-21%, median 7%, n=21 of 80 projects: https://docs.nlr.gov/docs/fy19osti/67821.pdf",
    "method": "controller = r/(1-r) x gross PV+storage capex (before incentives, excl. S*R deposit); REopt fraction f applies to net-present PV+storage capex, so f = target / K_net; fixed-point iterated on the optimal sizes (see results/<name>_iterations.json).",
    "itc": "Not ITC-eligible (unchanged from the $155k/MW preset)"}
(pdir / f"{name}.json").write_text(json.dumps(p, indent=1))
req = copy.deepcopy(c.load_preset(name)); req["ElectricLoad"]["loads_kw"] = f"<{len(req['ElectricLoad']['loads_kw'])} values>"
(out / f"{name}_request.json").write_text(json.dumps(req, indent=2))
(out / f"{name}_results.json").write_text(json.dumps(res, indent=1))
(out / f"{name}_iterations.json").write_text(json.dumps(log, indent=2))
excel_export.export(res, str(out / f"{name}.xlsx"), name, notes=p["_meta"])
print("DONE", name, json.dumps(log[-1]), flush=True)
