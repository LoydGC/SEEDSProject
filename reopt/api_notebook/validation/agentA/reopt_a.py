#!/usr/bin/env python3
"""Run a REopt v3 job via the NREL/NLR hosted API (standalone, stdlib only).

Usage:  REOPT_API_KEY=... python3 reopt_a.py [--dry-run] [--base-url URL] [--poll 10] [--timeout 1800]
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request, urllib.error
import datetime

BASE_URL = "https://developer.nrel.gov/api/reopt/stable"  # 'stable' == v3 (REopt-Analysis-Scripts wiki 4.-API-endpoints)
NONTERMINAL = ("optimizing", "queued", "processing", "in progress", "running", "pending")


def build_loads_kw(year=2023):
    """8760 hourly loads for a non-leap year: 100 kW base + 300 kW Mon-Fri 08:00-15:59."""
    t0 = datetime.datetime(year, 1, 1)
    out = []
    for h in range(8760):
        t = t0 + datetime.timedelta(hours=h)
        out.append(100.0 + (300.0 if t.weekday() < 5 and 8 <= t.hour < 16 else 0.0))
    return out


def build_scenario():
    return {
        "Site": {"latitude": 39.65, "longitude": -104.98},
        "ElectricLoad": {"loads_kw": build_loads_kw(2023), "year": 2023},
        "ElectricTariff": {
            "blended_annual_energy_rate": 0.10,   # $/kWh
            "blended_annual_demand_rate": 15.0,   # $/kW-month
        },
        "PV": {
            "installed_cost_per_kw": 1500, "om_cost_per_kw": 15,
            "federal_itc_fraction": 0.0, "macrs_option_years": 0, "macrs_bonus_fraction": 0.0,
            "min_kw": 0, "max_kw": 1000,
        },
        "ElectricStorage": {
            "installed_cost_per_kw": 400, "installed_cost_per_kwh": 300,
            "total_itc_fraction": 0.0, "macrs_option_years": 0, "macrs_bonus_fraction": 0.0,
        },
        "Financial": {
            "analysis_years": 25, "offtaker_discount_rate_fraction": 0.07,
            "offtaker_tax_rate_fraction": 0.0,
        },
    }


def redact(url):
    p = urllib.parse.urlsplit(url)
    q = [(k, "REDACTED" if k.lower() == "api_key" else v) for k, v in urllib.parse.parse_qsl(p.query)]
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, urllib.parse.urlencode(q), ""))


def http(method, url, body=None, retries=3):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors="replace")
            if e.code in (429, 502, 503, 504) and attempt < retries - 1:
                time.sleep(2 ** (attempt + 2)); continue
            raise RuntimeError(f"HTTP {e.code} for {method} {redact(url)}: {txt[:1000]}")
        except urllib.error.URLError as e:
            if attempt < retries - 1:
                time.sleep(2 ** (attempt + 1)); continue
            raise RuntimeError(f"Network error for {redact(url)}: {e}")


def submit(base, key, scenario):
    r = http("POST", f"{base}/job?{urllib.parse.urlencode({'api_key': key})}", scenario)
    if "run_uuid" not in r:
        raise RuntimeError(f"No run_uuid in submit response: {json.dumps(r)[:1000]}")
    return r["run_uuid"]


def poll(base, key, run_uuid, interval, timeout):
    url = f"{base}/job/{run_uuid}/results?{urllib.parse.urlencode({'api_key': key})}"
    t0 = time.time()
    while True:
        r = http("GET", url)
        st = str(r.get("status", ""))
        print(f"[{int(time.time()-t0)}s] status={st!r}", file=sys.stderr)
        if st and not st.lower().startswith(NONTERMINAL):
            return r  # 'optimal', or any error/infeasible-type string
        if time.time() - t0 > timeout:
            raise TimeoutError(f"Timed out after {timeout}s; last status {st!r}; run_uuid={run_uuid}")
        time.sleep(interval)


def g(d, *path):
    for p in path:
        if not isinstance(d, dict) or p not in d:
            return None
        d = d[p]
    return d


def summarize(resp):
    o = resp.get("outputs") or {}
    return {
        "run_uuid": resp.get("run_uuid"),
        "status": resp.get("status"),
        "pv_size_kw": g(o, "PV", "size_kw"),
        "battery_size_kw": g(o, "ElectricStorage", "size_kw"),
        "battery_size_kwh": g(o, "ElectricStorage", "size_kwh"),
        "npv": g(o, "Financial", "npv"),
        "initial_capital_cost": g(o, "Financial", "initial_capital_costs"),
        "initial_capital_cost_after_incentives": g(o, "Financial", "initial_capital_costs_after_incentives"),
        "year1_energy_cost_before_tax": g(o, "ElectricTariff", "year_one_energy_cost_before_tax"),
        "year1_demand_cost_before_tax": g(o, "ElectricTariff", "year_one_demand_cost_before_tax"),
        "messages": resp.get("messages"),
        "echoed_inputs": {k: ({**v, "loads_kw": f"<{len(v['loads_kw'])} values>"} if isinstance(v, dict) and isinstance(v.get("loads_kw"), list) else v)
                          for k, v in (resp.get("inputs") or {}).items()},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--base-url", default=BASE_URL)
    ap.add_argument("--poll", type=float, default=10)
    ap.add_argument("--timeout", type=float, default=1800)
    ap.add_argument("--raw-out", help="save full results JSON here")
    a = ap.parse_args()
    scen = build_scenario()
    if a.dry_run:
        print("POST", redact(f"{a.base_url}/job?api_key=REDACTED"))
        print(json.dumps(scen))
        return 0
    key = os.environ.get("REOPT_API_KEY")
    if not key:
        print("REOPT_API_KEY not set", file=sys.stderr); return 2
    uid = submit(a.base_url, key, scen)
    print("run_uuid:", uid, file=sys.stderr)
    resp = poll(a.base_url, key, uid, a.poll, a.timeout)
    if a.raw_out:
        json.dump(resp, open(a.raw_out, "w"))
    print(json.dumps(summarize(resp), indent=2))
    return 0 if str(resp.get("status")).lower() == "optimal" else 1


if __name__ == "__main__":
    sys.exit(main())
