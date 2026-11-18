"""Find worst-case 6 h outage windows for the 69593 load (offline except one PVWatts call).

worst = window maximizing sum_t max(0, crit_frac*load_t - pf_t*PV_ref), i.e. critical energy not covered by
PV (what storage must supply). Also reports the PV-free (raw critical energy) windows (PV_ref=0).
pf_t = PVWatts v8 hourly AC kW per kW-DC (tilt 20, az 180, losses 14%, DC:AC 1.2, inv eff 96%, TMY).
Note: load is 2018 actual weather, PV profile is TMY, so cloudy-day coincidence is not captured.

Usage: python worst_case_outage.py [load_csv] [pv_ref_kw ...]   (PVWatts key: env REOPT_API_KEY, else DEMO_KEY)
"""
import csv, datetime as dt, os, sys, requests

LAT, LON, YEAR, CRIT, HRS = 39.64679, -104.98093, 2018, 0.925, 6


def pvwatts_pf():
    r = requests.get("https://developer.nlr.gov/api/pvwatts/v8.json", timeout=60,
        headers={"X-Api-Key": os.environ.get("REOPT_API_KEY", "DEMO_KEY")}, params=dict(lat=LAT, lon=LON, system_capacity=1,
        azimuth=180, tilt=20, array_type=1, module_type=0, losses=14, dc_ac_ratio=1.2, inv_eff=96,
        timeframe="hourly"))
    if r.status_code >= 400:
        raise RuntimeError(f"PVWatts failed {r.status_code}")
    return [a / 1000.0 for a in r.json()["outputs"]["ac"]]


def windows(load, pf, pv_ref, top=3, gap=24):
    sc = sorted(((sum(max(0, CRIT * load[i + k] - pf[i + k] * pv_ref) for k in range(HRS)), i)
                 for i in range(len(load) - HRS + 1)), reverse=True)
    out = []
    for s, i in sc:
        if all(abs(i - j) >= gap for _, j in out):
            out.append((s, i))
        if len(out) == top:
            break
    return out


if __name__ == "__main__":
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/comstock-69593/reopt_upload_69593_hourly_kw.csv"
    refs = [float(x) for x in sys.argv[2:]] or [792, 400, 0]
    load = [float(r[0]) for r in csv.reader(open(csv_path)) if r]
    pf = pvwatts_pf()
    t0 = dt.datetime(YEAR, 1, 1)
    for ref in refs:
        print(f"\nPV ref {ref:g} kW")
        for s, i in windows(load, pf, ref):
            st = t0 + dt.timedelta(hours=i)
            print(f"  {st:%a %Y-%m-%d %H:00} +{HRS}h  steps {i+1}-{i+HRS}  unserved {s:,.0f} kWh")
