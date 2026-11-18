# Uncertainties (Agent A)
Doc pages: [W1] https://developer.nrel.gov/docs/energy-optimization/reopt/v3 (only names GET /api/reopt/stable, points elsewhere)
[W2] https://github.com/NatLabRockies/REopt-Analysis-Scripts/wiki/4.-API-endpoints (read via mirror) [W3] .../wiki/2.-Run-analyses-using-the-API (mirror)
[J1] https://natlabrockies.github.io/REopt.jl/stable/reopt/inputs/  [J2] .../reopt/outputs/

- Endpoints: POST {base}/stable/job, GET {base}/stable/job/{run_uuid}/results [W2,W3]. base https://developer.nrel.gov/api/reopt. `stable` = v3.
- api_key: W2 says "API_KEY parameter must be added to url"; W3 shows no key on POST. I send ?api_key= on both. Header X-Api-Key not verified.
- Status strings: only "Optimizing..." and "optimal" documented [W3]. Error/infeasible strings undocumented; I treat any status not starting with optimizing/queued/processing/running/pending as terminal; exit 0 only for "optimal".
- Rate limits: none found in REopt docs; generic developer.nrel.gov limits not verified. Script polls every 10 s, retries 429/5xx with backoff.
- Field names (J1): Site.latitude/longitude; ElectricLoad.loads_kw/year; ElectricTariff.blended_annual_energy_rate, blended_annual_demand_rate; PV.installed_cost_per_kw, om_cost_per_kw, federal_itc_fraction, macrs_option_years, macrs_bonus_fraction, min_kw, max_kw; ElectricStorage.installed_cost_per_kw/_per_kwh, total_itc_fraction; Financial.analysis_years, offtaker_discount_rate_fraction, offtaker_tax_rate_fraction.
- Ambiguous: blended_annual_demand_rate units ($/kW-month) assumed; "no tax incentives" encoded as macrs_option_years 0, bonus 0, tax rate 0 (MACRS default not confirmed); ElectricLoad.year 2023 chosen (non-leap); weekday 8-16 interpreted as hours 8..15.
- Outputs (J2): Financial.initial_capital_costs, ...after_incentives; PV.size_kw; ElectricStorage.size_kw/size_kwh; ElectricTariff.year_one_energy_cost_before_tax / demand. Financial.npv is NOT listed in J2 (added by combine_results with BAU); assumed present in API outputs.
- Echoed inputs live under response "inputs" [W3]; server may add defaults.
- Nothing validated live; dry-run only.
