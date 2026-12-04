"""Write a REopt v3 API result to an Excel workbook (one per run).

Sheets
  Summary       sizes, NPV, capex, LCC, year-1 bills, outage dispatch
  Monthly Y1    energy / demand / fixed / export credit per month, BAU vs system, savings
                (sign convention: costs negative, savings and credits positive)
  Cash Flow     years 0-25 with live formulas from labeled input cells; sums to NPV and
                reconciles against REopt's NPV
  Dispatch 8760 hourly grid-connected dispatch with an outage flag

Usage: python excel_export.py <results.json> <out.xlsx> [run_name]
Assumes no tax effects; production incentive is its own column (offtaker tax 0, ITC 0, MACRS 0, no third-party ownership);
the Cash Flow sheet flags a mismatch if that is not true.
"""
import json, sys, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L

FONT = "Arial"
F = Font(name=FONT, size=10)
B = Font(name=FONT, size=10, bold=True)
BLUE = Font(name=FONT, size=10, color="0000FF")
GREEN = Font(name=FONT, size=10, color="008000")
H = Font(name=FONT, size=12, bold=True)
YEL = PatternFill("solid", fgColor="FFFF00")
HDR = PatternFill("solid", fgColor="D9E1F2")
USD = '$#,##0;($#,##0);"-"'
PCT = "0.00%"
NUM = '#,##0;(#,##0);"-"'
NUM1 = '#,##0.0;(#,##0.0);"-"'


def _g(d, *p, default=None):
    for k in p:
        if not isinstance(d, dict) or k not in d:
            return default
        d = d[k]
    return d


def _w(ws, r, c, v, font=F, fmt=None, fill=None):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = font
    if fmt:
        cell.number_format = fmt
    if fill:
        cell.fill = fill
    return cell


def _hdr(ws, r, labels, c0=1):
    for i, s in enumerate(labels):
        c = _w(ws, r, c0 + i, s, B, fill=HDR)
        c.alignment = Alignment(wrap_text=True, vertical="top")


def _eff_deg(I, P, Fn):
    """Degradation rate g such that PV of rate*prod*(1-g)^(y-1) over the term equals REopt's lifecycle production incentive."""
    rate = I["PV"].get("production_incentive_per_kwh") or 0
    n = int(I["PV"].get("production_incentive_years") or 0)
    tgt = Fn.get("lifecycle_production_incentive_after_tax") or 0
    prod = P.get("year_one_energy_produced_kwh") or 0
    d = I["Financial"]["offtaker_discount_rate_fraction"]
    if not (rate and n and prod and tgt):
        return I["PV"].get("degradation_fraction", 0.005)
    f = lambda g: sum(rate * prod * (1 - g) ** (y - 1) / (1 + d) ** y for y in range(1, n + 1))
    lo, hi = 0.0, 0.05
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > tgt else (lo, m)
    return round((lo + hi) / 2, 6)


def export(res: dict, out_path: str, run_name: str = "", notes: dict = None):
    o, I = res["outputs"], res["inputs"]
    T, Fn, P, S, U, Ld = (o[k] for k in ("ElectricTariff", "Financial", "PV", "ElectricStorage", "ElectricUtility", "ElectricLoad"))
    O = o.get("Outages") or {}
    year = _g(I, "ElectricLoad", "year", default=2018)
    wb = Workbook()

    # ---------------- Summary ----------------
    ws = wb.active
    ws.title = "Summary"
    _w(ws, 1, 1, f"REopt run summary: {run_name}", H)
    _w(ws, 2, 1, f"run_uuid {res.get('run_uuid')}  |  status {res.get('status')}", F)
    rows = [
        ("System size", None, None),
        ("PV size (kW-DC)", P["size_kw"], NUM1),
        ("Battery power (kW)", S["size_kw"], NUM1),
        ("Battery energy (kWh)", S["size_kwh"], NUM1),
        ("Financial (25 yr)", None, None),
        ("NPV vs BAU ($)", Fn["npv"], USD),
        ("Initial capital cost ($)", Fn["initial_capital_costs"], USD),
        ("  PV capital ($)", Fn["lifecycle_generation_tech_capital_costs"], USD),
        ("  Battery capital ($)", Fn["lifecycle_storage_capital_costs"], USD),
        ("Lifecycle cost, with system ($)", Fn["lcc"], USD),
        ("Lifecycle cost, BAU ($)", Fn["lcc_bau"], USD),
        ("Simple payback (yr)", Fn.get("simple_payback_years"), "0.0"),
        ("IRR", Fn.get("internal_rate_of_return"), "0.0%"),
        ("Year-1 bills (before tax)", None, None),
        ("BAU bill ($)", T["year_one_bill_before_tax_bau"], USD),
        ("With-system bill, before export credit ($)", T["year_one_bill_before_tax"], USD),
        ("Export credit ($)", T["year_one_export_benefit_before_tax"], USD),
        ("With-system bill, net of export credit ($)", None, USD),
        ("Year-1 bill savings incl. export credit ($)", None, USD),
        ("Year-1 O&M ($)", Fn["year_one_om_costs_before_tax"], USD),
        ("Energy", None, None),
        ("PV production (kWh/yr, avg)", P["annual_energy_produced_kwh"], NUM),
        ("Grid purchases (kWh/yr)", U["annual_energy_supplied_kwh"], NUM),
        ("BAU grid purchases (kWh/yr)", U["annual_energy_supplied_kwh_bau"], NUM),
        ("Peak grid demand (kW)", U["peak_grid_demand_kw"], NUM1),
        ("BAU peak grid demand (kW)", U["peak_grid_demand_kw_bau"], NUM1),
    ]
    r = 4
    pos = {}
    for lab, v, fmt in rows:
        if v is None and fmt is None:
            _w(ws, r, 1, lab, B, fill=HDR); _w(ws, r, 2, None, fill=HDR)
        else:
            _w(ws, r, 1, lab)
            pos[lab] = r
            if v is not None:
                _w(ws, r, 2, v, BLUE, fmt)
        r += 1
    rb, rx = pos["With-system bill, before export credit ($)"], pos["Export credit ($)"]
    _w(ws, pos["With-system bill, net of export credit ($)"], 2, f"=B{rb}-B{rx}", F, USD)
    _w(ws, pos["Year-1 bill savings incl. export credit ($)"], 2,
       f"=B{pos['BAU bill ($)']}-B{pos['With-system bill, net of export credit ($)']}", F, USD)
    r += 1
    _w(ws, r, 1, "Outage dispatch (critical load served while islanded)", B, fill=HDR)
    r += 1
    crit = _g(O, "critical_loads_per_outage_series_kw")
    if crit:
        starts = _g(I, "ElectricUtility", "outage_start_time_steps", default=[]) or []
        st = starts[0] if starts else None
        _hdr(ws, r, ["Hour", "Time step", "Critical load (kW)", "PV to load (kW)", "Battery discharge (kW)", "Battery SOC (fraction)", "Unserved (kW)"])
        series = [crit[0][0], O["pv_to_load_series_kw"][0][0], O["storage_discharge_series_kw"][0][0], O["soc_series_fraction"][0][0], O["unserved_load_series_kw"][0][0]]
        r0 = r + 1
        for i in range(len(series[0])):
            rr = r0 + i
            ts = (st + i) if st else None
            _w(ws, rr, 1, (dt.datetime(year, 1, 1) + dt.timedelta(hours=ts - 1)).strftime("%a %Y-%m-%d %H:00") if ts else i + 1)
            _w(ws, rr, 2, ts)
            for j, s in enumerate(series):
                _w(ws, rr, 3 + j, s[i], BLUE, "0.000" if j == 3 else NUM1)
        rt = r0 + len(series[0])
        _w(ws, rt, 1, "Total (kWh)", B)
        for c in (3, 4, 5, 7):
            _w(ws, rt, c, f"=SUM({L(c)}{r0}:{L(c)}{rt-1})", B, NUM)
    else:
        _w(ws, r, 1, "No multiple-outage results in this run (single-outage runs embed the outage in the 8760 dispatch).")
    _w(ws, r + 10, 1, "Blue = values copied from REopt results; black = formulas.", F)
    ws.column_dimensions["A"].width = 44
    for c in "BCDEFG":
        ws.column_dimensions[c].width = 16

    # ---------------- Monthly Y1 ----------------
    wm = wb.create_sheet("Monthly Y1")
    _w(wm, 1, 1, "Year-1 utility costs by month. Costs negative, savings and credits positive. $ before tax.", B)
    hdr = ["Month", "BAU energy", "BAU demand", "BAU fixed", "BAU total",
           "System energy", "System demand", "System fixed", "System export credit", "System net",
           "Energy savings", "Demand savings", "Fixed savings", "Export credit", "Total savings"]
    _hdr(wm, 3, hdr)
    er = T["energy_rate_average_series"]
    exp = [a + b for a, b in zip(P["electric_to_grid_series_kw"], S["storage_to_grid_series_kw"])]
    mexp = [0.0] * 12
    for h, (e, x) in enumerate(zip(er, exp)):
        mexp[(dt.datetime(year, 1, 1) + dt.timedelta(hours=h)).month - 1] += e * x
    src = [T["monthly_energy_cost_series_before_tax_bau"], T["monthly_demand_cost_series_before_tax_bau"], T["monthly_fixed_cost_series_before_tax_bau"],
           T["monthly_energy_cost_series_before_tax"], T["monthly_demand_cost_series_before_tax"], T["monthly_fixed_cost_series_before_tax"]]
    for m in range(12):
        rr = 4 + m
        _w(wm, rr, 1, dt.date(year, m + 1, 1).strftime("%b"))
        for j, c in enumerate((2, 3, 4, 6, 7, 8)):
            _w(wm, rr, c, -src[j][m], BLUE, USD)
        _w(wm, rr, 9, mexp[m], BLUE, USD)
        _w(wm, rr, 5, f"=SUM(B{rr}:D{rr})", F, USD)
        _w(wm, rr, 10, f"=SUM(F{rr}:I{rr})", F, USD)
        _w(wm, rr, 11, f"=F{rr}-B{rr}", F, USD)
        _w(wm, rr, 12, f"=G{rr}-C{rr}", F, USD)
        _w(wm, rr, 13, f"=H{rr}-D{rr}", F, USD)
        _w(wm, rr, 14, f"=I{rr}", F, USD)
        _w(wm, rr, 15, f"=J{rr}-E{rr}", F, USD)
    _w(wm, 16, 1, "Year 1", B)
    for c in range(2, 16):
        _w(wm, 16, c, f"=SUM({L(c)}4:{L(c)}15)", B, USD)
    _w(wm, 18, 1, "REopt annual export credit", F); _w(wm, 18, 9, T["year_one_export_benefit_before_tax"], BLUE, USD)
    _w(wm, 19, 1, "Difference (monthly export credit is hourly exports x hourly energy rate; REopt reports a rounded annual value)", F)
    _w(wm, 19, 9, "=I16-I18", F, USD)
    wm.column_dimensions["A"].width = 12
    for c in range(2, 16):
        wm.column_dimensions[L(c)].width = 13

    # ---------------- Cash Flow ----------------
    wc = wb.create_sheet("Cash Flow")
    Fi, Si = I["Financial"], I["ElectricStorage"]
    DR = (notes or {}).get("demand_response")
    yrs = int(Fi["analysis_years"])
    _w(wc, 1, 1, "Annual cash flow vs BAU (costs negative, savings positive). Edit blue inputs; everything else is formulas.", B)
    inp = [
        ("discount", "Discount rate (offtaker, nominal)", Fi["offtaker_discount_rate_fraction"], PCT),
        ("elec_esc", "Electricity cost escalation", Fi["elec_cost_escalation_rate_fraction"], PCT),
        ("om_esc", "O&M cost escalation", Fi["om_cost_escalation_rate_fraction"], PCT),
        ("years", "Analysis period (yr)", yrs, "0"),
        ("pv_kw", "PV size (kW-DC)", P["size_kw"], NUM1),
        ("pv_cost", "PV installed cost ($/kW)", I["PV"]["installed_cost_per_kw"], USD),
        ("pv_om", "PV O&M ($/kW-yr)", I["PV"]["om_cost_per_kw"], USD),
        ("b_kw", "Battery power (kW)", S["size_kw"], NUM1),
        ("b_kwh", "Battery energy (kWh)", S["size_kwh"], NUM1),
        ("b_cost_kw", "Battery cost ($/kW)", Si["installed_cost_per_kw"], USD),
        ("b_cost_kwh", "Battery cost ($/kWh)", Si["installed_cost_per_kwh"], USD),
        ("b_const", "Battery constant cost ($)", Si.get("installed_cost_constant") or 0, USD),
        ("b_om", "Battery O&M (fraction of installed cost per yr)", Si["om_cost_fraction_of_installed_cost"], PCT),
        ("b_rep_kw", "Battery power replacement ($/kW)", Si["replace_cost_per_kw"], USD),
        ("b_rep_kwh", "Battery energy replacement ($/kWh)", Si["replace_cost_per_kwh"], USD),
        ("b_rep_kw_yr", "Inverter (power) replacement year", Si["inverter_replacement_year"], "0"),
        ("b_rep_kwh_yr", "Battery (energy) replacement year", Si["battery_replacement_year"], "0"),
        ("bill_bau", "Year-1 BAU bill ($)", T["year_one_bill_before_tax_bau"], USD),
        ("bill_sys", "Year-1 with-system bill before export credit ($)", T["year_one_bill_before_tax"], USD),
        ("exp", "Year-1 export credit ($)", T["year_one_export_benefit_before_tax"], USD),
        ("pv_itc", "PV ITC fraction (elective pay, received in year 1)", I["PV"]["federal_itc_fraction"], PCT),
        ("b_itc", "Battery ITC fraction (elective pay, received in year 1)", Si["total_itc_fraction"], PCT),
        ("pbi_rate", "PV production incentive ($/kWh, Solar*Rewards; flat, not escalated)", I["PV"].get("production_incentive_per_kwh") or 0, "0.0000"),
        ("pbi_years", "Production incentive term (yr)", I["PV"].get("production_incentive_years") or 0, "0"),
        ("pv_prod", "PV year-1 production (kWh)", P.get("year_one_energy_produced_kwh") or 0, "#,##0"),
        ("pv_deg", "Effective PV degradation for incentive (fraction/yr; solved to match REopt's lifecycle incentive)", _eff_deg(I, P, Fn), "0.0000%"),
        ("pv_rebate", "PV upfront incentive ($/kW-DC, year 0; Solar*Rewards IQ/DIC adder, $0.15/W-AC = $125/kWdc at DC:AC 1.2)", I["PV"].get("utility_rebate_per_kw") or 0, USD),
        ("ctrl", "Microgrid controller cost ($, year 0, not ITC-eligible)", Fn.get("lifecycle_MG_upgrade_and_fuel_cost") or 0, USD),
    ] + ([
        ("dr_rate", "Demand response value ($/kW-yr; 20% of $155 AVPP, Gavin's conservative share assumption)", DR["rate_per_kw_yr"], USD),
        ("dr_kw", "Demand response enrolled kW (input; cap 500 kW per DER)", DR["enrolled_kw"], NUM1),
        ("dr_years", "Demand response term (yr, flat, no escalation)", DR["years"], "0"),
    ] if DR else []) + [
        ("reopt_npv", "REopt NPV ($, for reconciliation)", Fn["npv"], USD),
    ]
    ref = {}
    for i, (key, lab, v, fmt) in enumerate(inp):
        rr = 3 + i
        _w(wc, rr, 1, lab)
        _w(wc, rr, 2, v, BLUE, fmt, YEL if key in ("discount", "elec_esc", "om_esc") else None)
        ref[key] = f"$B${rr}"
    rr = 3 + len(inp)
    _w(wc, rr, 1, "PV capital ($)"); _w(wc, rr, 2, f"={ref['pv_kw']}*{ref['pv_cost']}", F, USD); ref["pv_cap"] = f"$B${rr}"
    _w(wc, rr + 1, 1, "Battery capital ($)"); _w(wc, rr + 1, 2, f"={ref['b_kw']}*{ref['b_cost_kw']}+{ref['b_kwh']}*{ref['b_cost_kwh']}+{ref['b_const']}", F, USD); ref["b_cap"] = f"$B${rr+1}"
    taxnote = ("Tax/incentives: offtaker tax {:.0%}, PV ITC {:.0%}, battery ITC {:.0%}, MACRS {} yr, third-party {}. "
               "The ITC is modeled as a cash credit in year 1 (REopt's treatment); no depreciation or tax effects.").format(Fi["offtaker_tax_rate_fraction"], I["PV"]["federal_itc_fraction"],
                                                                      Si["total_itc_fraction"], I["PV"]["macrs_option_years"], Fi["third_party_ownership"])
    _w(wc, rr + 2, 1, taxnote, F)
    h0 = rr + 4
    cols = ["Year", "Elec escalation factor", "O&M escalation factor", "Discount factor", "Capex (net of upfront incentive)", "Bill savings (before export credit)",
            "Export credit", "PV O&M", "Battery O&M", "Battery replacements", "ITC (year 1)", "Production incentive", "Net cash flow", "Discounted cash flow"] + (["Demand response (post-process, not in REopt NPV)", "Discounted demand response"] if DR else [])
    _hdr(wc, h0, cols)
    for y in range(0, yrs + 1):
        r_ = h0 + 1 + y
        a = f"A{r_}"
        _w(wc, r_, 1, y, F, "0")
        _w(wc, r_, 2, f"=(1+{ref['elec_esc']})^{a}", F, "0.0000")
        _w(wc, r_, 3, f"=(1+{ref['om_esc']})^{a}", F, "0.0000")
        _w(wc, r_, 4, f"=1/(1+{ref['discount']})^{a}", F, "0.0000")
        _w(wc, r_, 5, f"=IF({a}=0,-({ref['pv_cap']}+{ref['b_cap']}+{ref['ctrl']})+{ref['pv_kw']}*{ref['pv_rebate']},0)", F, USD)
        _w(wc, r_, 6, f"=IF({a}=0,0,({ref['bill_bau']}-{ref['bill_sys']})*B{r_})", F, USD)
        _w(wc, r_, 7, f"=IF({a}=0,0,{ref['exp']}*B{r_})", F, USD)
        _w(wc, r_, 8, f"=IF({a}=0,0,-{ref['pv_kw']}*{ref['pv_om']}*C{r_})", F, USD)
        _w(wc, r_, 9, f"=IF({a}=0,0,-{ref['b_om']}*{ref['b_cap']}*C{r_})", F, USD)
        _w(wc, r_, 10, f"=-IF({a}={ref['b_rep_kw_yr']},{ref['b_rep_kw']}*{ref['b_kw']},0)-IF({a}={ref['b_rep_kwh_yr']},{ref['b_rep_kwh']}*{ref['b_kwh']},0)", F, USD)
        _w(wc, r_, 11, f"=IF({a}=1,{ref['pv_itc']}*{ref['pv_cap']}+{ref['b_itc']}*{ref['b_cap']},0)", F, USD)
        _w(wc, r_, 12, f"=IF(AND({a}>=1,{a}<={ref['pbi_years']}),{ref['pbi_rate']}*{ref['pv_prod']}*(1-{ref['pv_deg']})^({a}-1),0)", F, USD)
        _w(wc, r_, 13, f"=SUM(E{r_}:L{r_})", F, USD)
        _w(wc, r_, 14, f"=M{r_}*D{r_}", F, USD)
        if DR:
            _w(wc, r_, 15, f"=IF(AND({a}>=1,{a}<={ref['dr_years']}),{ref['dr_rate']}*{ref['dr_kw']},0)", F, USD)
            _w(wc, r_, 16, f"=O{r_}*D{r_}", F, USD)
    last = h0 + 1 + yrs
    t_ = last + 1
    _w(wc, t_, 1, "Total", B)
    for c in range(5, 14):
        _w(wc, t_, c, f"=SUM({L(c)}{h0+1}:{L(c)}{last})", B, USD)
    _w(wc, t_ + 2, 1, "NPV (sum of discounted cash flow)", B); _w(wc, t_ + 2, 2, f"=SUM(N{h0+1}:N{last})", B, USD)
    _w(wc, t_ + 3, 1, "REopt NPV", B); _w(wc, t_ + 3, 2, f"={ref['reopt_npv']}", GREEN, USD)
    _w(wc, t_ + 4, 1, "Difference (this sheet - REopt)", B); _w(wc, t_ + 4, 2, f"=B{t_+2}-B{t_+3}", B, USD)
    _w(wc, t_ + 5, 1, "Reconciles within $100?", B); _w(wc, t_ + 5, 2, f'=IF(ABS(B{t_+4})<100,"YES","NO")', B)
    _w(wc, t_ + 6, 1, "Small differences come from REopt rounding the year-1 export credit to whole dollars.", F)
    if DR:
        _w(wc, t_, 15, f"=SUM(O{h0+1}:O{last})", B, USD); _w(wc, t_, 16, f"=SUM(P{h0+1}:P{last})", B, USD)
        _w(wc, t_ + 8, 1, "PV of demand response (outside REopt)", B); _w(wc, t_ + 8, 2, f"=P{t_}", B, USD)
        _w(wc, t_ + 9, 1, "NPV including demand response", B); _w(wc, t_ + 9, 2, f"=B{t_+2}+B{t_+8}", B, USD)
        _w(wc, t_ + 10, 1, "Demand response: Xcel AVPP $155/kW-yr (gen $134 + transmission $21), 20% share assumption (Gavin, unsourced, conservative); enrolled kW is an input; 5-yr AVPP payment term only; no extension assumed; competition with outage/Solar*Rewards dispatch not modeled.", F)
        ref["dr_pv"] = f"'Cash Flow'!$B${t_+8}"; ref["npv_all"] = f"'Cash Flow'!$B${t_+9}"
    ref["npv_cf"] = f"'Cash Flow'!$B${t_+2}"
    wc.column_dimensions["A"].width = 48
    for c in range(2, 17):
        wc.column_dimensions[L(c)].width = 15
    wc.freeze_panes = wc.cell(row=h0 + 1, column=2)

    # ---------------- Summary: positive cash-flow buckets pie ----------------
    from openpyxl.chart import PieChart, Reference
    from openpyxl.chart.label import DataLabelList
    rng = lambda col: f"'Cash Flow'!${col}${h0+1}:${col}${last}"
    _w(ws, 3, 8, "Positive cash-flow buckets (present value, discounted)", B)
    _hdr(ws, 4, ["Bucket", "PV ($)", "% of positive"], c0=8)
    buckets = [("Bill savings", "F"), ("Export credit", "G"), ("Production incentive (Solar*Rewards)", "L"), ("Storage ITC (year 1)", "K")]
    nb = len(buckets) + (1 if DR else 0); tr = 5 + nb
    for i, (nm, col) in enumerate(buckets):
        r_ = 5 + i
        _w(ws, r_, 8, nm)
        _w(ws, r_, 9, f"=SUMPRODUCT({rng(col)},{rng('D')})", F, USD)
        _w(ws, r_, 10, f"=IF($I${tr}=0,0,I{r_}/$I${tr})", F, "0.0%")
    if DR:
        r_ = 5 + len(buckets)
        _w(ws, r_, 8, "Demand response (AVPP, post-process)"); _w(ws, r_, 9, f"={ref['dr_pv']}", F, USD)
        _w(ws, r_, 10, f"=IF($I${tr}=0,0,I{r_}/$I${tr})", F, "0.0%")
    _w(ws, tr, 8, "Total positive", B); _w(ws, tr, 9, f"=SUM(I5:I{tr-1})", B, USD); _w(ws, tr, 10, f"=SUM(J5:J{tr-1})", B, "0.0%")
    _w(ws, tr + 1, 8, "REopt NPV", B); _w(ws, tr + 1, 9, f"={ref['npv_cf']}", B, USD)
    if DR:
        _w(ws, tr + 2, 8, "NPV including demand response", B); _w(ws, tr + 2, 9, f"={ref['npv_all']}", B, USD)
    _w(ws, tr + 3, 8, "Excludes negative items (capex, O&M, replacements). Zero buckets show as 0%.", F)
    pie = PieChart()
    pie.title = "Share of positive cash flow (PV)"
    pie.add_data(Reference(ws, min_col=9, min_row=4, max_row=tr-1), titles_from_data=True)
    pie.set_categories(Reference(ws, min_col=8, min_row=5, max_row=tr-1))
    pie.dataLabels = DataLabelList(); pie.dataLabels.showPercent = True
    pie.dataLabels.showVal = False; pie.dataLabels.showCatName = False; pie.dataLabels.showSerName = False; pie.dataLabels.showLeaderLines = False
    pie.height, pie.width = 8.5, 14
    ws.add_chart(pie, f"H{tr+5}")
    ws.column_dimensions["H"].width = 38
    dr = (notes or {}).get("discount_rate")
    if dr:
        _w(ws, 44, 8, f"Discount rate {dr['value']:.0%} (replaces REopt default 6.24%)", B)
        _w(ws, 45, 8, "Source: " + dr["source"], F)
        _w(wc, 2, 1, f"Discount rate source: {dr['source']}", F)
    mc = (notes or {}).get("microgrid_controller")
    if mc and mc.get("pct_of_total_cost") is not None:
        _w(ws, 36, 8, "Microgrid controller cost (included in capex, no ITC)", B)
        _w(ws, 37, 8, f"{mc['pct_of_total_cost']:.1%} of total project cost (gross capex incl. controller); REopt fraction {mc['reopt_fraction']:.5f} on net-present PV+storage capex", F)
        _w(ws, 38, 8, "Source: NREL Microgrid Cost Study, Phase I, Sec. 3.3.1, pp. 26-27 (median 7%, range 0.5%-21%, n=21)", F)
        _w(ws, 39, 8, "https://docs.nlr.gov/docs/fy19osti/67821.pdf", F)
        _w(ws, 40, 8, "Modeled via REopt Financial.microgrid_upgrade_cost_fraction, fixed-point iterated; realized cost in the Cash Flow sheet.", F)
    elif mc:
        _w(ws, 36, 8, "Microgrid controller cost (included in capex, no ITC)", B)
        _w(ws, 37, 8, f"${mc['cost_per_mw']:,.0f}/MW x {mc['mw_basis']} MW critical-load basis = ${mc['target_cost_usd']:,.0f}", F)
        _w(ws, 38, 8, "Source: NREL Microgrid Cost Study, Phase I, Sec. 3.3.1, pp. 26-27 (mean controller cost)", F)
        _w(ws, 39, 8, "https://docs.nlr.gov/docs/fy19osti/67821.pdf", F)
        _w(ws, 40, 8, "Modeled via REopt Financial.microgrid_upgrade_cost_fraction; realized cost in the Cash Flow sheet.", F)
    for c_ in ("I", "J"):
        ws.column_dimensions[c_].width = 16

    # ---------------- Avoided outage (candidate, outside REopt) ----------------
    AO = (notes or {}).get("avoided_outage")
    if AO:
        wa = wb.create_sheet("Avoided Outage")
        _w(wa, 1, 1, "Avoided outage cost: CANDIDATE, NOT in the baseline NPV. REopt VOLL stays $0; run and sizing unchanged. Blue = inputs.", B)
        inp = [("Critical load during outage (kW) = 92.5% x 800.17 kW peak", "=0.925*800.17", NUM1),
               ("Designed outage duration (h)", AO["duration_h"], "0.0"),
               ("Energy per event (kWh)", "=B2*B3", "#,##0"),
               ("Discount rate (from Cash Flow)", "='Cash Flow'!$B$3", "0.0%"),
               ("Years", AO["years"], "0"),
               ("Annuity factor (PV of $1/yr, end of year)", "=(1-(1+B5)^-B6)/B5", "0.000")]
        for i, (lab, v, fm) in enumerate(inp):
            _w(wa, 3 + i - 1 + 0, 1, lab); _w(wa, 3 + i - 1, 2, v, F if str(v).startswith("=") else BLUE, fm)
        # rows 2..7 used by inputs: B2 load, B3 dur ... fix refs below
        _hdr(wa, 10, ["Case", "SAIDI (min/yr)", "SAIDI basis", "Equiv. 6-h events/yr", "$/kWh not served", "$/kWh basis",
                      "Avoided cost per yr ($)", "PV over 20 yr ($)", "REopt NPV + avoided ($)", "NPV incl. DR + avoided ($)"])
        for j, c in enumerate(AO["cases"]):
            r_ = 11 + j
            _w(wa, r_, 1, c["name"], B)
            _w(wa, r_, 2, c["saidi_min"], BLUE, "0.0"); _w(wa, r_, 3, c["saidi_label"])
            _w(wa, r_, 4, f"=B{r_}/60/$B$3", F, "0.00")
            _w(wa, r_, 5, c["usd_per_kwh"], BLUE, "$0.00"); _w(wa, r_, 6, c["usd_label"])
            _w(wa, r_, 7, f"=D{r_}*$B$4*E{r_}", F, USD)
            _w(wa, r_, 8, f"=G{r_}*$B$7", F, USD)
            _w(wa, r_, 9, f"={ref['npv_cf']}+H{r_}", B, USD)
            _w(wa, r_, 10, f"={ref['npv_all']}+H{r_}", B, USD)
        _w(wa, 15, 1, "Events/yr = SAIDI / 60 / outage hours (expected outage hours expressed as equivalent designed-length events). "
                      "Colorado SAIDI values are state-level from EIA via a search snippet (UNVERIFIED); PSCo-specific figure not found.", F)
        for k, srcs in enumerate(AO["sources"]):
            _w(wa, 17 + k, 1, "Source: " + srcs, F)
        wa.column_dimensions["A"].width = 58
        for c_ in "BCDEFGHIJ":
            wa.column_dimensions[c_].width = 22
        _w(ws, 47, 8, "Avoided outage (candidate, not in baseline), PV 20 yr @ discount rate", B)
        for j, c in enumerate(AO["cases"]):
            _w(ws, 48 + j, 8, f"NPV with avoided outage, {c['name'].lower()} (REopt + DR + avoided)")
            _w(ws, 48 + j, 9, f"='Avoided Outage'!$J${11+j}", F, USD)

    # ---------------- Dispatch 8760 ----------------
    wd = wb.create_sheet("Dispatch 8760")
    wd.append(["Grid-connected year-1 dispatch, kW (hour-average). Outage flag marks modeled outage hours; "
               "for multiple-outage runs the islanded dispatch is on the Summary sheet."])
    wd["A1"].font = B
    cols = ["Time step", "Timestamp", "Load", "Critical load", "PV to load", "PV to battery", "PV to grid", "PV curtailed",
            "Battery charge (PV+grid)", "Battery discharge (to load+grid)", "Battery to grid", "Battery SOC (fraction)",
            "Grid import (to load+battery)", "Grid to battery", "Grid export (PV+battery)", "Outage flag"]
    wd.append(cols)
    for c in range(1, len(cols) + 1):
        wd.cell(row=2, column=c).font = B
        wd.cell(row=2, column=c).fill = HDR
    outs = set()
    st1, en1 = _g(I, "ElectricUtility", "outage_start_time_step"), _g(I, "ElectricUtility", "outage_end_time_step")
    if st1:
        outs |= set(range(st1, en1 + 1))
    durs = _g(I, "ElectricUtility", "outage_durations", default=[]) or []
    for s0 in _g(I, "ElectricUtility", "outage_start_time_steps", default=[]) or []:
        outs |= set(range(s0, s0 + (max(durs) if durs else 0)))
    t0 = dt.datetime(year, 1, 1)
    for h in range(len(Ld["load_series_kw"])):
        pv_s, gr_s = P["electric_to_storage_series_kw"][h], U["electric_to_storage_series_kw"][h]
        b_l, b_g = S["storage_to_load_series_kw"][h], S["storage_to_grid_series_kw"][h]
        wd.append([h + 1, t0 + dt.timedelta(hours=h), Ld["load_series_kw"][h], Ld["critical_load_series_kw"][h],
                   P["electric_to_load_series_kw"][h], pv_s, P["electric_to_grid_series_kw"][h], P["electric_curtailed_series_kw"][h],
                   pv_s + gr_s, b_l + b_g, b_g, S["soc_series_fraction"][h],
                   U["electric_to_load_series_kw"][h] + gr_s, gr_s, P["electric_to_grid_series_kw"][h] + b_g, 1 if (h + 1) in outs else 0])
    for row in wd.iter_rows(min_row=3, max_row=wd.max_row):
        for c in row:
            c.font = F
        row[1].number_format = "yyyy-mm-dd hh:mm"
        row[11].number_format = "0.000"
        for c in row[2:11] + row[12:15]:
            c.number_format = "0.0"
    wd.column_dimensions["B"].width = 17
    for c in range(3, 17):
        wd.column_dimensions[L(c)].width = 12
    wd.freeze_panes = "C3"
    wb.save(out_path)
    return out_path


if __name__ == "__main__":
    res = json.load(open(sys.argv[1]))
    export(res, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
    print("wrote", sys.argv[2])
