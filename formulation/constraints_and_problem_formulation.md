# Constraints and Problem Formulation: School PV + Battery Sizing

Running document. Append new constraints under **Constraints** and log each change in the **Change log**.
Status: DRAFT v0.2 (2026-11-12)

## 1. Objective

Build a DIY Gurobi model (Pyomo or gurobipy) that sizes PV (kW-DC) and battery (kW / kWh) for the Englewood MS/HS school site.

Reference, not used: earlier REopt v2/v3 runs exist (`reopt/westlake_reopt_v2_pv_battery_costs.md`) on an older load basis. They are not benchmarks, defaults, or targets for this model (Gavin: never default to REopt).

Objective (minimize annualized total cost):

```
min  Capex_ann(PV, P_b, E_b, interconnection)  + O&M
   + sum_t [ c_energy_t * g_t * dt ]            (grid energy charges)
   + sum_m [ c_demand * D_m ]  + fixed charges  (demand charges)
   - sum_t [ c_export_t * x_t * dt ]            (export credits)
   - REC revenue if applicable (no ITC assumed)
```

Equivalent to maximizing NPV vs. the no-DER baseline.

## 2. Decision variables

Sizing (first stage):
- `S_pv` PV size, kW-DC, bounds [0, S_pv_max] (S_pv_max TBD)
- `P_b` battery power, kW
- `E_b` battery energy, kWh
- `y_b` binary: battery built (needed if a fixed/constant cost applies)

Operation (per 15-min step t):
- `g_t` grid import, kW
- `x_t` grid export, kW
- `p^ch_t`, `p^dis_t` battery charge / discharge, kW
- `e_t` battery state of energy, kWh
- `pv_t` PV used, kW (<= available; curtailment allowed)
- `D_m` monthly billing demand, kW
- `u_t` binary: import vs. export (prevents simultaneous import/export), optional
- `z_t` binary: charge vs. discharge, optional (often unnecessary if round-trip losses make it non-binding)

## 3. Constraints

### 3.1 Power balance (each 15-min step t)
```
L_t + p^ch_t + x_t = g_t + p^dis_t + pv_t
pv_t <= a_t * S_pv          (a_t = PV capacity factor per kW-DC, from PVWatts-type data, TBD)
```

### 3.2 Battery
```
e_{t+1} = e_t + dt*(eta_ch * p^ch_t - p^dis_t / eta_dis)
SOC_min * E_b <= e_t <= SOC_max * E_b
0 <= p^ch_t, p^dis_t <= P_b
e_0 = e_T           (cyclic day/year)
```
Optional: C-rate bound `P_b <= E_b / h_min`, `P_b >= E_b / h_max`; annual throughput or cycle limit; degradation/replacement at year 10.

### 3.3 Tariff (Xcel; see section 4)
```
D_m >= g_t          for all t in month m          (demand charge; flat SG/PG)
D_m >= g_t (on-peak t only) for TOU demand variants
```
Monthly energy and fixed charges per tariff.

### 3.4 Interconnection / feeder (from Gavin, 2026-11-12)
- Site is served from a 13.8 kV feeder out of West Substation (115/13.8 kV), 0.6 mi away. Underground conduit is suitable for DER interconnection.
- Modeling:
  - Import limit: `g_t <= G_max`
  - Export limit: `x_t <= X_max` (set from feeder/transformer capacity; value TBD, see Open questions)
  - Interconnection capex line item: `C_ic` (fixed + per-kW term, covering the 0.6 mi underground run and switchgear; value TBD)
  - Optional: `S_pv_ac + P_b_dis <= X_max` if the inverter capacity, not the feeder, governs export

### 3.5 Export / net metering
- `sum_year x_t*dt <= 1.2 * annual_kWh_load` (120% net-metering cap; on 69593 = 1.2 x 1,178,976 = 1,414,771 kWh) and size <= service entrance capacity.
- Exports credited at energy-only value on PG (about 4-6 c/kWh, unconfirmed); not demand.
- Storage on the PV side of the production meter: non-exporting or PV-charged only (Rule 3853). Add `p^ch_t <= pv_t` if grid charging is not allowed behind that meter.

### 3.6 Physical / siting
- PV size bounded by roof area and/or ground-mount land (see site file). Earlier roof-area estimates were based on superseded building sizes and are removed; re-estimate roof area for the 69593 basis. Ground-mount land is available but not yet costed.
- `S_pv <= S_pv_max`; DC/AC ratio TBD.

### 3.7 Resilience / islanded operation (not yet modeled)

**Resiliency constraint (Gavin, 2026-11-12):** under an islanded event, cover 6 total hours of critical load. It can be met by EITHER solar OR battery (not necessarily both). Disjunctive form, with `w` in {0,1} (1 = battery-supported, 0 = PV-supported), `W` = the 6 h islanded window (start time TBD), big-M `M`:
```
Battery option (active if w = 1):
  P_b >= L^crit_t                                   for t in W        (power; peak ~740 kW)
  eta_dis*(SOC_max - SOC_min)*E_b >= sum_{t in W} L^crit_t * dt      (energy over 6 h)
PV option (active if w = 0):
  a_t * S_pv_ac >= L^crit_t                          for t in W        (PV alone covers every interval)
Linking: relax the inactive option with big-M, e.g. P_b >= L^crit_t - M*(1-w), a_t*S_pv_ac >= L^crit_t - M*w.
```
Open: which 6 h window governs (worst case vs. a design day), whether "6 total hours" means a continuous block or cumulative, and whether PV-only coverage requires the PV option to hold in every interval of the window or only in energy terms (PV is weather- and time-dependent).

- Critical load definition (Gavin, 2026-11-12): fans, interior lights, cooling, water systems. Heating is technically critical but the building is not assumed to have electric heating, so it is excluded.
- **Governing figure: 92.5% of load at peak** (Xcel gas-heated secondary group, n=110), because islanded sizing must meet critical load at the peak. Peak critical load = 0.925 x 800.17 kW = about 740 kW.
- Islanded power constraint (sizing): generation + battery discharge must cover critical load every interval: `pv_t + p^dis_t >= L^crit_t`, so in the peak interval `P_b + available PV >= ~740 kW`. Note PV output is not guaranteed at the peak; a battery-only (or battery + generator) case may govern. Peak is 2018-06-28 15:00 in the 69593 profile.
- Islanded energy: `e_t` must sustain `L^crit_t` over the outage duration (TBD); needs the interval-by-interval critical fraction `f_t`, `L^crit_t = f_t * L_t`, with f_t = 0.925 at the peak interval. The mapping of f_t away from the peak is a modeling choice still to define.
- Reference only: critical load is 75.1% of annual load (annual-average context; not a sizing driver).
- Candidates (not adopted): minimum SOC reserve `e_t >= R` for critical-load hours, or an islanded-mode scenario set.

## 4. Inputs / data

Load:
- **Load basis: ComStock building 69593** (Gavin, 2026-11-12). SecondarySchool, 175,000 sf, built 2004, VAV with air-cooled chiller and gas boiler reheat, Buckley AFB 2018 weather. 1,178,976 kWh/yr, average 134.59 kW, peak 800.17 kW (2018-06-28 15:00), LF 0.1682, electric heating share 0. Use as-is; no scaling.
- 15-min profile file for 69593: not yet saved in the project folder (TBD).
- Load-factor reference: `openei-co-schools/comstock_school_load_factor_summary.csv`

Tariff:
- `xcel-co-rates/sg_vs_pg_800kw_monthly.csv`, `xcel-co-rates/sg_vs_sgl_800kw_monthly.csv`
- Xcel SG* (flat demand): $91.79/mo fixed, dist $9.66/kW, G&T $18.11/kW (P1) / $24.34/kW (P2, summer), energy $0.04771/kWh
- PG* (primary service; was stated 2026-11-04, now TBD): $923.91/mo, dist $5.79/kW, G&T $18.63 / $24.42/kW
- *Tariff is TBD (Gavin, 2026-11-12). SG and PG are both candidates; model should accept either.

Costs / benchmark:
- All cost and financial parameters are TBD until Gavin specifies them: PV $/kW-DC and O&M, battery $/kW and $/kWh and O&M, replacement, discount rate, project life, escalation rates, interconnection capex.
- No ITC assumed (Gavin).

Other:
- Concept one-line: `microgrid/school_microgrid_one_line_concept.svg`
- Site/land: `englewood-hs-parcel/englewood_hs_area_estimate.png`
- Revenue screen: `revenue/xcel_co_revenue_opportunities.md`

## 5. Assumptions

- Time step dt = 0.25 h; one representative year (8,760 h, 35,040 steps), perfect foresight.
- PV profile source, tilt, mounting: TBD.
- Battery efficiencies and SOC bounds: TBD.
- School owner is tax-exempt: no MACRS/tax shield.
- **No ITC** (Gavin understands it to be gutted). Possible sensitivity only: 30% elective-pay ITC.
- Capex annualization (discount rate, life, battery replacement): TBD.
- Demand charge applied on 15-min peaks.

- Load: ComStock 69593 used unscaled (see Inputs).
## 6. Open questions

1. Tariff* undecided: SG or PG. Model should take either.
2. Import and export limits `G_max`, `X_max`, and the interconnection capex (0.6 mi underground at 13.8 kV, switchgear, protection, Xcel study fees).
3. Define the interval-by-interval critical-load fraction f_t (92.5% at peak governs power sizing; 75.1% annual is reference). The mapping matters for the islanded energy requirement.
4. Battery constant cost, replacement cost, and degradation.
5. Export value on the chosen tariff; Solar*Rewards REC tier (sources conflict: 4 / 3.75-4.75 / 3.5-4.5 c/kWh).
6. Whether grid charging of the battery is allowed (Rule 3853).
7. Resilience window: which 6 h window governs; continuous vs. cumulative; interval-wise vs. energy-wise PV coverage (see 3.7). Review of other resilience items pending Gavin's decision (see list in thread).
8. Gurobi license (academic vs. restricted size) for 35,040-step model; may need to use representative days.

## 7. Change log

| Date | Change |
|---|---|
| 2026-11-12 | Load basis changed to ComStock 69593 (175,000 sf, 1,178,976 kWh/yr, avg 134.59 kW, peak 800.17 kW, LF 0.1682), unscaled. SUPERSEDED: earlier 800 kW given / 168 kW derived basis and 58k-subset profiles; removed from doc. Roof estimates and net-metering cap recomputed or removed accordingly. |
| 2026-11-12 | Critical load defined (fans, interior lights, cooling, water systems; no electric heating). Initial 72.6% (superseded 58k-subset) replaced. |
| 2026-11-12 | Standing rule (Gavin): never default to REopt. Removed REopt benchmark tables/targets, REopt cost and financial defaults, ERP note, and placeholder battery/PV parameters; those are now TBD. REopt kept only as a labeled "reference, not used" note. |
| 2026-11-12 | Added resiliency constraint: cover 6 total hours of critical load under islanding, via EITHER PV or battery (disjunctive, binary w). Other resilience items flagged for Gavin's keep/drop decision; none deleted. |
| 2026-11-12 | Islanded sizing driven by 92.5% critical load at peak (about 740 kW of 800.17 kW); 75.1% annual demoted to reference only (per Gavin). |
| 2026-11-12 | Critical load set to 75.1% annual / 92.5% at peak (Xcel gas-heated secondary, n=110), time-varying fraction; replaces flat 72.6% (per Gavin). |
| 2026-11-12 | Tariff marked TBD (SG*/PG*); removed ITC from objective/assumptions/costs, kept as optional sensitivity (per Gavin). |
| 2026-11-12 | Created. Seeded objective, generic formulation, 13.8 kV West Substation feeder constraint (0.6 mi, underground), data links, REopt v2/v3 benchmarks. |
