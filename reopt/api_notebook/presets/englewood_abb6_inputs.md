# Englewood run abb6: every input (REopt web app, report `20261118_Englewood_abb6.pdf`)

Page refs are PDF pages of the report. **Source** column: **Gavin** = entered by Gavin in the web app (report "Your Inputs"); **Default** = REopt default shown under "Default Inputs"; **Derived** = computed here for the API.
Status: reproduction only. No API call has been made. Field names are REopt v3 (`NatLabRockies/REopt.jl` source); confirm with `GET /stable/help`.
Presets: `englewood_abb6_as_run.json` (reproduces this table) and `englewood_abb6_corrected.json` (red-flag fixes). Load with `reopt_client.load_preset(name)`.

## Gavin's inputs (p.14-15)
| Input | Value | API field | Page | Source |
|---|---|---|---|---|
| Technologies | PV, Battery | `PV`, `ElectricStorage` | 14 | Gavin |
| Goals | Cost-savings, Resilience | (implicit via outage) | 14 | Gavin |
| Site location | 3800 S Logan St, Englewood CO (39.64679, -104.98093) | `Site.latitude/longitude` | 14 | Gavin |
| Space available | Roofspace, 175,000 sf | `Site.roof_squarefeet`, `PV.location="roof"` | 14 | Gavin |
| URDB rate | PSCo Primary General Service (Schedule PG) | `ElectricTariff.urdb_label` = `69bdaaa62fd47e7aa2021d1b` | 14 | Gavin (label id from project notes, **unverified**) |
| Compensation | Net metering, full retail | (NEM active when limit > 0) | 14 | Gavin |
| Net metering limit | 900 kW | `ElectricUtility.net_metering_limit_kw` | 14 | Gavin |
| Battery can net meter | Yes | `ElectricStorage.can_net_meter` | 14 | Gavin (**red flag**) |
| Load profile | Uploaded `reopt_upload_69593_hourly_kw.csv` (8760, 1,178,976 kWh/yr) | `ElectricLoad.loads_kw` (+ `year=2018`, ComStock AMY2018; web run likely used REopt default year) | 14, 9 | Gavin |
| Third party ownership | Yes | `Financial.third_party_ownership` | 14 | Gavin (**red flag**; defaults page shows No) |
| Cambium location | West Connect North | n/a (emissions only, not in objective) | 14 | Gavin |
| PV size class | Large Commercial (101-2,000 kW) | cost default only | 15 | Gavin |
| PV array type | Rooftop, fixed | `PV.array_type=1` | 15 | Gavin |
| Battery size class | Large Commercial (400-10,000 kW) | cost default only | 15 | Gavin |
| Outages | 1 | | 15 | Gavin |
| Outage start | Jun 28, 10 am | `ElectricUtility.outage_start_time_step=4283` (Derived) | 15 | Gavin |
| Outage duration | 6 h | `outage_end_time_step=4288` (Derived) | 15 | Gavin |
| Critical load | Percent, 92.5% | `ElectricLoad.critical_load_fraction=0.925` | 15 | Gavin |

## Defaults used (p.16-19)
| Input | Value | API field | Page |
|---|---|---|---|
| Sector | Commercial/Industrial | (default) | 16 |
| Solver / tolerance / timeout | HiGHS / 0.1% / 600 s | web-app only | 16 |
| PV can net meter | Yes | `PV.can_net_meter=true` | 16 |
| Excess export beyond annual purchases | $0/kWh | `ElectricTariff.export_rate_beyond_net_metering_limit` (default 0) | 16 |
| Load adjustment | 100% | none | 16 |
| Analysis period | 25 yr | `Financial.analysis_years` | 16 |
| Host discount / tax | 6.24% / 26% | `offtaker_discount_rate_fraction`, `offtaker_tax_rate_fraction` | 16 |
| Escalation: electricity / O&M | 1.66% / 2.5% | `elec_cost_escalation_rate_fraction`, `om_cost_escalation_rate_fraction` | 16 |
| Third-party owner discount / tax | 6.24% / 26% | `owner_discount_rate_fraction`, `owner_tax_rate_fraction` | 16 |
| Emissions/health costs (CO2 $51/t etc.) | defaults | not in objective; omitted | 16-17 |
| PV capital / O&M | $1,772/kW-DC / $18/kW-DC-yr | `installed_cost_per_kw`, `om_cost_per_kw` | 17 |
| PV min / max size | 0 / Unlimited | `min_kw`; max omitted | 17 |
| PV module / azimuth / tilt | Standard / 180 / 20 | `module_type=0`, `azimuth`, `tilt` | 17 |
| PV DC:AC / losses | 1.2 / 14% | `dc_ac_ratio`, `losses` | 17 |
| Rooftop power density | 0.01 kW-DC/sf | `PV.kw_per_square_foot` | 18 |
| PV federal ITC | 30% | `PV.federal_itc_fraction` | 18 |
| PV state/utility incentives, rebates, PBI | all 0 | omitted | 18 |
| PV MACRS | 5 yr, 100% bonus | `macrs_option_years=5`, `macrs_bonus_fraction=1.0` | 18 |
| Battery energy / power cost | $278/kWh / $527/kW (Large Commercial class defaults) | `installed_cost_per_kwh`, `installed_cost_per_kw` | 18 |
| Battery constant cost | $0 | `installed_cost_constant` | 18 |
| Battery O&M | 4.0% of upfront | `om_cost_fraction_of_installed_cost` | 18 |
| Grid charging / dispatch | Yes / cost optimal (perfect foresight) | `can_grid_charge`, `dispatch_strategy="optimized"` | 19 |
| Battery replacement costs | $0/kWh, $0/kW, $0 const, year 10 | `replace_cost_*`, `*_replacement_year` | 19 |
| Battery min/max kWh, kW, duration | 0 / Unlimited | `min_*`; max omitted | 19 |
| Rectifier / round trip / inverter eff | 96% / 97.5% / 96% | `rectifier_efficiency_fraction`, `internal_efficiency_fraction`, `inverter_efficiency_fraction` | 19 |
| Battery min / initial SOC | 20% / 50% | `soc_min_fraction`, `soc_init_fraction` | 19 |
| Battery ITC / rebate | 30% / $0 | `total_itc_fraction`, `total_rebate_per_kw` | 19 |
| Battery MACRS | 5 yr, 100% bonus | `macrs_option_years`, `macrs_bonus_fraction` | 19 |
| ERP availability (post-hoc, not an input to the optimization) | battery 97%, PV 98%, max outage 6 h | `/erp` endpoint overrides | 8-9 |

## Not an API input / not reproduced
Microgrid upgrade cost (30%) and avoided outage cost ($5/kWh/yr) on p.7-8 are post-processing sliders, not in the optimization.
`soc_min_applies_during_outages` defaults to `false` in the API, which is consistent with the battery draining to ~0% in the outage (p.6-7).

## Reference results (for checking a future API run, p.2, 5, 9-10)
| | Resilience | Financial |
|---|---|---|
| PV (kW-DC) | 792 | 737 |
| Battery (kW / kWh) | 415 / 1,248 | 267 / 793 |
| NPV | $327,025 | $395,888 |
| Capex before / after incentives | $1,969,352 / $1,003,353 | $1,667,905 / $849,751 |
Outage: PV 2,732 kWh + battery 1,183 kWh serve 3,914 kWh of critical load (p.6-8).

## Corrected preset changes (Gavin's decisions, 2026-11-18)
- No ITC, no MACRS/bonus (PV and battery), `third_party_ownership=false`, battery `can_net_meter=false`.
- Tax rates 0 (`offtaker_tax_rate_fraction`, `owner_tax_rate_fraction`): tax-exempt school.
- PV/battery costs stay at the REopt Large Commercial class defaults ($1,772/kW; $527/kW + $278/kWh). No separate cost numbers exist.
- Outage = worst case: Wed 2018-06-27 13:00-19:00, steps 4262-4267 (see `englewood_worst_case_outage.md`).
- `soc_min_applies_during_outages` stays false (battery may drain to 0% in an outage): Gavin's decision.
- PG tariff kept for now; to be reviewed later.
