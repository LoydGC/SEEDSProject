"""Run a preset (and optionally its financial-only variant without the outage) on the REopt API.
Usage: REOPT_API_KEY=... python run_preset.py <preset_name> [--no-outage]
Saves results/<preset>[_no_outage]_{request,results}.json (load series elided from the request copy)
and results/<preset>[_no_outage].xlsx (Summary, Monthly Y1, Cash Flow, Dispatch 8760)."""
import sys, json, copy
from pathlib import Path
import reopt_client as c
import excel_export

name = sys.argv[1]
variants = {"": lambda s: s}
if "--no-outage" in sys.argv:
    def drop(s):
        s = copy.deepcopy(s)
        for k in ("outage_start_time_step", "outage_end_time_step"):
            s["ElectricUtility"].pop(k, None)
        return s
    variants["_no_outage"] = drop
out = Path(__file__).parent / "results"; out.mkdir(exist_ok=True)
uuids = {}
for suffix, f in variants.items():
    sc = f(c.load_preset(name))
    uuids[suffix] = c.submit(sc)
    print("submitted", suffix or "base", uuids[suffix], flush=True)
    req = copy.deepcopy(sc); req["ElectricLoad"]["loads_kw"] = f"<{len(sc['ElectricLoad']['loads_kw'])} values>"
    (out / f"{name}{suffix}_request.json").write_text(json.dumps(req, indent=2))
for suffix, u in uuids.items():
    res = c.poll(u)
    (out / f"{name}{suffix}_results.json").write_text(json.dumps(res, indent=1))
    excel_export.export(res, str(out / f"{name}{suffix}.xlsx"), f"{name}{suffix}", notes=json.load(open(Path(__file__).parent / "presets" / f"{name}.json")).get("_meta"))  # recalc in Excel/LibreOffice to see formula values
    print(suffix or "base", json.dumps(c.summarize(res), indent=1), flush=True)
