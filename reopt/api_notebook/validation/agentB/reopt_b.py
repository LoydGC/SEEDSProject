#!/usr/bin/env python3
"""Standalone REopt v3 hosted-API client (stdlib only).

Usage:
  REOPT_API_KEY=... python3 reopt_b.py            # live run
  python3 reopt_b.py --dry-run                    # print URL (key redacted) + JSON body
  python3 reopt_b.py --results-file r.json        # parse a saved results JSON offline
API key is read ONLY from env var REOPT_API_KEY.
"""
import argparse, datetime, json, os, sys, time
import urllib.error, urllib.parse, urllib.request

BASE = "https://developer.nrel.gov/api/reopt/stable"   # 'stable' == v3 (REopt-Analysis-Scripts wiki, API endpoints)
POST_PATH = "/job"
RESULTS_PATH = "/job/{run_uuid}/results"
LOAD_YEAR = 2022   # non-leap; documented default ElectricLoad.year when loads_kw is user-supplied


def build_loads_kw(year=LOAD_YEAR):
    loads, d = [], datetime.datetime(year, 1, 1)
    for h in range(8760):
        t = d + datetime.timedelta(hours=h)
        kw = 100.0
        if t.weekday() < 5 and 8 <= t.hour < 16:   # 8:00-16:00 -> hours 8..15
            kw += 300.0
        loads.append(kw)
    assert len(loads) == 8760
    return loads


def build_scenario():
    return {
        "Site": {"latitude": 39.65, "longitude": -104.98},
        "ElectricLoad": {"loads_kw": build_loads_kw(), "year": LOAD_YEAR},
        "ElectricTariff": {
            "blended_annual_energy_rate": 0.10,   # $/kWh
            "blended_annual_demand_rate": 15.0,   # $/kW/month
        },
        "PV": {
            "installed_cost_per_kw": 1500.0,
            "om_cost_per_kw": 15.0,
            "min_kw": 0.0,
            "max_kw": 1000.0,
            "federal_itc_fraction": 0.0,
            "macrs_option_years": 0,
            "macrs_bonus_fraction": 0.0,
        },
        "ElectricStorage": {
            "installed_cost_per_kw": 400.0,
            "installed_cost_per_kwh": 300.0,
            "total_itc_fraction": 0.0,
            "macrs_option_years": 0,
            "macrs_bonus_fraction": 0.0,
        },
        "Financial": {
            "analysis_years": 25,
            "offtaker_discount_rate_fraction": 0.07,
            "offtaker_tax_rate_fraction": 0.0,
        },
    }


def url(path, key):
    q = urllib.parse.urlencode({"api_key": key})
    return f"{BASE}{path}?{q}"


def redact(u):
    return u.replace(urllib.parse.quote(os.environ.get("REOPT_API_KEY", "\0")), "REDACTED") if os.environ.get("REOPT_API_KEY") else u


def http(method, u, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(u, data=data, method=method,
                                 headers={"Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")
        try:
            return e.code, json.loads(txt)
        except ValueError:
            return e.code, {"raw": txt}


def submit(key, scenario):
    st, js = http("POST", url(POST_PATH, key), scenario)
    if st >= 300 or "run_uuid" not in js:
        raise RuntimeError(f"submit failed HTTP {st}: {json.dumps(js)[:2000]}")
    return js["run_uuid"]


def poll(key, run_uuid, interval=5, max_wait=1800):
    # Only 'Optimizing...' is documented as non-terminal; anything else (optimal, error, timed-out, ...) is treated as terminal.
    t0 = time.time()
    while True:
        st, js = http("GET", url(RESULTS_PATH.format(run_uuid=run_uuid), key))
        status = str(js.get("status", ""))
        if st == 429:
            time.sleep(min(60, interval * 4))
        elif st < 300 and status and status.lower().rstrip(".").strip() not in ("optimizing", "queued", "running"):
            return js
        elif st >= 400 and st != 404:
            raise RuntimeError(f"results failed HTTP {st}: {json.dumps(js)[:2000]}")
        if time.time() - t0 > max_wait:
            raise TimeoutError(f"still '{status}' after {max_wait}s; run_uuid={run_uuid}")
        time.sleep(interval)


def _g(d, *path):
    for p in path:
        if not isinstance(d, dict) or p not in d:
            return None
        d = d[p]
    return d


def parse(res):
    o = res.get("outputs", {}) or {}
    return {
        "run_uuid": res.get("run_uuid"),
        "status": res.get("status"),
        "pv_size_kw": _g(o, "PV", "size_kw"),
        "battery_size_kw": _g(o, "ElectricStorage", "size_kw"),
        "battery_size_kwh": _g(o, "ElectricStorage", "size_kwh"),
        "npv": _g(o, "Financial", "npv"),
        "initial_capital_costs": _g(o, "Financial", "initial_capital_costs"),
        "year1_energy_cost_before_tax": _g(o, "ElectricTariff", "year_one_energy_cost_before_tax"),
        "year1_demand_cost_before_tax": _g(o, "ElectricTariff", "year_one_demand_cost_before_tax"),
        "messages": res.get("messages"),
        "echoed_inputs": res.get("inputs"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--results-file")
    ap.add_argument("--interval", type=float, default=5)
    ap.add_argument("--max-wait", type=float, default=1800)
    ap.add_argument("--brief", action="store_true", help="print loads_kw abbreviated in dry-run")
    a = ap.parse_args()

    if a.results_file:
        print(json.dumps(parse(json.load(open(a.results_file))), indent=2)); return
    scen = build_scenario()
    if a.dry_run:
        print("POST", f"{BASE}{POST_PATH}?api_key=REDACTED")
        show = json.loads(json.dumps(scen))
        if a.brief:
            l = show["ElectricLoad"]["loads_kw"]; show["ElectricLoad"]["loads_kw"] = l[:24] + ["...(%d total)" % len(l)]
        print(json.dumps(show, indent=2)); return
    key = os.environ.get("REOPT_API_KEY")
    if not key:
        sys.exit("REOPT_API_KEY not set")
    uid = submit(key, scen)
    print("run_uuid:", uid, file=sys.stderr)
    out = parse(poll(key, uid, a.interval, a.max_wait))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
