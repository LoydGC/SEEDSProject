"""Minimal REopt v3 API client. Key is read from env var REOPT_API_KEY only (never stored in files)."""
import os, time, csv, json
from pathlib import Path
import requests

BASE = os.environ.get("REOPT_BASE_URL", "https://developer.nrel.gov/api/reopt/stable")  # verify host if it moves
TERMINAL_OK = {"optimal"}
TERMINAL_BAD = {"error", "infeasible", "timed-out", "timed out", "unbounded"}  # confirm against /help


def _key():
    k = os.environ.get("REOPT_API_KEY")
    if not k:
        raise RuntimeError("Set env var REOPT_API_KEY (do not hardcode or commit it).")
    return k


def submit(scenario: dict, base: str = BASE) -> str:
    """POST scenario JSON. Returns run_uuid. Raises with API messages on invalid input."""
    r = requests.post(f"{base}/job", params={"API_KEY": _key()}, json=scenario, timeout=120)
    if r.status_code >= 400:
        raise RuntimeError(f"Submit failed {r.status_code}: {r.text[:2000]}")
    body = r.json()
    if "run_uuid" not in body:
        raise RuntimeError(f"No run_uuid in response: {body}")
    return body["run_uuid"]


def get_results(run_uuid: str, base: str = BASE) -> dict:
    r = requests.get(f"{base}/job/{run_uuid}/results", params={"API_KEY": _key()}, timeout=120)
    r.raise_for_status()
    return r.json()


def poll(run_uuid: str, interval: float = 5.0, timeout: float = 1800.0, base: str = BASE) -> dict:
    """Poll until a terminal status. Returns the full results dict."""
    t0 = time.time()
    while True:
        res = get_results(run_uuid, base)
        status = str(res.get("status", "")).lower()
        if status in TERMINAL_OK:
            return res
        if status in TERMINAL_BAD:
            raise RuntimeError(f"Run {run_uuid} ended with status {status}: {res.get('messages')}")
        if time.time() - t0 > timeout:
            raise TimeoutError(f"Run {run_uuid} still '{status}' after {timeout}s")
        time.sleep(interval)


def run(scenario: dict, **kw) -> dict:
    return poll(submit(scenario), **kw)


def summarize(res: dict) -> dict:
    """Pull the headline numbers; missing sections give None."""
    o = res.get("outputs", {})
    g = lambda *p: _dig(o, p)
    return {
        "status": res.get("status"),
        "pv_kw": g("PV", "size_kw"),
        "batt_kw": g("ElectricStorage", "size_kw"),
        "batt_kwh": g("ElectricStorage", "size_kwh"),
        "npv": g("Financial", "npv"),
        "capex": g("Financial", "initial_capital_costs"),
        "lcc": g("Financial", "lcc"),
        "year1_energy_cost": g("ElectricTariff", "year_one_energy_cost_before_tax"),
        "year1_demand_cost": g("ElectricTariff", "year_one_demand_cost_before_tax"),
        "warnings": res.get("messages"),
    }


def applied_inputs(res: dict) -> dict:
    """Inputs as the server applied them (includes any defaults it filled in). Inspect before trusting results."""
    return res.get("inputs", {})


def _dig(d, path):
    for p in path:
        if not isinstance(d, dict) or p not in d:
            return None
        d = d[p]
    return d


PRESETS_DIR = Path(__file__).resolve().parent / "presets"


def load_preset(name: str, load_csv=None, presets_dir=None) -> dict:
    """Load presets/<name>.json as a ready-to-submit scenario.

    - Top-level keys starting with "_" (e.g. "_meta") are stripped.
    - ElectricLoad.loads_kw is read from `load_csv` if given, else from _meta.load_csv.
      The CSV is 8760 hourly kW values, one per line, no header.
    Does not call the API. Check _meta.todo / assumptions_to_verify in the JSON before running.
    """
    d = Path(presets_dir) if presets_dir else PRESETS_DIR
    path = d / (name if name.endswith(".json") else name + ".json")
    raw = json.loads(path.read_text())
    meta = raw.get("_meta", {})
    scenario = {k: v for k, v in raw.items() if not k.startswith("_")}
    csv_path = load_csv or meta.get("load_csv")
    if csv_path:
        with open(csv_path, newline="") as f:
            loads = [float(r[0]) for r in csv.reader(f) if r]
        if len(loads) != 8760:
            raise ValueError(f"{csv_path}: expected 8760 hourly values, got {len(loads)}")
        scenario.setdefault("ElectricLoad", {})["loads_kw"] = loads
    return scenario
