"""Fetch results for already-submitted runs serially with 429 backoff, then export workbook.
Usage: python fetch_runs.py name=uuid [name=uuid ...]"""
import sys, json, time
from pathlib import Path
import reopt_client as c, excel_export
out = Path(__file__).parent / "results"
for a in sys.argv[1:]:
    name, u = a.split("=")
    while True:
        try:
            res = c.poll(u, interval=20); break
        except RuntimeError as e:
            if "429" in str(e): time.sleep(60); continue
            raise
    (out / f"{name}_results.json").write_text(json.dumps(res, indent=1))
    meta = json.load(open(Path(__file__).parent / "presets" / f"{name}.json")).get("_meta")
    excel_export.export(res, str(out / f"{name}.xlsx"), name, notes=meta)
    print(name, json.dumps(c.summarize(res)), flush=True)
