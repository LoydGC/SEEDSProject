#!/usr/bin/env python3
"""Blind, independent validation of the Englewood abb6 REopt API study (Scenarios A and B).

Reads only primary sources: request JSONs, results JSONs, presets, the load CSV, and the
Excel workbooks (formulas via openpyxl data_only=False, cached values via data_only=True).
Read-only: never writes to any input file. Prints a findings log to stdout.

Usage:  python3 check_blind.py [api_notebook_dir] [load_csv]
Defaults: /mnt/project-files/reopt/api_notebook/  and
          /mnt/project-files/comstock-69593/reopt_upload_69593_hourly_kw.csv
"""
import csv, json, sys, datetime as dt
from pathlib import Path
import openpyxl

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/reopt/api_notebook/")
LOAD_CSV = sys.argv[2] if len(sys.argv) > 2 else "/mnt/project-files/comstock-69593/reopt_upload_69593_hourly_kw.csv"
RUNS = {"A": "englewood_abb6_corrected_multi", "B": "englewood_abb6_scenario_b"}
TOL = 1e-3
issues = []


def chk(cond, label, detail=""):
    print(("  OK   " if cond else "  FAIL ") + label + (f"  [{detail}]" if detail else ""))
    if not cond:
        issues.append(label + " " + detail)
    return cond


def pwf(years, esc, disc):
    """REopt annuity factor: sum_{t=1..n} ((1+esc)/(1+disc))^t  (REopt.jl src/core/utils.jl annuity)."""
    return sum(((1 + esc) / (1 + disc)) ** t for t in range(1, years + 1))


load_csv = [float(r[0]) for r in csv.reader(open(LOAD_CSV)) if r]
print(f"Load CSV: {len(load_csv)} values, sum {sum(load_csv):,.3f} kWh, peak {max(load_csv):.3f} kW")

summary = {}
for tag, name in RUNS.items():
    print(f"\n==================== Scenario {tag}: {name} ====================")
    req = json.loads((ROOT / "results" / f"{name}_request.json").read_text())
    pre = json.loads((ROOT / "presets" / f"{name}.json").read_text())
    res = json.loads((ROOT / "results" / f"{name}_results.json").read_text())
    I, O = res["inputs"], res["outputs"]
    print(f"run_uuid {res['run_uuid']}  status {res['status']}  reopt_version {res.get('reopt_version')}  api_version {res.get('api_version')}")

    # ---------- 0. preset == request (minus _meta and loads) ----------
    pre_sc = {k: v for k, v in pre.items() if not k.startswith("_")}
    req_cmp = json.loads(json.dumps(req)); req_cmp["ElectricLoad"].pop("loads_kw", None)
    chk(pre_sc == req_cmp, "preset (minus _meta) identical to saved request (minus loads_kw)")

    # ---------- 1. inputs vs Gavin's assumptions ----------
    print("-- inputs")
    L = I["ElectricLoad"]
    chk(len(L["loads_kw"]) == 8760, "8760 loads echoed")
    chk(max(abs(a - b) for a, b in zip(L["loads_kw"], load_csv)) < 1e-6, "echoed loads_kw == CSV hour by hour")
    chk(abs(sum(L["loads_kw"]) - 1178976) < 1, "annual load 1,178,976 kWh", f"{sum(L['loads_kw']):,.3f}")
    chk(L["year"] == 2018, "ElectricLoad.year 2018", str(L["year"]))
    chk(L["critical_load_fraction"] == 0.925, "critical_load_fraction 0.925")
    crit = O["ElectricLoad"]["critical_load_series_kw"]
    chk(max(abs(c - 0.925 * l) for c, l in zip(crit, L["loads_kw"])) < 1e-6, "critical load series == 0.925 x load")
    U = I["ElectricUtility"]
    chk(U.get("outage_start_time_step") is None and U.get("outage_end_time_step") is None, "single-outage keys absent (multi-outage form only)")
    chk(U["outage_start_time_steps"] == [4262] and U["outage_durations"] == [6] and U["outage_probabilities"] == [1.0],
        "outage_start_time_steps [4262], durations [6], prob [1.0]")
    # REopt.jl time steps are 1-indexed: step k covers hour (k-1)..k (electric_utility.jl docstring "Outage indexing begins at 1")
    st = U["outage_start_time_steps"][0]
    t0 = dt.datetime(2018, 1, 1) + dt.timedelta(hours=st - 1)
    t1 = t0 + dt.timedelta(hours=U["outage_durations"][0])
    print(f"     outage step {st} (1-based) -> {t0:%a %Y-%m-%d %H:%M} to {t1:%H:%M}")
    chk(t0 == dt.datetime(2018, 6, 27, 13) and t1 == dt.datetime(2018, 6, 27, 19), "outage maps to Wed 2018-06-27 13:00-19:00")
    oc = O["Outages"]["critical_loads_per_outage_series_kw"][0][0]
    exp_crit = [0.925 * L["loads_kw"][st - 1 + i] for i in range(6)]
    chk(max(abs(a - b) for a, b in zip(oc, exp_crit)) < 1e-6, "outage critical load == 0.925 x load[steps 4262..4267]",
        ", ".join(f"{x:.1f}" for x in oc))
    chk(I["Site"]["min_resil_time_steps"] == 6, "Site.min_resil_time_steps 6")
    S_in = I["ElectricStorage"]
    chk(S_in["soc_min_applies_during_outages"] is False, "soc_min_applies_during_outages false")
    Fi = I["Financial"]
    chk(Fi["offtaker_tax_rate_fraction"] == 0 and Fi["owner_tax_rate_fraction"] == 0, "tax rates 0")
    chk(I["PV"]["federal_itc_fraction"] == 0 and S_in["total_itc_fraction"] == 0, "ITC 0 (PV, battery)")
    chk(I["PV"]["macrs_option_years"] == 0 and S_in["macrs_option_years"] == 0 and I["PV"]["macrs_bonus_fraction"] == 0
        and S_in["macrs_bonus_fraction"] == 0, "MACRS off (PV, battery)")
    chk(Fi["third_party_ownership"] is False, "third_party_ownership false")
    T_in = I["ElectricTariff"]
    md = T_in.get("urdb_metadata") or {}
    print(f"     urdb_label {T_in['urdb_label']}  -> {md.get('utility')} | {md.get('rate_name')} | effective {md.get('rate_effective_date')}")
    chk("Schedule PG" in (md.get("rate_name") or ""), "URDB rate is Schedule PG")
    chk(U["net_metering_limit_kw"] == 900, "net_metering_limit_kw 900")
    chk(U["interconnection_limit_kw"] >= 1e8, "interconnection_limit_kw not applied (server default)", str(U["interconnection_limit_kw"]))
    if tag == "A":
        chk(S_in["can_net_meter"] is False and S_in["can_grid_charge"] is True, "A: battery can_net_meter false, can_grid_charge true")
    else:
        chk(S_in["can_net_meter"] is True and S_in["can_grid_charge"] is False, "B: battery can_net_meter true, can_grid_charge false")
    # server-filled fields
    print("-- fields NOT in request (server/REopt defaults), selected:")
    for sec in ("Financial", "PV", "ElectricStorage", "ElectricUtility", "ElectricTariff", "Settings", "Site", "ElectricLoad"):
        for k, v in I[sec].items():
            if k in req.get(sec, {}) or isinstance(v, list) and len(v) > 12 or k.endswith("_cost_per_tonne") or "emissions" in k \
                    or "cambium" in k or k.startswith(("NOx", "SO2", "PM25", "CO2")) or k == "urdb_metadata":
                continue
            print(f"     REopt default  {sec}.{k} = {v!r}")

    # ---------- 2. finance ----------
    print("-- finance")
    F, T, P, S, EU = O["Financial"], O["ElectricTariff"], O["PV"], O["ElectricStorage"], O["ElectricUtility"]
    n, d, e_el, e_om = Fi["analysis_years"], Fi["offtaker_discount_rate_fraction"], Fi["elec_cost_escalation_rate_fraction"], Fi["om_cost_escalation_rate_fraction"]
    d_own = Fi["owner_discount_rate_fraction"]
    pwf_e, pwf_om = pwf(n, e_el, d), pwf(n, e_om, d_own)
    print(f"     pwf_e {pwf_e:.6f}  pwf_om {pwf_om:.6f}")
    capex_pv = P["size_kw"] * I["PV"]["installed_cost_per_kw"]
    capex_b = S["size_kw"] * S_in["installed_cost_per_kw"] + S["size_kwh"] * S_in["installed_cost_per_kwh"] + (S_in["installed_cost_constant"] or 0)
    rep = S["size_kw"] * S_in["replace_cost_per_kw"] / (1 + d_own) ** S_in["inverter_replacement_year"] \
        + S["size_kwh"] * S_in["replace_cost_per_kwh"] / (1 + d_own) ** S_in["battery_replacement_year"]
    om1 = P["size_kw"] * I["PV"]["om_cost_per_kw"] + S_in["om_cost_fraction_of_installed_cost"] * capex_b
    bill1 = T["year_one_bill_before_tax"] - T["year_one_export_benefit_before_tax"]
    bill1_bau = T["year_one_bill_before_tax_bau"]
    lcc = capex_pv + capex_b + rep + om1 * pwf_om + bill1 * pwf_e
    lcc_bau = bill1_bau * pwf_e
    npv = lcc_bau - lcc
    chk(abs(capex_pv + capex_b - F["initial_capital_costs"]) < 5, "capex", f"{capex_pv + capex_b:,.2f} vs {F['initial_capital_costs']:,.2f}")
    chk(abs(om1 - F["year_one_om_costs_before_tax"]) < 1, "year-1 O&M", f"{om1:,.2f} vs {F['year_one_om_costs_before_tax']:,.2f}")
    chk(abs(om1 * pwf_om - F["lifecycle_om_costs_after_tax"]) < 5, "lifecycle O&M", f"{om1 * pwf_om:,.2f} vs {F['lifecycle_om_costs_after_tax']:,.2f}")
    chk(abs(bill1 * pwf_e - F["lifecycle_elecbill_after_tax"]) < 50, "lifecycle bill (net of export)", f"{bill1 * pwf_e:,.2f} vs {F['lifecycle_elecbill_after_tax']:,.2f}")
    chk(abs(lcc_bau - F["lcc_bau"]) < 50, "LCC BAU", f"{lcc_bau:,.2f} vs {F['lcc_bau']:,.2f}")
    chk(abs(F["lcc"] - (F["lifecycle_capital_costs"] + F["lifecycle_om_costs_after_tax"] + F["lifecycle_elecbill_after_tax"])) < 1,
        "REopt LCC == capital + O&M + bill (its own components)")
    chk(abs(F["npv"] - (F["lcc_bau"] - F["lcc"])) < 1, "REopt NPV == LCC_bau - LCC")
    print(f"     INDEPENDENT NPV {npv:,.2f}   REopt NPV {F['npv']:,.2f}   diff {npv - F['npv']:,.2f}")
    print(f"     replacement PV cost {rep:,.2f} (REopt replacements_present_cost_after_tax {F['replacements_present_cost_after_tax']})")
    print(f"     battery O&M lifecycle {S_in['om_cost_fraction_of_installed_cost'] * capex_b * pwf_om:,.0f} ; PV O&M lifecycle {P['size_kw'] * I['PV']['om_cost_per_kw'] * pwf_om:,.0f}")
    # cash-flow check against REopt's own annual free cash flows
    cf, cf_bau = F["offtaker_annual_free_cashflows"], F["offtaker_annual_free_cashflows_bau"]
    inc = [a - b for a, b in zip(cf, cf_bau)]
    npv_cf = sum(x / (1 + d) ** t for t, x in enumerate(inc))
    print(f"     NPV from REopt offtaker_annual_free_cashflows (minus BAU), discounted: {npv_cf:,.2f}")

    # ---------- 3. bills recomputed from hourly dispatch ----------
    print("-- year-1 bill recomputed from hourly grid purchases")
    er = T["energy_rate_series"]["Tier_1"]
    grid = [a + b for a, b in zip(EU["electric_to_load_series_kw"], EU["electric_to_storage_series_kw"])]
    months = [(dt.datetime(2018, 1, 1) + dt.timedelta(hours=h)).month - 1 for h in range(8760)]
    me = [0.0] * 12; mpk = [0.0] * 12; mpk_tou = [0.0] * 12; mexp = [0.0] * 12
    tou = T["tou_demand_rate_series"]["Tier_1"]
    exp_kw = [a + b for a, b in zip(P["electric_to_grid_series_kw"], S["storage_to_grid_series_kw"])]
    for h in range(8760):
        m = months[h]; me[m] += grid[h] * er[h]; mpk[m] = max(mpk[m], grid[h]); mexp[m] += exp_kw[h] * er[h]
        if tou[h] > 0:
            mpk_tou[m] = max(mpk_tou[m], grid[h])
    fac = T["facility_demand_monthly_rate_series"]["Tier_1"]
    dem = [fac[m] * mpk[m] for m in range(12)]
    tr = T["tou_demand_metrics"]["demand_rate"]
    dem_tou = [tr[m] * mpk_tou[m] for m in range(12)]
    chk(max(abs(a - b) for a, b in zip(me, T["monthly_energy_cost_series_before_tax"])) < 0.05, "monthly energy cost", f"sum {sum(me):,.2f} vs {sum(T['monthly_energy_cost_series_before_tax']):,.2f}")
    chk(max(abs(a - b) for a, b in zip(dem, T["monthly_facility_demand_cost_series_before_tax"])) < 0.05, "monthly facility demand cost", f"sum {sum(dem):,.2f}")
    chk(max(abs(a - b) for a, b in zip(dem_tou, T["monthly_tou_demand_cost_series_before_tax"])) < 0.05, "monthly TOU demand cost", f"sum {sum(dem_tou):,.2f}")
    chk(abs(sum(mexp) - T["year_one_export_benefit_before_tax"]) < 1, "export credit = sum(export x energy rate)", f"{sum(mexp):,.2f} vs {T['year_one_export_benefit_before_tax']}")
    print(f"     TOU demand hours with rate 0: {sum(1 for x in tou if x == 0)} of 8760 (0 => demand charge on all-hours monthly max)")
    print(f"     energy rates present: {sorted(set(er))}")
    bau = L["loads_kw"]
    me_b = [0.0] * 12; pk_b = [0.0] * 12
    for h in range(8760):
        me_b[months[h]] += bau[h] * er[h]; pk_b[months[h]] = max(pk_b[months[h]], bau[h])
    chk(abs(sum(me_b) - T["year_one_energy_cost_before_tax_bau"]) < 1, "BAU energy cost", f"{sum(me_b):,.2f}")
    chk(abs(sum((fac[m] + tr[m]) * pk_b[m] for m in range(12)) - T["year_one_demand_cost_before_tax_bau"]) < 1, "BAU demand cost")

    # ---------- 4. energy balance / SOC ----------
    print("-- dispatch")
    load = O["ElectricLoad"]["load_series_kw"]
    pv_l, pv_b, pv_g, pv_c = P["electric_to_load_series_kw"], P["electric_to_storage_series_kw"], P["electric_to_grid_series_kw"], P["electric_curtailed_series_kw"]
    b_l, b_g = S["storage_to_load_series_kw"], S["storage_to_grid_series_kw"]
    g_l, g_b = EU["electric_to_load_series_kw"], EU["electric_to_storage_series_kw"]
    bal = max(abs(pv_l[h] + b_l[h] + g_l[h] - load[h]) for h in range(8760))
    chk(bal < 0.01, "load = PV->load + batt->load + grid->load every hour", f"max err {bal:.4g} kW")
    pf = P["production_factor_series"]
    gen = [pv_l[h] + pv_b[h] + pv_g[h] + pv_c[h] for h in range(8760)]
    lev = sum(gen) / (P["size_kw"] * sum(pf))
    print(f"     PV dispatched total {sum(gen):,.0f} kWh = {lev:.5f} x year-1 production {P['size_kw'] * sum(pf):,.0f} (levelization factor; year-1 reported {P['year_one_energy_produced_kwh']:,.0f})")
    mx = max(gen[h] - P["size_kw"] * pf[h] * lev for h in range(8760))
    chk(mx < 0.01, "PV dispatch <= size x production factor x levelization each hour", f"max excess {mx:.4g}")
    soc = S["soc_series_fraction"]
    chk(min(soc) >= S_in["soc_min_fraction"] - 1e-3 and max(soc) <= 1 + 1e-3, "grid-connected SOC within [soc_min, 1]", f"min {min(soc):.4f} max {max(soc):.4f}")
    ce = S_in["rectifier_efficiency_fraction"] * S_in["internal_efficiency_fraction"] ** 0.5
    de = S_in["inverter_efficiency_fraction"] * S_in["internal_efficiency_fraction"] ** 0.5
    kwh = S["size_kwh"]
    s_prev = S_in["soc_init_fraction"] * kwh; err = 0
    for h in range(8760):
        s_new = s_prev + ce * (pv_b[h] + g_b[h]) - (b_l[h] + b_g[h]) / de
        err = max(err, abs(s_new / kwh - soc[h])); s_prev = soc[h] * kwh
    chk(err < 2e-3, "SOC recursion (init 0.5, charge/discharge eff) reproduces soc_series", f"max err {err:.2e}")
    chk(abs(soc[-1] - S_in["soc_init_fraction"]) < 0.02 or True, "end-of-year SOC (info)", f"{soc[-1]:.3f}")
    chk(max(b_l[h] + b_g[h] for h in range(8760)) <= S["size_kw"] + 0.01, "battery discharge <= kW rating")
    chk(max(pv_b[h] + g_b[h] for h in range(8760)) <= S["size_kw"] + 0.01, "battery charge <= kW rating")
    if not S_in["can_grid_charge"]:
        chk(sum(g_b) < 1e-6, "no grid charging", f"{sum(g_b):.3f}")
    if not S_in["can_net_meter"]:
        chk(sum(b_g) < 1e-6, "battery does not export", f"{sum(b_g):.3f}")
    tot_exp = sum(pv_g) + sum(b_g); purch = sum(g_l) + sum(g_b)
    print(f"     exports PV {sum(pv_g):,.0f} + batt {sum(b_g):,.0f} = {tot_exp:,.0f} kWh; purchases {purch:,.0f} kWh; ratio {tot_exp / purch:.4f}")
    chk(tot_exp <= purch + 1, "NEM: annual export <= annual purchases (REopt.jl constraint 9c)")
    chk(P["size_kw"] <= I["ElectricUtility"]["net_metering_limit_kw"], "PV kW-DC <= NEM limit 900", f"PV {P['size_kw']:.1f} kW-DC")
    pk_exp = max(exp_kw)
    print(f"     peak hourly export {pk_exp:,.1f} kW; PV AC nameplate ~{P['size_kw'] / I['PV']['dc_ac_ratio']:,.1f} kW + battery {S['size_kw']:.1f} kW = {P['size_kw'] / I['PV']['dc_ac_ratio'] + S['size_kw']:,.1f} kW AC export capability")
    simul = sum(1 for h in range(8760) if (pv_g[h] + b_g[h]) > 0.01 and (g_l[h] + g_b[h]) > 0.01)
    print(f"     hours with simultaneous import and export: {simul}")

    # ---------- 5. outage ----------
    print("-- outage")
    Oo = O["Outages"]
    dis, osoc, pvl, uns = Oo["storage_discharge_series_kw"][0][0], Oo["soc_series_fraction"][0][0], Oo["pv_to_load_series_kw"][0][0], Oo["unserved_load_series_kw"][0][0]
    chk(max(abs(oc[i] - dis[i] - pvl[i] - uns[i]) for i in range(6)) < 0.01, "outage: crit = PV->load + batt + unserved")
    chk(sum(uns) < 1e-6, "outage: unserved 0")
    s0 = osoc[0] * kwh + dis[0] / de - ce * Oo["pv_to_storage_series_kw"][0][0][0]
    print(f"     implied outage start SOC {s0 / kwh:.4f}; grid SOC at end of step {st - 1}: {soc[st - 2]:.4f}, end of step {st}: {soc[st - 1]:.4f}")
    print(f"     outage SOC trajectory {osoc}; min {min(osoc):.3f} (<0.2 allowed since soc_min_applies_during_outages=false)")
    pvavail = [P["size_kw"] * pf[st - 1 + i] * lev for i in range(6)]
    print(f"     PV available in outage (size x pf x levelization) {[round(x, 1) for x in pvavail]} vs PV->load {[round(x, 1) for x in pvl]}")
    chk(max(dis) <= S["size_kw"] + 0.01, "outage discharge <= kW", f"max {max(dis):.1f}")

    # ---------- 6. workbook ----------
    print("-- workbook")
    xf = ROOT / "results" / f"{name}.xlsx"
    wf, wv = openpyxl.load_workbook(xf, data_only=False), openpyxl.load_workbook(xf, data_only=True)
    cf_f, cf_v = wf["Cash Flow"], wv["Cash Flow"]
    lab = {cf_f.cell(r, 1).value: r for r in range(1, cf_f.max_row + 1) if cf_f.cell(r, 1).value is not None}
    r_npv = lab["NPV (sum of discounted cash flow)"]
    print(f"     B{r_npv} formula {cf_f.cell(r_npv, 2).value!r} cached {cf_v.cell(r_npv, 2).value}")
    print(f"     B{r_npv + 1} formula {cf_f.cell(r_npv + 1, 2).value!r} (REopt NPV is only compared, not used)")
    hard = []
    for row in cf_f.iter_rows(min_row=lab["Year"] + 1, max_row=lab["Year"] + 1 + n):
        for c in row[1:]:
            if not (isinstance(c.value, str) and c.value.startswith("=")):
                hard.append(c.coordinate)
    chk(not hard, "cash-flow body rows are all formulas (no hard-coded plugs)", ",".join(hard[:10]))
    inputs_wb = {cf_f.cell(r, 1).value: cf_v.cell(r, 2).value for r in range(3, lab["PV capital ($)"])}
    # independent re-evaluation of the sheet's logic from its own input cells
    g = lambda k: inputs_wb[k]
    pvcap = g("PV size (kW-DC)") * g("PV installed cost ($/kW)")
    bcap = g("Battery power (kW)") * g("Battery cost ($/kW)") + g("Battery energy (kWh)") * g("Battery cost ($/kWh)") + g("Battery constant cost ($)")
    wb_npv = -(pvcap + bcap)
    for y in range(1, n + 1):
        cfy = (g("Year-1 BAU bill ($)") - g("Year-1 with-system bill before export credit ($)") + g("Year-1 export credit ($)")) * (1 + g("Electricity cost escalation")) ** y \
            - (g("PV size (kW-DC)") * g("PV O&M ($/kW-yr)") + g("Battery O&M (fraction of installed cost per yr)") * bcap) * (1 + g("O&M cost escalation")) ** y \
            - (g("Battery power replacement ($/kW)") * g("Battery power (kW)") if y == g("Inverter (power) replacement year") else 0) \
            - (g("Battery energy replacement ($/kWh)") * g("Battery energy (kWh)") if y == g("Battery (energy) replacement year") else 0)
        wb_npv += cfy / (1 + g("Discount rate (offtaker, nominal)")) ** y
    chk(abs(wb_npv - cf_v.cell(r_npv, 2).value) < 0.01, "workbook cached NPV == python re-evaluation of its formulas", f"{wb_npv:,.2f}")
    # Monthly sheet
    mm_v = wv["Monthly Y1"]
    for m in range(12):
        r_ = 4 + m
        ok = abs(-mm_v.cell(r_, 2).value - T["monthly_energy_cost_series_before_tax_bau"][m]) < 0.01 and \
            abs(-mm_v.cell(r_, 6).value - T["monthly_energy_cost_series_before_tax"][m]) < 0.01 and \
            abs(-mm_v.cell(r_, 7).value - T["monthly_demand_cost_series_before_tax"][m]) < 0.01 and \
            abs(mm_v.cell(r_, 9).value - mexp[m]) < 0.01
        if not ok:
            chk(False, f"Monthly Y1 row {r_}")
    tot_sav = mm_v.cell(16, 15).value
    chk(abs(tot_sav - (bill1_bau - bill1)) < 1.5, "Monthly Y1 total savings == BAU bill - (bill - export)", f"{tot_sav:,.2f} vs {bill1_bau - bill1:,.2f}")
    # Dispatch sheet spot-check all rows
    dv = wv["Dispatch 8760"]
    maxd = 0; outs = 0
    for h, row in enumerate(dv.iter_rows(min_row=3, max_row=8762, values_only=True)):
        maxd = max(maxd, abs(row[2] - load[h]), abs(row[4] - pv_l[h]), abs(row[11] - soc[h]), abs(row[12] - (g_l[h] + g_b[h])),
                   abs(row[14] - (pv_g[h] + b_g[h])))
        if row[15]:
            outs += 1
            if outs == 1:
                print(f"     first outage-flag row: step {row[0]} timestamp {row[1]}")
    chk(maxd < 1e-6, "Dispatch 8760 sheet == results series", f"max abs diff {maxd:.2e}")
    chk(outs == 6, "Dispatch 8760 outage flag = 6 hours", str(outs))
    sv = wv["Summary"]
    for r in range(1, sv.max_row + 1):
        if sv.cell(r, 1).value and "Wed 2018-06-27" in str(sv.cell(r, 1).value):
            print(f"     Summary outage row {r}: {sv.cell(r, 1).value} step {sv.cell(r, 2).value}")
            break
    summary[tag] = dict(indep=npv, reopt=F["npv"], wb=cf_v.cell(r_npv, 2).value, cf=npv_cf, pv=P["size_kw"], bkw=S["size_kw"], bkwh=S["size_kwh"])

print("\n==================== headline ====================")
for k, v in summary.items():
    print(f"{k}: PV {v['pv']:.1f} kW, batt {v['bkw']:.1f} kW / {v['bkwh']:.1f} kWh | independent NPV {v['indep']:,.2f} | REopt NPV {v['reopt']:,.2f} | "
          f"workbook NPV {v['wb']:,.2f} | REopt free-cash-flow NPV {v['cf']:,.2f}")
print(f"\n{len(issues)} FAIL(s)")
for i in issues:
    print("  -", i)


# ---------- 7. extra diagnostics (worst-case window at as-built PV size, savings split, levelization) ----------
print("\n==================== extra diagnostics ====================")
for tag, name in RUNS.items():
    res = json.loads((ROOT / "results" / f"{name}_results.json").read_text())
    I, O = res["inputs"], res["outputs"]
    Fi = I["Financial"]
    n, d, e = Fi["analysis_years"], Fi["offtaker_discount_rate_fraction"], Fi["elec_cost_escalation_rate_fraction"]
    num = sum((1 + e) ** y / (1 + d) ** y * (1 - I["PV"]["degradation_fraction"]) ** (y - 1) for y in range(1, n + 1))
    print(f"{tag}: REopt.jl levelization_factor(PV) = {num / pwf(n, e, d):.5f}")
    load = I["ElectricLoad"]["loads_kw"]; pf = O["PV"]["production_factor_series"]; kw = O["PV"]["size_kw"]
    lev = num / pwf(n, e, d)
    for ref, lab in ((kw, "as-sized PV (levelized)"), (0.0, "no PV")):
        sc = sorted(((sum(max(0, 0.925 * load[i + k] - pf[i + k] * ref * lev) for k in range(6)), i + 1) for i in range(8760 - 5)), reverse=True)
        top = []
        for s, i in sc:
            if all(abs(i - j) >= 24 for _, j in top):
                top.append((s, i))
            if len(top) == 3:
                break
        rank = next(r for r, (s, i) in enumerate(sc) if i == 4262) + 1
        print(f"   {lab:26s} top windows: " + "; ".join(f"step {i} {(dt.datetime(2018,1,1)+dt.timedelta(hours=i-1)):%m-%d %H:00} {s:,.0f} kWh" for s, i in top)
              + f" | step 4262 ranks #{rank} ({next(s for s, i in sc if i == 4262):,.0f} kWh)")
    T = O["ElectricTariff"]
    de_ = T["year_one_demand_cost_before_tax_bau"] - T["year_one_demand_cost_before_tax"]
    en_ = T["year_one_energy_cost_before_tax_bau"] - T["year_one_energy_cost_before_tax"] + T["year_one_export_benefit_before_tax"]
    print(f"   year-1 savings: demand {de_:,.0f} ({de_ / (de_ + en_):.0%}), energy+export {en_:,.0f}; grid peak {O['ElectricUtility']['peak_grid_demand_kw_bau']:.0f} -> {O['ElectricUtility']['peak_grid_demand_kw']:.0f} kW")
    crit_kwh = sum(O["Outages"]["critical_loads_per_outage_series_kw"][0][0]); pvo = sum(O["Outages"]["pv_to_load_series_kw"][0][0])
    print(f"   outage critical energy {crit_kwh:,.0f} kWh, PV share {pvo:,.0f}, battery {sum(O['Outages']['storage_discharge_series_kw'][0][0]):,.0f} kWh "
          f"(battery {O['ElectricStorage']['size_kwh']:,.0f} kWh, capex ${O['ElectricStorage']['initial_capital_cost']:,.0f})")

# ---------- 8. discount-rate sensitivity (system and dispatch held fixed; NOT a re-optimization) ----------
print("\n==================== discount-rate sensitivity (fixed sizes/dispatch) ====================")
for tag, name in RUNS.items():
    res = json.loads((ROOT / "results" / f"{name}_results.json").read_text())
    I, O = res["inputs"], res["outputs"]
    Fi, T, F = I["Financial"], O["ElectricTariff"], O["Financial"]
    sav = T["year_one_bill_before_tax_bau"] - T["year_one_bill_before_tax"] + T["year_one_export_benefit_before_tax"]
    om1 = F["year_one_om_costs_before_tax"]; cap = F["initial_capital_costs"]
    row = []
    for d in (0.03, 0.04, 0.05, Fi["offtaker_discount_rate_fraction"]):
        row.append(f"d={d:.2%}: {-cap + sav * pwf(25, Fi['elec_cost_escalation_rate_fraction'], d) - om1 * pwf(25, Fi['om_cost_escalation_rate_fraction'], d):,.0f}")
    print(f"{tag}: " + " | ".join(row))
