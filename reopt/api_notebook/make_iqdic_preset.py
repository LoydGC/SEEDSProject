"""Build IQ/DIC Solar*Rewards presets from the settled baseline englewood_abb6_b_itc_sr_mgc_5pct.
Only the PV upfront incentive is added; every other input is unchanged.
Upfront adder $0.15/W: AC reading (base) = $150/kWac / DC:AC 1.2 = $125/kWdc; DC reading (sensitivity) = $150/kWdc.
Modeled as PV.utility_rebate_per_kw (REopt: $/kW DC of installed PV, reduces capex; taxable only if tax rate >0, here 0)."""
import json, sys
from pathlib import Path
d = Path(__file__).parent / "presets"
base = json.load(open(d / "englewood_abb6_b_itc_sr_mgc_5pct.json"))
for suffix, per_kwdc, reading in (("", 150/1.2, "AC (default): $0.15/W-AC x 1000 = $150/kWac; DC:AC 1.2 -> $125/kWdc"),
                                  ("_dcread", 150.0, "DC (sensitivity): $0.15/W-DC = $150/kWdc")):
    p = json.loads(json.dumps(base))
    name = "englewood_abb6_b_itc_sr_mgc_5pct_iqdic" + suffix
    m = p["_meta"]
    m["name"] = name
    m["description"] = "Baseline b_itc_sr_mgc_5pct switched to Solar*Rewards C&I Income Qualified / Disproportionately Impacted Communities (IQ/DIC) track: same PBI tiers plus $0.15/W upfront adder. Only Solar*Rewards inputs changed."
    m["changes_vs_b_itc_sr_mgc_5pct"] = [f"PV.utility_rebate_per_kw 0 -> {per_kwdc:.4f} ($/kWdc); basis: {reading}"]
    m["solar_rewards_iqdic"] = {
        "terms": "Open to Xcel CO commercial demand-rate customers; size measured in AC, 8 kW-1 MW; PBI Tier 1 8-250 kWac $0.04, Tier 2 250.1-500 $0.0475, Tier 3 500.1-1,000 $0.045/kWh; interconnection agreement + 20-yr REC contract; 18-month build window from deposit (6-month extension forfeits deposit); deposit $50/kWac (assumed refunded, excluded from NPV); upfront incentive $0.15/Watt; customer must serve income-qualified customers and Disproportionately Impacted Communities.",
        "upfront_basis": reading,
        "budget": "2026 IQ/DIC up-front adder budget $600,000 ($574,800 remaining); 2026 annual incentive budget $653,101 ($161,243 allocated, $491,858 available). No per-project cap stated in the pasted text.",
        "eligibility": "DIC status confirmed by Gavin 2026-12-01 using the Colorado Disproportionately Impacted Community map, citing Colorado Revised Statute 24-4-109 (no link supplied). Income-qualified-customer service: not addressed in any project note.",
        "source": "Gavin pasted program text, 2026-12-01, from Xcel Solar*Rewards page; contact iqdicsolarcommercialco@xcelenergy.com"}
    p["PV"]["utility_rebate_per_kw"] = round(per_kwdc, 4)
    json.dump(p, open(d / (name + ".json"), "w"), indent=1)
    print(name, p["PV"]["utility_rebate_per_kw"])

# ---- Deposit variants (Gavin 2026-12-01: deposit $50/kWac is a COST in the financial model) ----
# Modeled as an upfront, non-refunded outflow scaled by PV size: $50/kWac / 1.2 = $41.667/kWdc added to PV.installed_cost_per_kw.
# (Capex line, so it is financed with the bond and has no ITC/MACRS because PV has none.) Refund at completion is NOT assumed.
dep = 50 / 1.2
for src, name in (("englewood_abb6_b_itc_sr_mgc_5pct_iqdic", "englewood_abb6_b_itc_sr_mgc_5pct_iqdic_dep"),
                  ("englewood_abb6_b_itc_sr_mgc_5pct_iqdic_dcread", "englewood_abb6_b_itc_sr_mgc_5pct_iqdic_dcread_dep")):
    p = json.load(open(d / (src + ".json")))
    p["_meta"]["name"] = name
    p["_meta"]["changes_vs_b_itc_sr_mgc_5pct"].append(f"PV.installed_cost_per_kw 1772 -> {1772+dep:.4f}: adds Solar*Rewards deposit $50/kWac (= ${dep:.4f}/kWdc at DC:AC 1.2) as a non-refunded upfront cost (Gavin 2026-12-01)")
    p["_meta"]["deposit"] = {"rate_per_kwac": 50, "per_kwdc": round(dep, 4), "treatment": "Upfront sunk cost, scaled with PV size, no refund assumed (Gavin 2026-12-01: put the deposit in the financial model). Supersedes the earlier 'assumed refunded, excluded from NPV' note. Program text pasted by Gavin does not say whether it is refunded at completion; the 18-month build window / forfeiture on a 6-month extension implies it is at risk, not that it is a fee."}
    p["PV"]["installed_cost_per_kw"] = round(1772 + dep, 4)
    json.dump(p, open(d / (name + ".json"), "w"), indent=1)
    print(name, p["PV"]["installed_cost_per_kw"], p["PV"]["utility_rebate_per_kw"])
