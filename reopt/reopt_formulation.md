---
title: "REopt Optimization Formulation — PV + Battery + Grid + Outage Subset"
subtitle: "Extracted from REopt.jl v1.0.1 (the Julia/JuMP core called by REopt_API)"
---

# 0. Scope, provenance, and how to read this

**Reference only.** This is context for the DIY Gurobi model. Nothing here is adopted into the SEEDS model or `formulation/constraints_and_problem_formulation.md`. All REopt defaults listed are REopt's, not project values.

**Where the model actually lives.** `NatLabRockies/REopt_API` is a Django wrapper. It does not contain the optimization model. Its Julia service (`julia_src/`) pins the Julia package `REopt` **v1.0.1** (`julia_src/Manifest.toml`, `[[deps.REopt]]`), whose source is `NatLabRockies/REopt.jl`. This document is extracted from REopt.jl at commit `35abb01` (v1.0.1, 2026-10-28). The JuMP model is built by `build_reopt!` in `src/core/reopt.jl`.

**Scope extracted (electricity-only subset).** PV, `ElectricStorage` (battery), grid purchases/exports, electric tariff (energy, demand, tiers, export), electric load balance, financial/cost factors, and outage/resilience modeling (deterministic single outage and stochastic multiple-outage "MG" model). Optional battery degradation is included.

**Not extracted** (present in REopt.jl, irrelevant to PV + battery): CHP, generator-sizing detail, boiler, chillers, ASHP, GHP, steam turbine, CST, wind, thermal storage, flexible HVAC, emissions accounting, renewable-fraction constraints, production-based incentives, off-grid operating reserves, and the SAM-based fixed-dispatch strategies. Where a term from one of these appears in an equation, it is marked "(other techs)" and dropped from the simplified forms.

**Citations** are `file:line` relative to `REopt.jl/src/` unless noted. The tables in §1–§3 map math symbols to Julia variable names.

**Two modeling conventions to keep in mind**

* REopt is a **single-year** dispatch model. Lifecycle economics enter through scalar present-worth factors multiplying year-1 quantities (§2.2). There are no explicit year-by-year variables except in the optional degradation model (§6).
* Power variables are in kW; energy balances multiply by the step length $h$ (`hours_per_time_step` $=1/$`time_steps_per_hour`). The default time step is hourly.

# 1. Sets and indices

| Symbol | Code | Meaning |
|---|---|---|
| $\mathcal{T}$ | `p.time_steps` | all time steps in the year, $1,\dots,8760/h$ |
| $\mathcal{T}^{g}$, $\mathcal{T}^{0}$ | `time_steps_with_grid`, `time_steps_without_grid` | steps with / without grid. $\mathcal{T}^{0}$ is the deterministic outage window `[outage_start_time_step, outage_end_time_step]`; empty when no single outage is set (`reopt_inputs.jl:1221`) |
| $\mathcal{G}$ | `p.techs.elec` | electricity-producing techs, here $\{\text{PV}\}$ (PV, Wind, Generator, CHP in general) |
| $\mathcal{P}\subseteq\mathcal{G}$ | `p.techs.pv` | PV arrays (multiple allowed, each with its own name/location) |
| $\mathcal{B}$ | `p.s.storage.types.elec` | electric storage, here $\{\text{ElectricStorage}\}$ |
| $\mathcal{M}$ | `p.months` | months $1..12$ |
| $\mathcal{T}_m$ | `electric_tariff.time_steps_monthly[m]` | steps in month $m$ |
| $\mathcal{R}$, $\mathcal{T}_r$ | `p.ratchets`, `tou_demand_ratchet_time_steps[r]` | TOU demand periods and their steps |
| $\mathcal{L}_e,\mathcal{L}_d,\mathcal{L}_{tou}$ | `n_energy_tiers`, `n_monthly_demand_tiers`, `n_tou_demand_tiers` | pricing tiers |
| $\mathcal{U}$ | `electric_tariff.export_bins` | export bins $\subseteq\{\text{NEM},\text{WHL},\text{EXC}\}$ |
| $\mathcal{U}_t$, $\mathcal{U}_b$ | `export_bins_by_tech/storage` | bins a tech / storage may export to |
| $\mathcal{S}$ | `electric_utility.scenarios` | outage-duration scenarios $1..|$`outage_durations`$|$ |
| $\mathcal{Z}$ | `outage_start_time_steps` | candidate outage start steps $t_z$ |
| $\mathcal{O}$ | `outage_time_steps` | relative outage steps $1..\max_s D_s$, with $D_s$ = `outage_durations[s]` |

Outage-time indexing wraps around the year: $\omega(t)=((t-1)\bmod N)+1$ with $N=8760/h$ (`utils.jl:2`).

# 2. Parameters and financial factors

## 2.1 Technology and storage inputs (after preprocessing)

| Symbol | Code | Meaning |
|---|---|---|
| $\pi_{t,\tau}$ | `p.production_factor[t,ts]` | normalized production, kW-AC per kW-DC. For PV from NREL PVWatts (`get_production_factor`) or a user series |
| $\lambda_t$ | `p.levelization_factor[t]` | lifetime degradation/escalation levelization (§2.2); $=1$ for non-PV |
| $\bar{k}_t,\underline{k}_t,k^{ex}_t$ | `max_sizes`, `min_sizes`, `existing_sizes` | size bounds; $\bar k = k^{ex}+$`max_kw`, $\underline k = k^{ex}+$`min_kw` (`reopt_inputs.jl:645-648`) |
| $c_t$ | `p.cap_cost_slope[t]` | **net-present** capital cost per kW after ITC, depreciation, rebates (§2.3) |
| $o_t$ | `p.om_cost_per_kw[t]` | fixed O&M \$/kW-yr |
| $\ell_\tau$ | `electric_load.loads_kw[ts]` | site load (kW) |
| $\ell^{c}_\tau$ | `electric_load.critical_loads_kw[ts]` | critical load (kW), used during outages |
| $r^{e}_{\tau,j}$ | `electric_tariff.energy_rates[ts,tier]` | energy price \$/kWh |
| $r^{x}_{u,\tau}$ | `electric_tariff.export_rates[u][ts]` | export price \$/kWh, **stored as negative numbers** (`electric_tariff.jl:428-430`), so a "benefit" is a negative cost |
| $\eta^{ch},\eta^{dis},\eta^{gc}$ | `charge_efficiency`, `discharge_efficiency`, `grid_charge_efficiency` | storage efficiencies; $\eta^{gc}=\eta^{ch}$ if grid charging allowed else 0 |
| $\sigma^{min},\sigma^{0}$ | `soc_min_fraction`, `soc_init_fraction` | min SOC fraction; initial SOC fraction |
| $v_\tau$ | `value_of_lost_load_per_kwh[ts]` | value of lost load (stochastic outage model) |
| $\rho_s$ | `outage_probabilities[s]` | scenario probability |

## 2.2 Present-worth factors (`reopt_inputs.jl:1116-1214`, `utils.jl:11-80`)

All financial inputs are fractions. $Y$ = `analysis_years`. $e$ = `elec_cost_escalation_rate_fraction`, $e_{om}$ = `om_cost_escalation_rate_fraction`, $d_{off}$ / $d_{own}$ = offtaker / owner discount rates, $\tau_{off}$ / $\tau_{own}$ = offtaker / owner tax rates, $\delta$ = PV `degradation_fraction`.

Escalating annuity (cost growth begins in year 1; value is rounded to 5 decimals in code):

$$
\text{annuity}(Y,a,d)=\sum_{n=1}^{Y}\left(\frac{1+a}{1+d}\right)^n = x\,\frac{1-x^{Y}}{1-x},\quad x=\frac{1+a}{1+d}\ \ (=Y \text{ if } x=1)
$$

$$
\text{pwf}_e=\text{annuity}(Y,e,d_{off}),\qquad
\text{pwf}_{om}=\text{annuity}(Y,e_{om},d_{own})
$$

PV levelization factor (degradation begins in year 2; ratio of degraded-and-escalated to escalated annuity, so that multiplying year-1 production by $\lambda\cdot\text{pwf}_e$ values lifetime energy):

$$
\lambda_{PV}=\frac{\sum_{n=1}^{Y}\dfrac{(1+e)^n}{(1+d_{off})^n}(1-\delta)^{n-1}}{\text{pwf}_e}
$$

Third-party ownership factor (1.0 unless `third_party_ownership = true`):

$$
\phi=\frac{\text{annuity}(Y,0,d_{off})\,(1-\tau_{off})}{\text{annuity}(Y,0,d_{own})\,(1-\tau_{own})}
$$

## 2.3 Net-present capital cost per unit (`utils.jl:83-130`, `cost_curve.jl:71-`)

`effective_cost` converts an installed cost $C$ (\$/kW or \$/kWh) into a net-present cost. Notation: $\iota$ = ITC fraction (`federal_itc_fraction` / `total_itc_fraction`), $\kappa$ = `macrs_itc_reduction`, $\beta$ = `macrs_bonus_fraction`, $\mu_k$ = MACRS schedule fractions (5- or 7-yr), $\tau=\tau_{own}$, $d=d_{own}$, $C^{rep}$ = replacement cost at year $y^{rep}$ (zero if $y^{rep}\ge Y$), $\varrho$ = rebate per unit.

$$
\begin{aligned}
B^{dep}&=C\,(1-\kappa\iota)\,(1-\beta) \quad\text{(depreciable basis after ITC reduction and bonus)}\\
S_0&=0,\quad S_1=\tau\big(\mu_1B^{dep}+\beta\,C(1-\kappa\iota)\big)+\iota C,\quad S_k=\tau\mu_kB^{dep}\ (k\ge 2)\\
\text{tax savings}&=\sum_{k\ge 1}\frac{S_k}{(1+d)^k}\\
C^{net}&=\max\!\Big(0,\; C-\text{tax savings}+\frac{C^{rep}(1-\tau)}{(1+d)^{y^{rep}}}-\varrho\Big)
\end{aligned}
$$

Notes: ITC and bonus depreciation are taken at end of year 1; cash incentives are non-taxable and (applied before this function) reduce the ITC basis; result is floored at 0 and rounded to 4 decimals.

* **Tech slope** $c_t$: `cost_curve()` applies this to `installed_cost_per_kw`, with federal/state/utility %, rebates and caps. With no capped incentives and a single cost point it is one slope, `cap_cost_slope[t]` (`reopt_inputs.jl:575`); otherwise the tech becomes **segmented** (§5.7).
* **Storage**: $c^{kW}_b$ = `net_present_cost_per_kw` (inverter replacement year `inverter_replacement_year`), $c^{kWh}_b$ = `net_present_cost_per_kwh` (battery replacement year, then minus `total_rebate_per_kwh`), and $c^{0}_b$ = `net_present_cost_cost_constant` (`electric_storage.jl:504-545`).

# 3. Decision variables

All variables are $\ge 0$ unless noted (`reopt.jl:651-784`).

| Variable | Index | Units | Meaning |
|---|---|---|---|
| `dvSize[t]` | $t\in\mathcal{G}$ | kW | installed size of tech $t$ (includes existing) |
| `dvPurchaseSize[t]` | $t\in\mathcal{G}$ | kW | new kW purchased beyond existing |
| `dvRatedProduction[t,ts]` | $t,\tau$ | kW | rated (pre-factor) production. Actual production $=\pi_{t\tau}\lambda_t\,\text{dvRatedProduction}$ |
| `dvCurtail[t,ts]` | $t,\tau$ | kW | curtailed production |
| `dvProductionToStorage[b,t,ts]` | $b,t,\tau$ | kW | tech $t$ output charging storage $b$ |
| `dvDischargeFromStorage[b,ts]` | $b,\tau$ | kW | storage discharge (all destinations) |
| `dvGridToStorage[b,ts]` | $b,\tau$ | kW | grid power charging storage |
| `dvStoredEnergy[b,ts]` | $b$, $\tau\in\{0\}\cup\mathcal{T}$ | kWh | state of charge (SOC), index 0 = initial |
| `dvStoragePower[b]` | $b$ | kW | storage power rating |
| `dvStorageEnergy[b]` | $b$ | kWh | storage energy capacity |
| `dvGridPurchase[ts,tier]` | $\tau,j$ | kW | grid import, by energy tier |
| `dvProductionToGrid[t,u,ts]` | $t,u,\tau$ | kW | export of tech output to bin $u$ |
| `dvStorageToGrid[b,u,ts]` | $b,u,\tau$ | kW | export of storage discharge to bin $u$ |
| `dvPeakDemandMonth[m,tier]` | $m$ | kW | monthly peak billed demand |
| `dvPeakDemandTOU[r,tier]` | $r$ | kW | TOU-period peak billed demand |
| `MinChargeAdder` | scalar | \$ | amount added to meet utility minimum charge |
| `binIncludeStorageCostConstant[b]` | binary | – | 1 if battery built (only created when a cost constant $\neq 0$) |
| `binNoGridPurchases[ts]` | binary | – | prevents simultaneous import/export (only if `allow_simultaneous_export_import = false`) |
| `binNEM`, `binWHL` | binary | – | net-metering / wholesale choice (only if NEM limit $\ne$ interconnection limit, or both WHL and NEM present) |
| `binEnergyTier`, `binMonthlyDemandTier`, `binTOUDemandTier` | binary | – | tier selection (only when $>1$ tier) |
| `dvSegmentSystemSize`, `binSegment` | segmented techs | kW, bin | cost-curve segments (§5.7) |

**Outage (stochastic "MG") variables** (`reopt.jl:744-775`), indexed $s\in\mathcal{S}$, $z\in\mathcal{Z}$, $o\in\mathcal{O}$:

| Variable | Meaning |
|---|---|
| `dvMGsize[t]` | capacity of tech $t$ usable in the microgrid, $\le$ `dvSize` |
| `dvMGRatedProduction[t,s,tz,ts]` | rated production during outage (free sign, bounded by §5.8) |
| `dvMGProductionToStorage[t,s,tz,ts]`, `dvMGCurtail[t,s,tz,ts]` | charging and curtailment during outage |
| `dvMGDischargeFromStorage[s,tz,ts]`, `dvMGStoredEnergy[s,tz,0:maxD]` | outage storage dispatch and SOC |
| `dvUnservedLoad[s,tz,ts]` | critical load not served (kW) |
| `dvMaxOutageCost[s]` | worst-case (over $z$) outage cost for scenario $s$ |
| `dvMGTechUpgradeCost[t]`, `dvMGStorageUpgradeCost` | cost to make tech/storage microgrid-capable |
| `binMGTechUsed[t]`, `binMGStorageUsed` | microgrid usage binaries |

# 4. Objective function

REopt minimizes **lifecycle cost (LCC)** of energy plus a small set of penalty terms (`reopt.jl:512-591`).

$$
\min\ \ \text{Costs} + \text{ObjectivePenalties}
$$

with (electric PV + battery subset, other-tech terms dropped)

$$
\begin{aligned}
\text{Costs} =\;& \underbrace{\phi\sum_{t\in\mathcal{G}\setminus\mathcal{G}^{seg}} c_t\, x^{buy}_t + \text{(segment cost, §5.7)}}_{\text{TotalTechCapCosts}} \\
&+ \underbrace{\phi\Big(\sum_{b} c^{kW}_b\, P_b+\sum_{b} c^{kWh}_b\, E_b + c^{0}_b\, z_b\Big)}_{\text{TotalStorageCapCosts}}\\
&+ (1-\tau_{own})\Big[\underbrace{\phi\,\text{pwf}_{om}\sum_{t} o_t\,k_t}_{\text{TotalPerUnitSizeOMCosts}} + \underbrace{\phi\,\text{pwf}_{om}\,f^{om}\,\text{ElectricStorageCapCost}}_{\text{ElectricStorageOMCost}}\Big]\\
&+ (1-\tau_{off})\;\text{TotalElecBill}\\
&+ \text{(outage terms, only if outages modeled)}\ \ \text{ExpectedOutageCost}+\text{mgTotalTechUpgradeCost}+\text{dvMGStorageUpgradeCost}+\text{ExpectedMGFuelCost}\\
&+ \text{degr\_cost} - \text{residual\_value}\quad\text{(only if } \texttt{model\_degradation})
\end{aligned}
$$

where $x^{buy}_t$ = `dvPurchaseSize[t]`, $k_t$ = `dvSize[t]`, $P_b$ = `dvStoragePower`, $E_b$ = `dvStorageEnergy`, $z_b$ = `binIncludeStorageCostConstant`, $f^{om}$ = `om_cost_fraction_of_installed_cost`, and

$$
\text{ElectricStorageCapCost}=\sum_b\big(C^{kW}_b P_b + C^{kWh}_b E_b + C^{0}_b z_b\big)
$$

uses **installed (not net-present) costs** $C$. When degradation is modeled the per-kWh term is removed from the O&M base (`reopt.jl:436-442`).

**Electric bill** (`electric_utility_constraints.jl:453-518`):

$$
\begin{aligned}
\text{TotalElecBill} =\;& \underbrace{\text{pwf}_e\, h \sum_{\tau}\sum_{j} r^e_{\tau j}\, g_{\tau j}}_{\text{energy}}
+ \underbrace{\text{pwf}_e\sum_{m}\sum_{j} r^{d}_{mj}\,\hat g_{mj}}_{\text{monthly demand}}
+ \underbrace{\text{pwf}_e\sum_{r}\sum_{j} r^{tou}_{rj}\,\hat g^{tou}_{rj}}_{\text{TOU demand}} \\
&+ \underbrace{\text{pwf}_e\,(12\,F)}_{\text{fixed monthly charge}}
+ \text{TotalExportBenefit}
+ \text{TotalCPCharges}
+ 0.999\,\text{MinChargeAdder}
\end{aligned}
$$

* $g_{\tau j}$ = `dvGridPurchase`, $\hat g$ = `dvPeakDemandMonth`, $\hat g^{tou}$ = `dvPeakDemandTOU`, $F$ = `fixed_monthly_charge`.
* **Export benefit** is negative cost: $\text{TotalExportBenefit}=\text{NEM}+\text{EXC}+\text{WHL}$ benefit expressions, each $\text{pwf}_e\,h\sum_\tau r^x_{u\tau}\big(\sum_t x^{prod}_{t,u,\tau}+\sum_b x^{stor}_{b,u,\tau}\big)$ with $r^x<0$ (§5.5).
* **Minimum charge**: $\text{TotalMinCharge}=\max(\text{annual\_min\_charge},12\cdot\text{min\_monthly\_charge})$. `MinChargeAdder` $\ge$ TotalMinCharge $-$ (energy + demand + export + fixed). The 0.999 weight avoids an arbitrary tie between the adder and other charges (the remaining 0.001 is added back when reporting).
* The tariff terms use $\text{pwf}_e$ (offtaker discount, electric-escalation). Production terms carry $\lambda_t$ inside the constraints so that value-of-energy and the bill stay consistent (note in `utils.jl:54-65`).

**Objective penalties** (`reopt.jl:568-580`, not part of reported LCC):

$$
\text{ObjectivePenalties} = \underbrace{0.0001\sum_{s,z}\sum_{o=1}^{D_s} u_{s,z,o}}_{\text{min. unserved load in every outage, not just the worst}}\;\;-\;\underbrace{\frac{\sum_{b,\tau} \text{dvStoredEnergy}_{b\tau}}{8760/h}}_{\text{only if } \texttt{add\_soc\_incentive}}
$$

with $u$ = `dvUnservedLoad`.

# 5. Constraints

Equation tags (e.g., "(4g)") are REopt's own comment labels from the source.

## 5.1 Technology sizing (`tech_constraints.jl:2-61`)

$$
\underline{k}_t\le k_t\le \bar{k}_t,\quad x^{buy}_t\ \ge\ k_t-k^{ex}_t\qquad \forall t\in\mathcal{G}
$$

PV and wind are **non-turndown** (`techs.no_turndown`, `techs.jl:12`): rated production is pinned to size at every step (7d),

$$
\text{dvRatedProduction}_{t\tau}=k_t\qquad\forall t\in\text{no\_turndown},\ \tau\in\mathcal{T}
$$

so actual PV output is $\pi_{t\tau}\lambda_t k_t$. Curtailment is allowed unless `can_curtail=false` (then `dvCurtail` is fixed to 0, `tech_constraints.jl:64`).

**PV siting.** For each location $\ell\in\{\text{roof},\text{ground},\text{both}\}$ with a binding limit:
$\sum_{t\in\mathcal{P}} k_t\,\mathbb{1}[\text{loc}_t=\ell]\le K^{max}_\ell$, where $K^{max}_{roof}=k^{ex}+\text{roof\_sqft}\cdot$`kw_per_square_foot`, $K^{max}_{ground}=k^{ex}+\text{land\_acres}/$`acres_per_kw`, $K^{max}_{both}$ is the sum (`reopt_inputs.jl:598-670`, `tech_constraints.jl:5-7`).

## 5.2 Production allocation (4d)/(4e) (`load_balance.jl:74-100`)

Production sent to storage, curtailed, or exported cannot exceed what is produced. With grid ($\tau\in\mathcal{T}^g$), when export bins exist:

$$
\sum_{b}x^{pv\to b}_{t\tau}+\text{curt}_{t\tau}+\sum_{u\in\mathcal{U}_t}x^{prod}_{t,u,\tau}\ \le\ \pi_{t\tau}\lambda_t\,\text{dvRatedProduction}_{t\tau}
$$

(without export bins, drop the export term). During a deterministic outage ($\tau\in\mathcal{T}^0$) the same inequality holds with no export term. REopt also adds an equivalent export-bin inequality (8e) (`electric_utility_constraints.jl:13-17`).

## 5.3 Electric storage

**Sizing** (`storage_constraints.jl:2-36`): with $\underline{E},\bar{E},\underline{P},\bar{P}$ = `min/max_kwh`, `min/max_kw`, and $\underline{H},\bar{H}$ = `min/max_duration_hours`:

$$
\underline{E}\le E_b\le\bar{E},\qquad \underline{P}\le P_b\le\bar{P},\qquad \underline{H}\,P_b\le E_b\le \bar{H}\,P_b
$$

If $\bar{P}=0$ or $\bar{E}=0$ the storage variables are all fixed to zero (`reopt.jl:211-225`).

**Initial SOC** (4a) (`storage_constraints.jl:39-54`): either

$$
\text{SOC}_{b,0}=\sigma^{0}E_b\quad\text{(default)},\qquad\text{or}\qquad \text{SOC}_{b,0}=\text{SOC}_{b,N}\ \ \text{if } \texttt{optimize\_soc\_init\_fraction}
$$

REopt does **not** force the final SOC back to the initial SOC unless the second option is used (commented out in source for feasibility reasons).

**SOC bounds** (4n),(4j):

$$
\sigma^{min}E_b\ \le\ \text{SOC}_{b\tau}\ \le\ E_b\qquad\forall\tau\in\mathcal{T}
$$

**Discharge power cap**: $P_b\ge d_{b\tau}$ where $d$ = `dvDischargeFromStorage`.

**SOC dynamics** (4g). With grid:

$$
\text{SOC}_{b\tau}=\text{SOC}_{b,\tau-1}+h\Big(\eta^{ch}\sum_{t\in\mathcal{G}}x^{pv\to b}_{t\tau}+\eta^{gc}\,x^{g\to b}_{b\tau}-\frac{d_{b\tau}}{\eta^{dis}}\Big)\qquad\tau\in\mathcal{T}^g
$$

During a deterministic outage ($\tau\in\mathcal{T}^0$) the grid-charge term is dropped. No self-discharge/standby loss is modeled for electric storage.

**No simultaneous charge/discharge (4h)**: REopt does not use binaries. It limits charging alone so SOC cannot exceed capacity:

$$
E_b\ \ge\ \text{SOC}_{b,\tau-1}+h\Big(\eta^{ch}\sum_t x^{pv\to b}_{t\tau}+\eta^{gc}\,x^{g\to b}_{b\tau}\Big)
$$

**Combined power cap (4i)**:

$$
P_b\ \ge\ d_{b\tau}+\sum_{t}x^{pv\to b}_{t\tau}+x^{g\to b}_{b\tau}\qquad\forall\tau\in\mathcal{T}
$$

Power is shared between charging and discharging: the sum, not each, is limited by $P_b$.

**Grid charging off**: if `can_grid_charge=false`, $x^{g\to b}_{b\tau}$ is fixed to 0 for $\tau\in\mathcal{T}^g$. **Grid-to-storage $\le$ grid purchase (8c)**: $\sum_j g_{\tau j}\ge\sum_b x^{g\to b}_{b\tau}$ (`storage_constraints.jl:328-335`).

**Export from storage (4d)**: $\sum_{u}x^{stor}_{b,u,\tau}\le d_{b\tau}$.

**Optional**: average-SOC floor $\frac{1}{8760/h}\sum_\tau\text{SOC}_{b\tau}\ge \sigma^{avg}E_b$ (4k); fixed SOC series $\pm$ tolerance (4l); a binary "cost constant" link $E_b\le\bar{E}\,z_b$ when a fixed battery cost is used (`storage_constraints.jl:151-154`).

## 5.4 Electric load balance (8a)/(8b) (`load_balance.jl:3-71`)

**With grid**, $\tau\in\mathcal{T}^g$ (PV + battery + export-bin form):

$$
\underbrace{\sum_{t}\pi_{t\tau}\lambda_t\,\text{dvRated}_{t\tau}}_{\text{PV production}}+\sum_b d_{b\tau}+\sum_j g_{\tau j}
=\sum_{t}\Big(\sum_b x^{pv\to b}_{t\tau}+\text{curt}_{t\tau}+\sum_{u}x^{prod}_{t,u,\tau}\Big)+\sum_b\sum_{u}x^{stor}_{b,u,\tau}+\sum_b x^{g\to b}_{b\tau}+\ell_\tau
$$

Other terms on the right (other techs, dropped here): cooling load/COP, electric heaters, GHP electric draw, and a subtraction of the existing-chiller baseline.

**Without grid, grid-connected run** ($\tau\in\mathcal{T}^0$): same balance with no grid terms, serving **critical load** $\ell^{c}_\tau$:

$$
\sum_{t}\pi_{t\tau}\lambda_t\,\text{dvRated}_{t\tau}+\sum_b d_{b\tau}=\sum_t\Big(\sum_b x^{pv\to b}_{t\tau}+\text{curt}_{t\tau}\Big)+\ell^{c}_\tau
$$

Every balance is an **equality**: surplus production must go to storage, export, or `dvCurtail`. There is no explicit unserved-load slack in the deterministic-outage balance (the problem is infeasible if critical load cannot be met); unserved load exists only in the stochastic model (§5.8). An off-grid mode replaces $\ell^c$ with $\ell^c\cdot\text{dvOffgridLoadServedFraction}_\tau$ and adds an annual served-fraction floor.

## 5.5 Grid imports, export, and net metering (`electric_utility_constraints.jl:2-236`)

Only built when the tariff has export bins ($\mathcal{U}\ne\varnothing$).

**Transmission limit** $\forall\tau\in\mathcal{T}^g$:
$$
\sum_{t,u}x^{prod}_{t,u,\tau}+\sum_{b,u}x^{stor}_{b,u,\tau}+\sum_j g_{\tau j}\ \le\ \text{transmission\_limit\_kw}
$$

**Net metering (NEM) energy limit (9c)**: annual NEM exports cannot exceed annual grid purchases:
$$
h\sum_\tau\Big(\sum_{t\in\text{NEM}}x^{prod}_{t,\text{NEM},\tau}+\sum_{b\in\text{NEM}}x^{stor}_{b,\text{NEM},\tau}\Big)\ \le\ h\sum_{\tau,j}g_{\tau j}
$$

**NEM size limit and the binary.** Let $K^{nem}$ = `net_metering_limit_kw`, $K^{ic}$ = `interconnection_limit_kw`.

* If $K^{nem}=K^{ic}$ and no wholesale export: no binary. $\sum_{t\in\text{NEM}}k_t\le K^{ic}$ and $\text{NEM\_benefit}=\text{pwf}_e\,h\sum_\tau r^x_{\text{NEM},\tau}(\cdot)$ directly. (Batteries can export but are **excluded** from both size limits.)
* Otherwise a binary $\text{binNEM}$ is created: $\sum_{t\in\text{NEM}}k_t\le K^{nem}$ if binNEM=1, $\le K^{ic}$ if binNEM=0; the NEM benefit and all NEM export are forced to 0 when binNEM=0 (indicator constraints if the solver supports them, big-M otherwise). With wholesale: $\text{binNEM}+\text{binWHL}=1$ (one or the other, never both). EXC (excess beyond NEM limit) shares the NEM binary.
* Benefit variables are bounded below by a large negative `max_bene` so a negative-cost benefit stays finite.

**No simultaneous import and export** (only if `allow_simultaneous_export_import=false`, `electric_utility_constraints.jl:339-365`): binary $b^{ng}_\tau$ with
$$
\sum_j g_{\tau j}+\sum_b x^{g\to b}_{b\tau}\le M(1-b^{ng}_\tau),\qquad \sum_{t,u}x^{prod}_{t,u,\tau}+\sum_{b,u}x^{stor}_{b,u,\tau}\le M\,b^{ng}_\tau
$$
with $M=\max\ell+\sum_b\bar P_b$ (plus thermal-load maxima).

## 5.6 Tariff structure

**Monthly peak demand (11d)** (`electric_utility_constraints.jl:246-292`): $\forall m,\ \tau\in\mathcal{T}_m$,
$$
\sum_{j\in\mathcal{L}_d}\hat g_{mj}\ \ge\ \sum_{j\in\mathcal{L}_e}g_{\tau j}
$$
Billed demand is **grid import after PV and storage**, so PV/battery reduce it. With $>1$ demand tier, binaries $\beta_{mj}$ select the tier: $\hat g_{mj}\le M_{mj}\beta_{mj}$, $\beta_{m,j}\le\beta_{m,j-1}$, $\beta_{mj}M_{m,j-1}\le\hat g_{m,j-1}$ (tier $j$ opens only when tier $j-1$ is full).

**TOU peak demand (12d)** (`:295-328`): $\forall r,\ \tau\in\mathcal{T}_r$: $\sum_j\hat g^{tou}_{rj}\ge\sum_{j}g_{\tau j}$, with the same tier-binary scheme.

**Energy tiers (10a-c)** (`:373-398`): with $>1$ energy tier, $h\sum_{\tau\in\mathcal{T}_m}g_{\tau j}\le\beta_{mj}M_{mj}$, tier ordering $\beta_{mj}\le\beta_{m,j-1}$, and tier $j-1$ must be full ($\beta_{mj}M_{m,j-1}\le\sum_{\tau\in\mathcal{T}_m}g_{\tau,j-1}$).

**Demand lookback / ratchet (12e,f)** (`:406-437`): with lookback percent $\varpi>0$, billed monthly demand $\ge\varpi\times$ the highest peak in the lookback months (either a fixed month set or a trailing range).

**Coincident peak (14a)** (`:440-450`): $\forall\text{ period }q,\tau\in\mathcal{T}_q$: $\hat g^{cp}_q\ge\sum_jg_{\tau j}$; cost $=\text{pwf}_e\sum_q r^{cp}_q\hat g^{cp}_q$.

**Minimum charge** (`:331-336`): see §4.

## 5.7 Capital cost curves (`cost_curve_constraints.jl:1-86`, `reopt.jl:402-416`)

If a tech has one slope, $\text{TotalTechCapCosts}=\phi\,c_t\,x^{buy}_t$, a linear cost. If it has incentive caps or multiple cost-vs-size points, it is **segmented**. For segment $s$ with bounds $[\underline{a}_s,\bar{a}_s]$ and intercept $y_s$:

$$
\underline{a}_s\,\text{bin}_s\le q_s\le\bar{a}_s\,\text{bin}_s,\quad \sum_s \text{bin}_s\le 1,\quad \sum_s q_s=x^{buy}_t,\quad x^{buy}_t=k_t-k^{ex}_t
$$
$$
\text{cost}_t=\phi\sum_s\big(c_{t,s}\,q_s+y_s\,\text{bin}_s\big)
$$

REopt's default PV and battery costs are size-class dependent (`pv_defaults.json`, `electric_storage_defaults.json`; see §9), so default PV in a given size range can already be a segmented (binary) problem if a cost curve is used.

## 5.8 Outage and resilience modeling

REopt has **two** outage mechanisms, plus a separate post-hoc simulator.

### (A) Deterministic single outage
`outage_start_time_step`/`outage_end_time_step` define $\mathcal{T}^0$. The grid is unavailable for those steps; PV and storage must serve $\ell^c_\tau$ via the no-grid balance (§5.4) and SOC dynamics (§5.3). The optimization jointly sizes for normal operation and this outage; if it cannot be met, the model is infeasible. SOC at the outage is whatever the normal-operation dispatch leaves.

### (B) Stochastic multiple outages ("MG" model) (`outage_constraints.jl`)
Triggered when `outage_durations` is non-empty. For each duration scenario $s$ (probability $\rho_s$, length $D_s$) and each start step $t_z$ in `outage_start_time_steps`, a separate outage dispatch is modeled over relative steps $o=1..D_s$. Absolute step $\omega_{z,o}=\omega(t_z+o-1)$.

**Effective production factor** (`outage_effective_production_factors`, `:3-36`): $\pi^{o}_{t,\omega}=(\pi_{t\omega}+\text{unavailability}_{t\omega})\cdot\text{outage\_production\_fraction}_t$ (for PV: $\pi\cdot$`outage_production_fraction`, default 1.0).

**Unserved load (effective load balance)** (`:38-49`):
$$
u_{s,z,o}=\ell^{c}_{\omega_{z,o}}-\sum_{t\in\mathcal{G}}\Big(\pi^{o}_{t\omega}\lambda_t\,r^{mg}_{t,s,z,o}-x^{mg\to b}_{t,s,z,o}-\text{curt}^{mg}_{t,s,z,o}\Big)-d^{mg}_{s,z,o}
$$
with $r^{mg}$ = `dvMGRatedProduction`, $d^{mg}$ = `dvMGDischargeFromStorage`, $u\ge0$. So $u>0$ when production plus discharge fall short of critical load.

**Minimum survival time** (`site.min_resil_time_steps`, `:52-58`): $u_{s,z,o}\le0\ \ \forall o\le$ `min_resil_time_steps` $=\,$$R^{min}$. Critical load must be **fully met for the first $R^{min}$ steps of every outage start/duration** (only if $R^{min}\le\max_sD_s$).

**Outage cost** (`:60-66`): worst case over start times, expected over scenarios:
$$
\text{dvMaxOutageCost}_s\ \ge\ \text{pwf}_e\sum_{o=1}^{D_s}v_{\omega_{z,o}}\,u_{s,z,o}\ \ \forall z,\qquad
\text{ExpectedOutageCost}=\sum_s\rho_s\,\text{dvMaxOutageCost}_s
$$
Defaults: $v=$ `value_of_lost_load_per_kwh` $=1.00$ \$/kWh.

**Microgrid production** (`:152-168`):
$$
x^{mg\to b}_{t,s,z,o}+\text{curt}^{mg}_{t,s,z,o}\le\pi^{o}_{t\omega}\lambda_t\,r^{mg}_{t,s,z,o},\qquad 0\le r^{mg}_{t,s,z,o}\le \text{dvMGsize}_t
$$

**Renewables cannot be turned down** (`:408-438`): for non-dispatchable techs (PV), $r^{mg}=\text{dvMGsize}_t$ when $\text{binMGTechUsed}_t=1$, $=0$ otherwise (big-M or indicator). And **PV alone cannot form a microgrid**: $\text{binMGTechUsed}_{PV}\le\sum_{\text{dispatchable}}\text{binMGTechUsed}+\text{binMGStorageUsed}$ (with only PV + storage this reduces to $\text{binMGStorageUsed}\ge\text{binMGTechUsed}_{PV}$).

**Microgrid storage dispatch** (`:319-388`):
$$
\begin{aligned}
&\text{SOC}^{mg}_{s,z,0}\le\text{SOC}_{b,t_z}\quad\text{(start-of-outage SOC at most the grid-run SOC at that step)}\\
&\text{SOC}^{mg}_{s,z,o}=\text{SOC}^{mg}_{s,z,o-1}+h\Big(\eta^{ch}\sum_tx^{mg\to b}_{t,s,z,o}-\tfrac{d^{mg}_{s,z,o}}{\eta^{dis}}\Big)\\
&P_b\ge d^{mg}_{s,z,o}+\sum_tx^{mg\to b}_{t,s,z,o},\qquad E_b\ge \text{SOC}^{mg}_{s,z,o}\\
&\text{SOC}^{mg}_{s,z,o}\ge\sigma^{min}E_b\quad\text{only if } \texttt{soc\_min\_applies\_during\_outages}\ (\text{default false})
\end{aligned}
$$
Storage can be charged or discharged only if $\text{binMGStorageUsed}=1$ (big-M $=\bar P_b$ or indicator). During outages storage can only be charged by on-site production, not grid.

**Microgrid sizing and upgrade cost** (`:131-149, 60-128`):
$$
\text{dvMGsize}_t\ \ge\ \text{binMGTechUsed}_t,\qquad P_b\ge\text{binMGStorageUsed}\ \ (\text{1 kW minimum})
$$
$$
\text{dvMGsize}_t\le k_t\ \ \ (\text{or}\ =k_t \text{ if } \texttt{mg\_tech\_sizes\_equal\_grid\_sizes})
$$
$$
\text{dvMGTechUpgradeCost}_t\ \ge\ \psi\,\phi\,c_t\,\text{dvMGsize}_t\ \text{ if binMGTechUsed}_t=1
$$
$$
\text{dvMGStorageUpgradeCost}\ \ge\ \psi\cdot\text{TotalStorageCapCosts}\ \text{ if binMGStorageUsed}=1
$$
with $\psi$ = `microgrid_upgrade_cost_fraction` (default **0**: no extra cost to make the equipment outage-capable). Costs enter the objective (§4).

**Resilience is therefore expressed as** (i) min-duration hard constraint (`min_resil_time_steps`), (ii) soft value-of-lost-load penalty weighted over scenarios and worst-case start times, and (iii) optional microgrid-upgrade capital cost.

### (C) Outage simulation (not an optimization)
`src/outagesim/` and REopt_API `resilience_stats/` evaluate survival probability / hours of a *given* system by dispatching it through outages at every possible start time (`outagesim/outage_simulator.jl`, called with `run_resilience_stats`). This is a post-optimization metric and is independent of the constraints above. Not extracted here.

## 5.9 Other constraints present (summary)

* **Capex bounds** (`cost_curve_constraints.jl:78-86`): optional $\underline{C}\le\text{InitialCapexNoIncentives}\le\bar{C}$ using installed (undiscounted, pre-incentive) costs.
* **Renewable electricity min/max fraction** (`renewable_energy_constraints.jl:13-24`): annual on-site (and optionally grid) renewable kWh $\ge$ or $\le$ fraction of annual load.
* **Emissions** (`emissions_constraints.jl`): optional annual/lifecycle emission reduction limits; costs included in objective if `include_climate_in_objective`/`include_health_in_objective`.

# 6. Optional battery degradation model (`battery_degradation.jl`, `reopt.jl:436-442, 496-503, 559-565`)

Enabled by `ElectricStorage.model_degradation = true`. Adds daily variables for $d\in\{1..365Y\}$ (large LP/MILP): average stored energy $\text{Eavg}_d$, daily charge/discharge energy per segment $\text{E}^{\pm}_{d,j}$, equivalent full cycles $\text{EFC}_d$, and state of health $\text{SOH}_d$ (kWh, not normalized).

$$
\begin{aligned}
&\text{Eavg}_d=\frac{1}{\text{steps/day}}\sum_{\tau\in d}\text{SOC}_{b\tau},\qquad \text{EFC}_d=\tfrac12\sum_j(E^{+}_{d,j}+E^{-}_{d,j})\\
&\text{SOH}_1=E_b,\qquad \text{SOH}_d=\text{SOH}_{d-1}-h\Big(k_{cal}\,\gamma\,\text{Eavg}_{d-1}\,d^{\gamma-1}+\sum_jk_{cyc,j}\,E^{-}_{d-1,j}\Big)\\
&\text{segment power: } \sum_j p^{ch}_{\tau j}=\sum_tx^{pv\to b}_{t\tau}+x^{g\to b}_{\tau},\ \ \sum_jp^{dis}_{\tau j}=d_\tau,\ \ h\,p^{ch}_{\tau j}\le f_j\,E_b
\end{aligned}
$$

with $k_{cal}$ = `calendar_fade_coefficient`, $\gamma$ = `time_exponent`, $k_{cyc,j}$ = `cycle_fade_coefficient[j]`, $f_j$ = `cycle_fade_fraction[j]`.

**Cost** ($m^{\$}_d$ = `maintenance_cost_per_kwh[d]` $=C^{kWh}(1-\text{decl})^{d/365}/(1+d_{own})^{d/365}$, with decl = `installed_cost_per_kwh_declination_rate`):

* *Augmentation strategy:* $\text{degr\_cost}=\sum_{d\ge2}m^{\$}_{d-1}(\text{SOH}_{d-1}-\text{SOH}_d)$; no residual value.
* *Replacement strategy:* binaries over months mark the first month SOH $<0.8E_b$; replacement cost is the maintenance cost summed over the number of replacements implied by that month, times $E_b$ (linearized with big-M $=\max(24\max\ell,\bar E)$); residual value credits the remaining useful life. The objective adds $\text{degr\_cost}-\text{residual\_value}$.

# 7. Solver settings and model type

* The problem is an **LP** with the PV + battery + grid + simple tariff set. It becomes a **MILP** when any of: tiered rates (energy/demand), `allow_simultaneous_export_import=false`, NEM limit $\ne$ interconnection limit, segmented cost curves, a battery cost constant, any outage modeling (MG binaries), or battery degradation (replacement strategy).
* REopt_API runs the Julia model with HiGHS, Cbc, SCIP, or Xpress (`julia_src/http.jl`), with `optimality_tolerance` (relative MIP gap) and `timeout_seconds` from request Settings.

# 8. Cross-check: how the pieces fit

1. Year-1 dispatch variables (normal operation) are cost-weighted by $\text{pwf}_e$ (bill) with PV production weighted by $\lambda_t$.
2. Capital and fixed O&M scale with size via net-present unit costs (§2.3).
3. Outage dispatch (if any) is a separate set of variables per scenario/start step that shares only the **sizes** ($k_t,P_b,E_b$) and the start-of-outage SOC bound with the normal-operation dispatch.

# 9. Selected REopt defaults (reference only; not project values)

| Item | REopt default | Source |
|---|---|---|
| Analysis period $Y$ | 25 yr | `financial.jl:16` |
| Offtaker / owner discount rate | 6.24% (sector default; commercial) | `financial.jl:12,15` |
| Offtaker / owner tax rate | 26% | `financial.jl:11,14` |
| Electricity escalation | 1.66%/yr (sector/region-dependent defaults file) | `financial.jl:6`, `data/sector_dependent_defaults.json` |
| O&M escalation | 2.5%/yr | `financial.jl:5` |
| Value of lost load | \$1.00/kWh | `financial.jl:17` |
| `microgrid_upgrade_cost_fraction` | 0.0 | `financial.jl:18` |
| MACRS | 5-yr; 100% bonus; ITC reduction 50% | `pv.jl`, `electric_storage.jl:167-209` |
| PV ITC | 30% | `pv.jl:5-53` |
| PV degradation | 0.5%/yr | `pv.jl:5-53` |
| PV losses / inverter eff. / DC-AC | 14% / 0.96 / 1.2 | `pv.jl:5-53` |
| PV O&M, installed cost | size-class table; large commercial (100–2000 kW): \$1,772/kW avg, O&M \$18/kW-yr | `data/pv/pv_defaults.json` |
| PV location | "both" (roof+ground) | `pv.jl:5-53` |
| PV `can_curtail` | true | `pv.jl:5-53` |
| Battery SOC min / init | 20% / 50% (off-grid init 100%; "backup" strategy min 80%) | `electric_storage.jl:205-207` |
| Battery efficiencies | internal 0.975, inverter 0.96, rectifier 0.96; charge $=0.96\cdot0.975^{0.5}$, discharge $=0.96\cdot0.975^{0.5}$ | `electric_storage.jl:172-181` |
| Battery size bounds | `max_kw` 1e5, `max_kwh` 1e6, durations $0$–100000 h | `electric_storage.jl:167-201` |
| Battery installed cost | size-class table; large commercial (400–10000 kW): \$527/kW + \$278/kWh | `data/energy_storage/electric_storage/electric_storage_defaults.json` |
| Battery replacement | inverter yr 10, battery yr 10 (replacement cost default \$0) | `electric_storage.jl:167-209` |
| Battery fixed O&M | 4% of installed cost per year | `electric_storage.jl:167-209` |
| Battery ITC | 30% | `electric_storage.jl:167-209` |
| Battery `can_grid_charge` | true (false if off-grid) | `electric_storage.jl:167-209` |
| Degradation defaults | calendar 1.16e-3, cycle 2.46e-5, time exponent 0.428, cost decline 5%/yr, strategy "augmentation" | `electric_storage.jl:152-160` |
| Net-metering limit | 0 kW; interconnection limit 1e9 kW | `electric_utility.jl:5-6` |
| `allow_simultaneous_export_import` | true | `electric_utility.jl:7` |
| Outage probabilities | `[1.0]`; `min_resil_time_steps` 0 | `electric_utility.jl:17`, `site.jl:11` |
| `outage_production_fraction` (PV) | 1.0 | `pv.jl:5-53` |

*Default values for PV, Financial, ElectricUtility and ElectricStorage are read from the keyword-default lists/docstrings (e.g. `pv.jl:5-53`, `financial.jl:5-24`, `electric_storage.jl:167-209`). Sector-dependent defaults (discount, tax, escalation) are overridden by `data/sector_dependent_defaults.json`.*

# 10. Observations (for reference; not recommendations)

* **PV is rigid in outages.** PV is non-turndown, and during outages it can't be reduced below `dvMGsize`; surplus must go to storage or `dvMGCurtail`.
* **Resilience is cost-based and start-time-worst-case.** The model minimizes the worst-case unserved-load cost over start steps, with an optional hard minimum-survival window. "Both PV or battery" alternation across hours isn't a separate constraint; it emerges from the balance equality.
* **Outage SOC link is an inequality.** $\text{SOC}^{mg}_{s,z,0}\le\text{SOC}_{b,t_z}$ allows the model to start an outage with less than the grid-run SOC; it never needs to start with more.
* **Source quirk.** The outage-storage "no simultaneous charge/discharge" constraint (`outage_constraints.jl:334-338`) is indexed only over `time_steps_without_grid` while referencing `s`, `tz`; in multi-outage runs that set is empty, so it adds nothing. The SOC upper bound `E_b >= dvMGStoredEnergy` and power cap constraints that follow do apply.
* **No final-SOC wrap** in the base dispatch unless `optimize_soc_init_fraction`; initial SOC is fixed at $\sigma^0 E_b$ otherwise.
* **Export rates are negative**, and NEM benefit is $0.999\times$ the energy rate (when no separate export rate is given), so net metering is slightly less valuable than avoided energy purchase (`electric_tariff.jl:161`).
* **Taxes enter linearly.** Owner/offtaker tax rates simply scale cost terms (deductibility), and capital depreciation/ITC enter only through the unit net-present costs.

# 11. Source index

| Topic | File (REopt.jl `src/`) |
|---|---|
| Model assembly, variables, objective | `core/reopt.jl` (variables 651-784; build 188-594) |
| Load balance, production caps | `constraints/load_balance.jl` |
| Storage sizing/dispatch | `constraints/storage_constraints.jl` |
| Tech sizing | `constraints/tech_constraints.jl` |
| Grid, export, NEM, demand, tiers, min charge, bill | `constraints/electric_utility_constraints.jl` |
| Cost curves, CAPEX | `constraints/cost_curve_constraints.jl` |
| Outage model | `constraints/outage_constraints.jl` |
| Battery degradation | `constraints/battery_degradation.jl` |
| Present-worth factors, `time_steps_with_grid` | `core/reopt_inputs.jl` (1116-1250) |
| Annuity, levelization, effective cost | `core/utils.jl` |
| Cost curve construction | `core/cost_curve.jl` |
| Inputs/defaults | `core/pv.jl`, `core/financial.jl`, `core/electric_utility.jl`, `core/site.jl`, `core/energy_storage/electric_storage.jl`, `core/electric_tariff.jl`, `data/` |
| REopt_API wiring | `REopt_API/julia_src/{http.jl,Project.toml,Manifest.toml}`, `reoptjl/` |
