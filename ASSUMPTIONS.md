# SEEDS assumptions and sources log

Living document. Future threads append or edit rows and bump the "Last updated" line. Created 2026-11-18.
**Current base case:** `englewood_abb6_b_itc_sr` (scenario B + 30% storage ITC + Solar*Rewards Tier 3). PV 801 kWdc / 667 kWac, battery 508 kW / 2,128 kWh, NPV +$362k.
**With microgrid controller:** `b_itc_sr_mgc`, NPV +$246.9k, sizing unchanged (row in section 10).

**Columns**
- **Set by:** `Gavin` = his decision. `REopt default` = a REopt.jl v1.0.1 / API default, never Gavin's choice. `Derived` = computed from other rows or files.
- **Verified:** `Yes` = the source was fetched or the file was read and the value confirmed. `Prior` = an earlier thread fetched it; this thread did not re-fetch. `No` = not fetched (search snippet, secondhand, or a decision with no document). `n/a` = a decision recorded in project memory or a thread message.
- **Paths** are project files under `/mnt/project-files/` (mirrored in the repo where the repo has them). Where no link exists, none is given.

Last updated: 2026-11-18 (Peak Partner Rewards screen added; financing row)

---

## 1. Load data

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Load basis | ComStock bldg **69593**: SecondarySchool, 175,000 sf, built 2004, VAV + air-cooled chiller, gas boiler, 1 story. Supersedes bldg 63547 and the earlier 800/168 kW basis. | Gavin (a judgment pick, not a rule) | Lineage notebook `comstock-lineage/comstock_lineage.ipynb` (PR 3, merged to main) | Yes (notebook outputs) | 2026-11-12 |
| Annual energy / avg / peak | 1,178,976 kWh; 134.59 kW; 800.17 kW at 2018-06-28 15:00 (interval end); LF 0.168. Used as-is, no scaling. | Derived | `comstock-69593/comstock_69593_15min_electricity_kw.csv`; notebook | Yes | 2026-11-12 |
| Dataset | NREL End-Use Load Profiles, ComStock `2025/comstock_amy2018_release_3`, 15-min, calendar 2018 actual weather, CC BY 4.0. Models are synthetic PUMA-level buildings, not metered sites. | Derived | OEDI S3 `oedi-data-lake/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/2025/comstock_amy2018_release_3/` (no web page; OpenEI submission 4520) | Yes (lineage notebook reads S3 anonymously) | 2026-11-03 |
| Utility filter | Xcel (PSCo) = `in.electric_utility_eia_code` 15466; 134 secondary, 110 gas-heated (electric heating share <1%). 69593 has 9 county rows, 6 Xcel; weight 4.151. | Derived | Lineage notebook | Yes | 2026-11-18 |
| REopt upload files | `reopt_upload_69593_hourly_kw.csv` (8,760, no header); 15-min version also saved. Rebuild exactly from the notebook. | Derived | `comstock-69593/` | Yes | 2026-11-18 |
| Load year in REopt | `ElectricLoad.year = 2018` (tariff weekday/weekend alignment only) | Derived | `presets/englewood_abb6_b_itc.json` `_meta` | Yes | 2026-11-18 |
| Hourly time step | 1 h (`time_steps_per_hour = 1`). Xcel bills demand on 15-min intervals, so demand savings may be overstated. | REopt default | Blind validation REPORT.md M2 (branch `claude/project-thread-32bcfb`) | Yes (file read) | 2026-11-18 |
| PV weather vs load weather | PV from REopt PVWatts TMY at the site; load is AMY 2018 (Buckley AFB). Cloudy-day coincidence not captured. | REopt default | Blind validation REPORT.md I1 | Yes | 2026-11-18 |
| Critical load, governing | **92.5% of load** (fans, interior lights, cooling, water systems; no electric heat). Peak critical about 740 kW. Used as `critical_load_fraction = 0.925` in every interval. | Gavin | Memory; `formulation/constraints_and_problem_formulation.md` s3.7. Value is the weighted 110-school group. | n/a (decision); group value Yes (notebook) | 2026-11-12 |
| Critical load, 69593 own peak | 95.8% (about 766 kW of 800). **Flag:** differs from the 92.5% used. | Derived | Lineage notebook (PR 3) | Yes | 2026-11-18 |
| Critical load, annual | 75.1% (75.3% per notebook). Reference only, not a sizing driver. | Derived | Memory; notebook | Yes | 2026-11-12 |
| Earlier profiles (not used) | Jeffco / Xcel 58k-sf secondary profiles, 43,900 sf campus profile; all superseded by 69593. | Gavin | `openei-co-schools/` | Yes (files exist) | 2026-11-03 |

## 2. Site and feeder

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Site | Englewood MS/HS, 3800 S Logan St, Englewood CO 80113 (39.64679, -104.98093). 239,000 GSF, opened 2015 (Wikipedia, per memory; no URL saved). | Gavin | Memory `englewood-hs-site` | Partly (site address and lat/lon are his inputs; GSF not re-checked) | 2026-11-04 |
| Land | About 34 ac (range 28-39) estimated from a satellite screenshot, +/-10%. Assessor/GIS blocked; parcel IDs unverified. | Derived | `englewood-hs-parcel/englewood_hs_area_estimate.png` | No | 2026-11-04 |
| Roof area for PV | 175,000 sf (69593 ComStock geometry); `kw_per_square_foot` 0.01 | Gavin (area); REopt default (density) | `englewood_abb6_inputs.md` p.14, 18 | Yes | 2026-11-18 |
| Feeder | 13.8 kV from West Substation (115/13.8 kV), 0.6 mi, underground conduit suitable for DER interconnection. | Gavin | Memory; `microgrid/school_microgrid_one_line_concept.png` | n/a (decision) | 2026-11-12 |
| Hosting capacity | 1-5 MW per Xcel hosting-capacity map; 1,000 kW low end used as the interconnection limit. **Not applied in current presets.** | Gavin | Memory (Gavin, 11-18). No map link saved. | No | 2026-11-18 |
| PV tilt / azimuth / array | 20 deg / 180 deg / rooftop fixed | REopt default | `englewood_abb6_inputs.md` p.17 | Yes | 2026-11-18 |

## 3. Tariff

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Rate schedule | Xcel/PSCo **Schedule PG** (primary), URDB `69bdaaa62fd47e7aa2021d1b`. $923.91/mo, dist $5.79/kW, G&T $18.63 (P1) / $24.42 (P2) per kW, eff. 2026-01-01. Gavin confirmed primary service 2026-11-04; the tariff is "TBD, review later". | Gavin (provisional) | https://apps.openei.org/USURDB/rate/view/69bdaaa62fd47e7aa2021d1b | Prior (WebFetch 2026-11-04; blind validator read the label in the results) | 2026-11-04 |
| PG in REopt | Demand billed on all-hours monthly max; no ratchet or minimum represented. Not checked against the tariff text. | Derived | Blind validation REPORT.md M2 | Yes (file read); tariff text No | 2026-11-18 |
| SG comparison | SG flat: $91.79/mo, dist $9.66/kW, G&T $18.11 / $24.34, $0.04771/kWh. https://apps.openei.org/USURDB/rate/view/69bda362beca13d34008ca0d. SG beat SGL (about $259k vs $490k/yr) at ~0.22 LF on the earlier 800 kW basis. | Derived | `xcel-co-rates/sg_vs_pg_800kw_monthly.csv`, `sg_vs_sgl_800kw_monthly.csv`; memory `xcel-co-commercial-rates` | Prior | 2026-11-04 |
| Rider amounts, TOU grids | Blank or unreadable in URDB web fetch; riders not included. | Derived | Memory | Yes (known gap) | 2026-11-04 |
| Energy-charge escalation | 1.66%/yr | **REopt default** | See section 8 | Yes | 2026-11-18 |

## 4. Export and net metering rules

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Net metering limit | 900 kW (`net_metering_limit_kw`). Cap in law is 120% of annual use and service entrance capacity; REopt counts only PV kWdc toward the 900 kW. | Gavin (value); REopt behavior Derived | `englewood_abb6_inputs.md`; Blind validation REPORT.md M3 | Yes | 2026-11-18 |
| Legal basis | C.R.S. 40-2-124 and 4 CCR 723-3-3664 (amended eff. 2023-12-15): 120% of avg annual use; monthly 1:1 kWh credit; year-end excess at AHIC (2.672 c/kWh for 2022, later values unverified) or roll-over election. No link saved. | Derived | Memory `xcel-co-export-compensation` | No (search/secondhand; xcelenergy.com and puc.colorado.gov blocked) | 2026-11-04 |
| Battery net metering (scenario B) | Battery may net meter only energy from on-site solar, not grid energy. REopt approximation: `can_net_meter = true`, `can_grid_charge = false` (loses grid-charged peak shaving). | Gavin | Memory (Gavin 11-18); legal basis Rule 3853 / C.R.S. 40-2-130 | n/a (decision); rule text No | 2026-11-18 |
| Export credit on PG | Energy-only value, about 4-6 c/kWh (inference, no demand credit). | Derived | Memory | No | 2026-11-04 |
| Export beyond NEM / annual excess | $0 (`export_rate_beyond_net_metering_limit`, `wholesale_rate` empty). Conservative vs Xcel avoided-cost payment. | REopt default | Blind validation REPORT.md I1 | Yes | 2026-11-18 |
| Battery counted vs interconnection | B's PV (about 667 kWac) + battery (508 kW) is about 1,175 kW of export capability; REopt does not count the battery toward limits. **Open flag.** | Derived | Blind validation REPORT.md M3 | Yes | 2026-11-18 |
| Standby charge | Likely exempt for PV alone (2017 tariff; check current). | Derived | Memory | No | 2026-11-04 |

## 5. Outage and resiliency

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Requirement | Islanded, cover **6 total hours** of critical load via EITHER solar OR battery. Other resiliency metrics pending Gavin's keep/drop decision. | Gavin | `formulation/constraints_and_problem_formulation.md` s3.7 | n/a (decision) | 2026-11-12 |
| Outage window | Wed 2018-06-27 13:00-19:00 (steps 4262-4267), 6 h, probability 1.0, `min_resil_time_steps = 6`. Chosen as max critical energy not covered by PV at a 792 kW PV reference. | Derived (rule), Gavin accepted | `presets/englewood_worst_case_outage.md`; `worst_case_outage.py` | Yes | 2026-11-18 |
| **Open flag** | Single start hour. The blind validator found other windows (e.g. 4284, Jun 28 11:00) need up to 2,301 kWh and 578 kW at A's PV size, more than A or B supplies; B's inverter is 507.7 kW vs 527-529 kW needed. Resilience claim should read "meets the Jun 27 13:00 window". | Derived | Blind validation REPORT.md H1 | Yes | 2026-11-18 |
| Battery SOC floor in outage | `soc_min_applies_during_outages = false` (battery may drain to 0%). Works only in the multi-outage form, which the current presets use. | Gavin | `presets/*.json` `_meta.decisions` | Yes | 2026-11-18 |
| Value of lost load | $0 (min-resilience forces full service) | REopt default | Blind validation REPORT.md I1 | Yes | 2026-11-18 |
| ERP / avoided outage cost / microgrid upgrade fraction | Not used in the DIY model. REopt web-report items (ERP 97%/98% availability, $5/kWh/yr avoided outage cost, 30% microgrid upgrade) were post-processing sliders. `microgrid_upgrade_cost_fraction = 0`. | REopt default | `englewood_abb6_inputs.md` | Yes | 2026-11-18 |

## 6. PV

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Installed cost | $1,772/kW-DC (REopt Large Commercial 101-2,000 kW class avg). Gavin has no costs of his own. | **REopt default** | `englewood_abb6_inputs.md` p.17; Blind validation I2 | Yes | 2026-11-18 |
| O&M | $18/kW-DC-yr | **REopt default** | same | Yes | 2026-11-18 |
| DC:AC / losses / module | 1.2 / 14% / standard | **REopt default** | `englewood_abb6_inputs.md` p.17 | Yes | 2026-11-18 |
| Degradation | 0.5%/yr; REopt levelizes (factor 0.95287), so "Year 1" outputs are averages | **REopt default** | Blind validation REPORT.md L2, I1 | Yes | 2026-11-18 |
| Size | 801 kWdc / 667 kWac in B_itc_sr (optimizer output, not an assumption) | Derived | `results/englewood_solar_rewards_comparison.md` | Yes | 2026-11-18 |

## 7. Battery

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Installed cost | $527/kW + $278/kWh, $0 constant (Large Commercial 400-10,000 kW class) | **REopt default** | `englewood_abb6_inputs.md` p.18 | Yes | 2026-11-18 |
| O&M | 4%/yr of installed cost (about $38k/yr in A). Stands in for augmentation. | **REopt default** | Blind validation REPORT.md M1 | Yes | 2026-11-18 |
| Replacement | $0, year 10. No degradation modeled. | **REopt default** | same | Yes | 2026-11-18 |
| Efficiency | Round trip 97.5% internal, 96% inverter, 96% rectifier (charge/discharge about 0.948) | **REopt default** | `englewood_abb6_inputs.md` p.19 | Yes | 2026-11-18 |
| SOC | Min 20%, initial 50% | **REopt default** | same | Yes | 2026-11-18 |
| Dispatch | Cost-optimal with perfect foresight of load and PV; can overstate demand savings | **REopt default** | Blind validation REPORT.md M2 | Yes | 2026-11-18 |
| Grid charging | Off in B (`can_grid_charge = false`) | Gavin | See section 4 | n/a | 2026-11-18 |
| Size | 508 kW / 2,128 kWh in B_itc_sr (optimizer output) | Derived | `results/englewood_solar_rewards_comparison.md` | Yes | 2026-11-18 |

## 8. Financial

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Discount rate (offtaker and owner) | **5%** going forward, to reflect school-district bond financing. Replaces the REopt default 6.24%. **Existing runs (including `b_itc_sr` and `b_itc_sr_mgc`) still use 6.24% until rerun.** Earlier sensitivity at fixed sizes: A goes from -$574k at 6.24% to +$31k at 3%. | Gavin | https://www.municipalbonds.com/news/2025/09/23/school-district-bonds-rally-as-federal-funding-cliff-approaches/ | No (link supplied by Gavin; not fetched by this thread) | 2026-11-18 |
| Discount rate, superseded | 6.24% (commercial cost of capital) | REopt default | Blind validation REPORT.md H2 | Yes | 2026-11-18 |
| Electricity escalation | 1.66%/yr | **REopt default** | same | Yes | 2026-11-18 |
| O&M escalation | 2.5%/yr | **REopt default** | same | Yes | 2026-11-18 |
| Analysis period | 25 years | **REopt default** | same | Yes | 2026-11-18 |
| Tax rates | 0 (tax-exempt school) | Gavin | `englewood_abb6_inputs.md`, corrected preset notes | n/a (decision) | 2026-11-18 |
| MACRS / bonus | None | Gavin | same | n/a | 2026-11-18 |
| Ownership | School-owned (third-party ownership off) | Gavin | same | n/a | 2026-11-18 |
| Solver | HiGHS, tolerance 0.1%, REopt v1.0.1 (API v3) | REopt default | Blind validation REPORT.md I1 | Yes | 2026-11-18 |
| **Financing** | Capex funded by a **school-district bond**. Bond discount rate set to 5% (see Discount rate row); term and issuance costs not yet specified. Runs not changed. | Gavin | Thread message 2026-11-18 ("Capex will be funded through a school district raised bond") | n/a (decision; message as received was cut off mid-sentence) | 2026-11-18 |
| Cost basis not set by Gavin | PV, battery, O&M, replacement, discount rate and escalation have never been chosen by Gavin. Sensitivity on them is open. | n/a | Blind validation REPORT.md H2, M1 | Yes | 2026-11-18 |

## 9. Incentives

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| **Storage ITC (standing rule)** | 30% 48E on storage only, school-owned via elective pay (IRC 6417). FEOC requirements assumed **fully met**. In service about Nov 2027. REopt credits it in year 1 even at tax rate 0 (about $265k in B_itc). | Gavin | Memory standing rule; `results/englewood_itc_comparison.md`; funding screen `revenue/funding_programs_nov2027.md` | Decision n/a; IRS elective pay page Prior (read in funding report); FEOC thresholds (55% 2026, 60% 2027 per Notice 2026-15) **No** (search snippets) | 2026-11-18 |
| PV ITC | None (see section 11) | Gavin | Memory | n/a | 2026-11-18 |
| **Solar*Rewards C&I** | REC pay-for-performance, 20-yr contract, flat (no escalation). Tier 1 (8-250 kWac) $0.0400; Tier 2 (250.1-500) $0.0475; Tier 3 (500.1-1,000) $0.0450/kWh. Base case uses Tier 3 at $0.045 on whole-system output. | Gavin (provided program text) | https://co.my.xcelenergy.com/s/renewable/solar-rewards (page dated 11/02/2026); `revenue/xcel_solar_rewards_ci.md` | No (text pasted by Gavin 2026-11-18; link not fetched by agents; xcelenergy.com blocked) | 2026-11-18 |
| SR eligibility | Commercial Demand Rate customers, 8 kW-1 MW AC, 18-month build window (+6 months with deposit forfeiture) | Gavin (provided) | same | No | 2026-11-18 |
| SR deposit | $50/kWac, assumed refunded, excluded from NPV (about $33k) | Gavin (provided); refund treatment Derived | same | No | 2026-11-18 |
| SR tier assumption | Rate applies to whole-system output; DC:AC 1.2; max 1 MWac = 1,200 kWdc. Not modeled: 18-month build window. Open: multi-year budget reservation (2026 budget $653,101, $491,858 available on 11/02/2026; one ~650 kWac system is about $1.15M nominal over 20 yr). Confirm in REC contract. | Derived | `results/englewood_solar_rewards_comparison.md` | Yes (file) | 2026-11-18 |
| Conflicting SR rates | Other sources show SolarReviews 4/3.75/3.5 c and ARE Solar (Aug 2026) 4/4.75/4.5 c. Program page numbers used. | Derived | Memory `xcel-co-export-compensation`; funding report | No | 2026-11-04 |
| Other programs | CO BEST, DOLA MCR, CEO Large Building Showcase, REEES loan, AVPP (see AVPP row), Xcel Electric School Bus. None modeled. | Derived | `revenue/funding_programs_nov2027.md`, `revenue/xcel_co_revenue_opportunities.md` | No (search summaries; sites blocked) | 2026-11-04 |
| **Peak Partner Rewards (PPR), Colorado** | NOT in base case. Schedule PPRP: $2.00/kW-month reservation (Jun-Sep, min 25 kW) + $0.70/kWh performance; up to 15 events/yr, 1-4 h, 2-6 pm weekdays, 1 h notice; 24-month min term; no cash penalty. Realistic bid ~50 kW, about $0.4-0.8k/yr expected, $2.5k ceiling. Not modeled in REopt; optional post-processed upside. Not applicable with Standby (SST/PST/TST), ISOC, or CPP. Compatible with Schedule NM. | Derived (from tariff) | [PSCo electric tariff book, Sheets 118-118E](https://www.xcelenergy.com/staticfiles/xe/PDF/Regulatory/CO-Rates-&-Regulations-Entire-Electric-Book.pdf); [info sheet](https://www.xcelenergy.com/staticfiles/xe-responsive/Programs%20and%20Rebates/Business/CO-Peak-Partner-Rewards-info-sheet.pdf); `revenue/xcel_peak_partner_rewards.md` | Yes for tariff text, but tariff book is an older snapshot (2016-2019); current rates/enrollment status No | 2026-11-18 |
| PPR event frequency | 3-5 events/yr assumed (Xcel dispatched 4 in 2023, 0 in Q1 2024; 32 participants), not the 15 allowed | Derived | [Xcel Q1 2024 DSM update](https://www.xcelenergy.com/staticfiles/xe-responsive/Company/Rates%20&%20Regulations/Regulatory%20Filings/Q1%202024%20Quarterly%20DSM%20Program%20Update.pdf) | Yes | 2026-11-18 |
| PPR $1.35/kWh | Minnesota rate, NOT Colorado | Derived | [MN info sheet](https://www.xcelenergy.com/staticfiles/xe-responsive/Business%20Programs%20&%20Rebates/22-12-608%20Peak%20Partners%20Rewards%20bonus%20IS_FINAL.pdf) | Yes | 2026-11-18 |
| PPR vs AVPP dual enrollment | No rule found in PPRP text or Decision C25-0903; assume exclusive for the same kW | Derived | [Decision C25-0903](https://earthjustice.org/document/colorado-puc-decision-december-2025) | Decision VERIFIED (silent); tariff/aggregator agreement No | 2026-11-18 |
| **AVPP (not in base case)** | Aggregator-only; 25 MW/yr cap; 80 events/yr, <=4 h, 24 h best-effort notice. Rates per secondary source: $238.11/kW-yr at 90% performance line ($264.56 nameplate); summer-only 70%; paid to aggregator, customer share unknown. Gross ceiling about $121k/yr at 508 kW; not modeled | Derived | Terms: [Decision C25-0903](https://earthjustice.org/document/colorado-puc-decision-december-2025); rates: [vpp.services AVPP page](https://vpp.services/colorado/avpp) | Events/cap Yes (decision); $/kW and eligibility No (third-party page; tariff sheets not retrieved) | 2026-11-18 |
| AVPP as-filed rules (Jan 2025, pre-settlement) | Individual DER <=500 kW nameplate (battery is 507.7 kW); aggregation >=100 kW AC; DER already in a performance-based Xcel DR program (e.g. PPR) cannot enroll in AVPP; battery must keep 20% SOC after events; federal storage ITC allowed; battery performance = inverter discharge kW AC; customer pay at aggregator discretion. Listed aggregators: Emporia (residential, not a fit), Lunar (residential), Voltus (C&I DR), Highland Fleets (school bus V2G) | Derived | [Hearing Ex. 117 Att. ZDP-1 Rev.1](https://www.dora.state.co.us/pls/efi/efi_p2_v2_demo.show_document?p_dms_document_id=1043776); `revenue/xcel_peak_partner_rewards.md` sec. 6 | Yes for as-filed text; final Schedule AVPP not retrieved; aggregator list from Gavin's screenshot (Xcel page not fetched) | 2026-11-18 |

## 10. Microgrid controller

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Controller cost | **$155,000/MW x 0.74 MW = $114,700**, **applied** in `b_itc_sr_mgc` (PR 2). Method: `microgrid_upgrade_cost_fraction = 0.05635` (about $114.7k of PV+battery capex), **no ITC on the controller**. Result: NPV +$246.9k (was +$362k), sizing unchanged. Basis: NREL database mean (range $6,200-$470,000/MW; NY Prize estimates mean $85,000/MW). | Derived (applied on coordinator's instruction) | NREL/NLR TP-5D00-67821 Sec. 3.3.1, https://docs.nlr.gov/docs/fy19osti/67821.pdf; screen in `revenue/microgrid_controller_costs.md`; preset/results in PR 2 | Prior (the controller-cost thread fetched the PDF 2026-11-18; this thread did not). Fraction and NPV not re-run here. | 2026-11-18 |
| Capacity basis | 0.74 MW = 92.5% x 800 kW critical load | Derived | Section 1 | n/a | 2026-11-18 |
| Interconnection / switchgear cross-check | Mass. DOER CCERI generic range $480-$1,350/kW. https://www.mass.gov/doc/cceri-interconnection-costing-guidance/download. Dated, generic. | Derived | `revenue/microgrid_controller_costs.md` | Prior | 2026-11-18 |
| Soft costs | NREL: higher for <1 MW projects; not included | Derived | same | Prior | 2026-11-18 |
| One-line | Concept only, 13.8 kV feeder | Derived | `microgrid/school_microgrid_one_line_concept.png` / `.svg` | Yes | 2026-11-12 |

## 11. Excluded, scrapped, or superseded

| Item | Status | Why | Who | Source | Date |
|---|---|---|---|---|---|
| PG-CPP tariff | **Scrapped. Do not re-propose.** | Site ineligible: monthly load factor <30% May-Sep (min June 0.221) | Gavin | Memory; commit `860b021` | 2026-11-18 |
| PV ITC | Excluded | PV must be placed in service by 2027-12-31 (begin-construction deadline 2026-07-04 passed); Gavin applies no ITC to PV | Gavin | Memory; `revenue/funding_programs_nov2027.md` | 2026-11-18 |
| Scenario A (battery no net meter, grid charging) and all A variants | Stopped | Moving forward with B only; B_itc_sr is base | Gavin | Memory | 2026-11-18 |
| Runs without storage ITC | Reference only | Standing rule: every run includes storage ITC | Gavin | Memory | 2026-11-18 |
| MACRS, bonus depreciation, third-party ownership | Excluded | Tax-exempt owner | Gavin | `englewood_abb6_inputs.md` | 2026-11-18 |
| Web-app run `abb6` "as run" (PV ITC, MACRS, TPO, battery net meter on, 26% tax) | Superseded | Red-flagged inputs, replaced by corrected presets | Gavin | `presets/englewood_abb6_as_run.json` | 2026-11-18 |
| REopt formulation extraction | Context only; do not design the DIY model around it | Standing rule: never default to REopt in the DIY model | Gavin | `reopt/reopt_formulation.md` | 2026-11-17 |
| Bldg 63547, 800/168 kW basis, Jeffco/58k/43.9k-sf profiles | Superseded by 69593 | Gavin chose 69593 | Gavin | Memory | 2026-11-12 |
| Westlake REopt v2 (PV 500 kW @ $1,772, batt 198 kW / 894 kWh, NPV $245k) | Reference only, old load basis | Not a benchmark | Derived | `reopt/westlake_reopt_v2_pv_battery_costs.md` | 2026-11-12 |
| 1,000 kW injection limit | Not applied in presets | Intentional; flagged as open in section 4 | Gavin | Blind validation REPORT.md M3 | 2026-11-18 |

## 12. Standing rules (apply to all threads)

- Never default to REopt assumptions in the DIY Gurobi model or doc; use only what Gavin specifies.
- Label REopt defaults as defaults, never as Gavin's choices.
- Every REopt run includes the 30% storage ITC.
- API key via env var only; never commit it.
- Threads start on Sonnet (project instruction).

## Open items

- **Bond financing:** tax-exempt-bond elective-pay haircut on the storage ITC (up to 15%) not yet modeled; runs still assume the full 30%.
- **Discount rate:** set to 5% by Gavin (section 8); rerun the base case with it. Closed as an assumption, open as a rerun.
1. Rerun the base case at the 5% discount rate (existing results use 6.24%).
2. Multi-start outage test (H1) and the 1,000 kW interconnection limit.
3. Controller: applied in `b_itc_sr_mgc`; soft costs (NREL: higher for <1 MW) still excluded.
4. PG tariff review; 15-min run for demand savings.
5. Fetch and verify Solar*Rewards, FEOC, and net metering sources when xcelenergy.com or IRS access allows.


## Bond financing (added 2026-11-18, thread: DPS bond rate)

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Nominal discount rate (proposed, not adopted) | 3.75% (low 3.0%, high 4.75%) | Derived (my estimate; no DPS yield found) | `revenue/school_bond_financing.md` | No | 2026-11-18 |
| Bond term (proposed) | 20 years | Derived (typical school GO) | `revenue/school_bond_financing.md` | No | 2026-11-18 |
| DPS 2024 bond size | ~$975M authorized; Series 2025A&B $498.3M (Jan 2025) | Source | [Piper Sandler](https://www.pipersandler.com/public-finance-transactions/schooldistrictno1inthecityandcountyofdenverco-2025-01-22) | Yes ($498.3M listed; Bond Buyer says >$800M total, unreconciled) | 2026-11-18 |
| Tax-exempt bonds reduce 48E credit | Up to 15% (lesser of 15% or the tax-exempt-financed fraction), via 48(a)(4) -> 45(b)(3) | Source | [26 USC 48](https://www.law.cornell.edu/uscode/text/26/48), [26 USC 45](https://www.law.cornell.edu/uscode/text/26/45), [IRS FAQ](https://www.irs.gov/credits-deductions/elective-pay-and-transferability-frequently-asked-questions-elective-pay) | Yes (15% cap); fraction terms not read | 2026-11-18 |
| DPS UTGO rating | Moody's Aaa (Aa1 before), Jan 2025 | Source | [Bond Buyer](https://www.bondbuyer.com/news/moodys-upgrades-denver-public-schools-bond-ratings) | Yes | 2026-11-18 |

## Colorado school electrical-outage closure rule (added 2026-12-05, thread: Cite Colorado school two-hour outage rule)

| Item | Value | Who set it | Source | Verified? | Date |
|---|---|---|---|---|---|
| Rule citation | 6 CCR 1010-6 (CDPHE, Division of Environmental Health and Sustainability, "Rules and Regulations Governing Schools in the State of Colorado"), section 6.9.1(C), under 6.9 Mechanical Requirements / 6.9.1 Electrical. | Derived from official text | https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=6211 (Gavin's designated link); same text in https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=7490 | Yes: wording read directly from the Colorado Secretary of State CCR PDFs (both versions), 2026-12-05 | 2026-12-05 |
| Exact wording, 6.9.1(C) | "When an electrical service interruption exceeds a period of two hours, the school shall be closed, unless dismissal of the pupils would be detrimental to their physical well being, or unless accessible approved alternatives for providing lighting, temperature control, and hot water are available that meet the requirements of the Department." | Official text | Same two links | Yes, identical in versionId 6211 and 7490 | 2026-12-05 |
| Effective date | ruleVersionId 7490: "Adopted by the Board of Health on January 17, 2018; effective, March 17, 2018." ruleVersionId 6211: effective date not extracted from the PDF (Editor's Notes), wording of 6.9.1(C) identical. Check the SOS rule history page for any later amendment before citing "current". | Official text | Same two links | 7490 date verified; 6211 date NOT verified; currency of both not checked against the SOS history page | 2026-12-05 |
| Related provisions, same rule | 6.9.1(A) operational electrical service and artificial lighting at all times when occupied. 6.7.1(C) same two-hour closure trigger for total water service interruption (alternatives: drinking water approved by the Department). 6.9.4 Heating: minimum 60 F (shops, gymnasiums) and 65 F at 30 in. above floor (classrooms). | Official text | Same two links | Yes (read in versionId 7490) | 2026-12-05 |
| IBC/IFC check | No equivalent two-hour closure provision located in IBC/IFC; not checked against the code text itself (no access). The rule is a CDPHE health rule, not a building-code provision. | Claude (search only) | none | No | 2026-12-05 |
| Use in model | Context for outage design basis only (supports a 6-hour islanded critical-load requirement); not a REopt input. Where it goes in the report is Gavin's decision. | Gavin | n/a | n/a | 2026-12-05 |
