# REopt API run: `englewood_abb6_corrected` (2026-11-18)

## Current case: `englewood_abb6_corrected_multi` (Gavin chose 2026-11-18)
Same inputs as below, but the outage uses REopt's multiple-outage form (`outage_start_time_steps=[4262]`, `outage_durations=[6]`, `Site.min_resil_time_steps=6`), so `soc_min_applies_during_outages=false` takes effect.
| | Multi-outage (current) | Single-outage (below) | No outage |
|---|---|---|---|
| PV (kW-DC) | **602** | 675 | 198 |
| Battery (kW / kWh) | **534 / 2,405** | 524 / 2,636 | 129 / 481 |
| NPV | **-$573,655** | -$703,703 | +$192,314 |
| Capex | **$2,016,983** | $2,205,630 | $552,140 |
| Year-1 bill (BAU $200.2k) | **$55.7k** | $49.7k | $137.3k |
| Year-1 demand / energy cost | **$26.5k / $18.1k** | $23.0k / $15.6k | $89.3k / $36.9k |
| Peak grid demand (BAU 788 kW) | 179 kW | 159 kW | 607 kW |
Outage (Wed Jun 27 13:00-19:00): critical 2,662 kWh = PV 591 kWh (22%) + battery 2,070 kWh (78%), 0 unserved. Battery SOC goes 100% -> 0% across the window. Cost of resilience vs no outage: $766k NPV.

**Tariff screen (2026-11-18):** Schedule PG-CPP was screened out as ineligible. It requires a monthly load factor above 30% in each of the prior 12 months, and 69593's monthly load factor is below 30% from May to September (June 0.22). A and B stay on Schedule PG.

---
## Earlier single-outage run (superseded)

Two runs submitted via `reopt_client` (host developer.nlr.gov), both `optimal`:
- **With outage:** worst-case window, Wed 2018-06-27 13:00-19:00 (steps 4262-4267), 92.5% critical load.
- **No outage (financial-only):** same scenario with the outage keys removed.

Full result files (2.9 MB each) are in project files `reopt/api_notebook/results/`; the repo has a trimmed `englewood_abb6_corrected_results_summary.json` (scalars plus the outage-window dispatch) and the request JSONs (load series elided).

## Results
| | Web abb6 Resilience | Web abb6 Financial | **API corrected, with outage** | **API corrected, no outage** |
|---|---|---|---|---|
| PV (kW-DC) | 792 | 737 | **675** | **198** |
| Battery (kW / kWh) | 415 / 1,248 | 267 / 793 | **524 / 2,636** | **129 / 481** |
| NPV vs BAU | +$327,025 | +$395,888 | **-$703,703** | **+$192,314** |
| Capex (before = after incentives here) | $1.97M before, $1.00M after | $1.67M before, $0.85M after | **$2,205,630** | **$552,140** |
| Year-1 bill (BAU $200.1k) | $38.5k | $56.3k | **$49.7k** | **$137.3k** |
| Year-1 demand cost (BAU $137.8k) | $31.8k | $44.5k | **$23.0k** | **$89.3k** |
| Year-1 energy cost (BAU $51.2-51.3k) | $18.4k | $20.7k | **$15.6k** | **$36.9k** |
| Peak grid demand (BAU 788 kW) | n/a | n/a | 159 kW | 607 kW |

With outage: PV exports 197 MWh/yr (export benefit $8,392/yr); battery exports 0. PV LCOE $0.108/kWh (web run with ITC/MACRS: $0.058).

## Outage served (steps 4262-4267, from the dispatch series)
- Critical load 2,662 kWh: **PV 663 kWh (25%), battery 1,999 kWh (75%), grid 0**.
- PV output is only 695 kWh in the window, because PV fades at 14:00 and from 15:00 while load stays about 580-625 kW until 17:00.
- Battery starts the window at 100% SOC (pre-charged by perfect foresight) and ends at **20% SOC**. Peak battery discharge 524 kW (step 4263), which equals the battery power size.

## Does the outage bind? Yes, strongly
- Resilience costs **$896k of NPV** ($192k -> -$704k), $1.65M more capex, 5.5x the battery energy (481 -> 2,636 kWh) and 3.4x the PV (198 -> 675 kW). PV rises because it carries 25% of the window and shaves demand.
- Battery energy is set almost exactly by the window: 1,999 kWh / (0.96 inverter x sqrt(0.975)) / 0.8 usable = 2,636 kWh. Power (524 kW) is set by the peak hour of the window.

## Why this differs from the web abb6 run
1. **No ITC, MACRS, TPO and 0% tax** roughly doubles the effective net capex. The financial-only system shrinks from 737 kW / 793 kWh to 198 kW / 481 kWh, and NPV drops from $396k to $192k. Removing battery net metering also removes the export arbitrage (battery exports were 110 MWh/yr in the web run).
2. **Worst-case window.** The web run's Jun 28 10:00-16:00 window needed 1,077 kWh from storage at 792 kW PV, versus 1,846 kWh here. The battery therefore has to supply 1,999 kWh instead of 1,183 kWh.
3. **20% SOC floor binds because of how the outage is modeled (confirmed in REopt.jl source).** The applied inputs echo `soc_min_applies_during_outages = false`. That flag is read only in `src/constraints/outage_constraints.jl` (the multiple-outage model, `outage_start_time_steps`). The preset uses the single-outage form (`outage_start_time_step`/`outage_end_time_step`), which REopt splices into the normal dispatch. There the general minimum-SOC constraint in `storage_constraints.jl` ("Constraint (4j)") applies at every time step with no outage exception. So the battery can never go below 20%, whatever the flag says. The web app's report labels results "Outage 1", which is the multiple-outage path, so the flag applied there and the battery drained to about 0% (1,183 kWh delivered of 1,248 kWh). Draining to 0% here would need about 2,109 kWh instead of 2,636 kWh. To get Gavin's intended behavior, switch the preset to `outage_start_time_steps=[4262]`, `outage_durations=[6]`, `outage_probabilities=[1.0]` and `Site.min_resil_time_steps=6`. In that form the battery's SOC at outage start is limited to its normal dispatch SOC, rather than a free pre-charge.

## Applied-inputs check
All preset values were echoed back unchanged. Defaults filled in that are not in the preset:
- `ElectricStorage.size_class` = 3 (400-10,000 kW) was chosen automatically. The no-outage run warns that the 129 kW optimum is outside that class; costs are explicit, so this is ignorable.
- `PV.can_wholesale` and `can_export_beyond_nem_limit` = true, with the default $0 wholesale rate. `allow_simultaneous_export_import` = true.
- `Financial.value_of_lost_load_per_kwh` = 0 and `microgrid_upgrade_cost_fraction` = 0 (the web "30%" was a post-processing slider only).
- Settings: HiGHS, 0.1% tolerance, `add_soc_incentive` true, `run_bau` true, climate and health costs not in the objective (same as web).
- Solver note: "binary variable for net metering choice".

## Caveats
- Hourly demand savings are overstated (REopt caution): peak grid demand falling from 788 kW to 159 kW leans on perfect foresight.
- PV profile is TMY; the worst window was picked at a 792 kW PV reference, and the optimum PV is 675 kW. At 675 kW the top window moves to Thu Jun 28 11:00-17:00 (steps 4284-4289), needing 1,972 kWh from storage versus 1,966 kWh for the modeled window (4262-4267) and 1,999 kWh delivered by the battery. So the design covers it on energy, within about 1.4%. A power check on that window was not done, and a re-run with the Jun 28 window or multi-outage would confirm.
- PG tariff (`69bdaaa62fd47e7aa2021d1b`) confirmed applied: "Primary General Service (Schedule PG)", PSCo, effective 2026-01-01. Still flagged for later review.
