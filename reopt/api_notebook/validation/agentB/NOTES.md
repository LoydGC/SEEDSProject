# Uncertainties (agent B, REopt v3 hosted API)

Doc sources:
- A: https://developer.nrel.gov/docs/energy-optimization/reopt/v3 (overview only; no endpoints/fields)
- B: https://github.com/NatLabRockies/REopt-Analysis-Scripts/wiki/2.-Run-analyses-using-the-API (read via a mirror)
- C: .../wiki/4.-API-endpoints (same repo, mirror)
- D: https://nrel.github.io/REopt.jl/v0.33/reopt/inputs and /dev/reopt/inputs
- E: https://nrel.github.io/REopt.jl/stable/reopt/outputs/
- F: https://developer.nrel.gov/docs/api-key/

Confirmed: POST {base}/stable/job -> {"run_uuid"} (B,C); GET .../job/{uuid}/results (B,C); api_key query param, also works on POST; X-Api-Key header alt (F); stable == v3 (C).
Input names (D): Site latitude/longitude; ElectricLoad loads_kw, year; ElectricTariff blended_annual_energy_rate, blended_annual_demand_rate; PV installed_cost_per_kw, om_cost_per_kw, min_kw, max_kw, federal_itc_fraction, macrs_option_years, macrs_bonus_fraction; ElectricStorage installed_cost_per_kw, installed_cost_per_kwh, total_itc_fraction, macrs_*; Financial analysis_years, offtaker_discount_rate_fraction, offtaker_tax_rate_fraction.

Uncertain:
1. PV installed_cost_per_kw/om_cost_per_kw/min_kw: listed in v0.33 page, NOT in the dev page's PV list. Hosted API may pin an older/newer REopt.jl; check GET /stable/job/inputs or /help.
2. "No tax incentives": no single switch. I set federal_itc_fraction/total_itc_fraction=0, macrs_option_years=0, macrs_bonus_fraction=0. Docs only state macrs_option_years=0 disables MACRS for some techs, not explicitly PV/storage (inferred). offtaker_tax_rate_fraction=0 is my interpretation; remove if you only meant incentives.
3. Custom flat tariff: I used blended_annual_energy_rate/blended_annual_demand_rate (D). Docs do not say if demand rate is applied per-month on each month's peak (assumed). Other fields (e.g. elec_cost_escalation_rate_fraction) left at defaults, so NPV depends on defaults.
4. ElectricLoad.year: set 2022 (documented default when loads_kw given; non-leap). Weekday pattern computed for 2022; hours 8..15 inclusive treated as "8:00-16:00".
5. Status strings: only "Optimizing..." (running) and "optimal" (done) are documented (B,C). Error/infeasible/timed-out strings are undocumented; script treats anything not optimizing/queued/running as terminal and returns it with messages. 404 right after POST is retried.
6. Output names: PV.size_kw, ElectricStorage.size_kw/size_kwh, Financial.initial_capital_costs confirmed (E). Financial.npv is described as added by combine_results (needs BAU run) - assumed present in API results. ElectricTariff.year_one_energy_cost_before_tax / year_one_demand_cost_before_tax NOT confirmed in E (ElectricTariff outputs section is "Missing docstring"); names from memory. Parser returns null if absent. Check GET /stable/job/outputs.
7. Rate limits: not documented on F or elsewhere I could reach; default poll interval 5 s, HTTP 429 backs off. NREL keys are known elsewhere to be hourly-limited, but not confirmed here.
8. Docs host naming: nrel.gov vs nlr.gov / NatLabRockies vs NREL org (rebrand); base URL developer.nrel.gov/api/reopt used per B/C. A page said the full-list paths omit the "stable/" prefix.
9. Wiki pages were fetched through a third-party GitHub mirror, not github.com directly.
10. No live call made; --dry-run and --results-file tested only offline.
