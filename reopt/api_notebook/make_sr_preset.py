"""Create a Solar*Rewards C&I preset from a base preset: tier PBI on PV, 20 yr.
Usage: python make_sr_preset.py <base_preset> <new_name> <rate_$/kWh> [pv_max_kwdc]"""
import json, sys
base, new, rate = sys.argv[1], sys.argv[2], float(sys.argv[3])
cap = float(sys.argv[4]) if len(sys.argv) > 4 else None
d = json.load(open(f"presets/{base}.json")); m = d["_meta"]
m["name"] = new
m["description"] = (f"{base} plus Xcel Solar*Rewards C&I pay-for-performance: ${rate}/kWh for 20 yr on all PV production, eligible up to 1 MWac "
                    f"(PV.production_incentive_max_kw=1200 kWdc at DC:AC 1.2)." + (f" PV capped at {cap:g} kWdc ({cap/1.2:g} kWac)." if cap else ""))
m["solar_rewards"] = {"terms": "No upfront incentive; $0.04/kWh (8-250 kWac), $0.0475 (250.1-500), $0.045 (500.1 kW-1 MW); 20-yr REC contract; deposit $50/kWac assumed refunded at completion (excluded from NPV); program text: tier by system AC size, rate assumed to apply to whole system output (program text does not say otherwise).",
                      "rate_per_kwh": rate, "source": "Gavin 2026-11-18 (co.my.xcelenergy.com/s/renewable/solar-rewards, updated 11/02/2026)"}
d["PV"].update({"production_incentive_per_kwh": rate, "production_incentive_years": 20, "production_incentive_max_kw": 1200.0})
if cap: d["PV"]["max_kw"] = cap
json.dump(d, open(f"presets/{new}.json", "w"), indent=2); open(f"presets/{new}.json", "a").write("\n")
