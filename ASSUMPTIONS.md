# SEEDS assumptions and sources log

Living document. Future threads append or edit rows and bump the "Last updated" line. Created 2026-11-18.
**Current base case:** `englewood_abb6_b_itc_sr` (scenario B + 30% storage ITC + Solar*Rewards Tier 3). PV 801 kWdc / 667 kWac, battery 508 kW / 2,128 kWh, NPV +$362k.
**With microgrid controller:** `b_itc_sr_mgc`, NPV +$246.9k, sizing unchanged (row in section 10).

**Columns**
- **Set by:** `Gavin` = his decision. `REopt default` = a REopt.jl v1.0.1 / API default, never Gavin's choice. `Derived` = computed from other rows or files.
- **Verified:** `Yes` = the source was fetched or the file was read and the value confirmed. `Prior` = an earlier thread fetched it; this thread did not re-fetch. `No` = not fetched (search snippet, secondhand, or a decision with no document). `n/a` = a decision recorded in project memory or a thread message.
- **Paths** are project files under `/mnt/project-files/` (mirrored in the repo where the repo has them). Where no link exists, none is given.

Last updated: 2026-12-05 (battery net metering source added, section 4)

---

## 1. Load data

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Load basis | ComStock bldg **69593**: SecondarySchool, 175,000 sf, built 2004, VAV + air-cooled chiller, gas boiler, 1 story. Supersedes bldg 63547 and the earlier 800/168 kW basis. | Gavin (a judgment pick, not a rule) | Lineage notebook `comstock/lineage/comstock_lineage.ipynb` (PR 3, merged to main) | Yes (notebook outputs) | 2026-11-12 |
| Annual energy / avg / peak | 1,178,976 kWh; 134.59 kW; 800.17 kW at 2018-06-28 15:00 (interval end); LF 0.168. Used as-is, no scaling. | Derived | `comstock/load_69593/comstock_69593_15min_electricity_kw.csv`; notebook | Yes | 2026-11-12 |
| Dataset | NREL End-Use Load Profiles, ComStock `2025/comstock_amy2018_release_3`, 15-min, calendar 2018 actual weather, CC BY 4.0. Models are synthetic PUMA-level buildings, not metered sites. | Derived | OEDI S3 `oedi-data-lake/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/2025/comstock_amy2018_release_3/` (no web page; OpenEI submission 4520) | Yes (lineage notebook reads S3 anonymously) | 2026-11-03 |
| Utility filter | Xcel (PSCo) = `in.electric_utility_eia_code` 15466; 134 secondary, 110 gas-heated (electric heating share <1%). 69593 has 9 county rows, 6 Xcel; weight 4.151. | Derived | Lineage notebook | Yes | 2026-11-18 |
| REopt upload files | `reopt_upload_69593_hourly_kw.csv` (8,760, no header); 15-min version also saved. Rebuild exactly from the notebook. | Derived | `comstock/load_69593/` | Yes | 2026-11-18 |
| Load year in REopt | `ElectricLoad.year = 2018` (tariff weekday/weekend alignment only) | Derived | `presets/englewood_abb6_b_itc.json` `_meta` | Yes | 2026-11-18 |
| Hourly time step | 1 h (`time_steps_per_hour = 1`). Xcel bills demand on 15-min intervals, so demand savings may be overstated. | REopt default | Blind validation REPORT.md M2 (branch `claude/project-thread-32bcfb`) | Yes (file read) | 2026-11-18 |
| PV weather vs load weather | PV from REopt PVWatts TMY at the site; load is AMY 2018 (Buckley AFB). Cloudy-day coincidence not captured. | REopt default | Blind validation REPORT.md I1 | Yes | 2026-11-18 |
| Critical load, governing | **92.5% of load** (fans, interior lights, cooling, water systems; no electric heat). Peak critical about 740 kW. Used as `critical_load_fraction = 0.925` in every interval. | Gavin | Gavin decision 2026-11-12 (earlier draft archived in `_archive/formulation/`). Value is the weighted 110-school group. | n/a (decision); group value Yes (notebook) | 2026-11-12 |
| Critical load, 69593 own peak | 95.8% (about 766 kW of 800). **Flag:** differs from the 92.5% used. | Derived | Lineage notebook (PR 3) | Yes | 2026-11-18 |
| Critical load, annual | 75.1% (75.3% per notebook). Reference only, not a sizing driver. | Derived | Memory; notebook | Yes | 2026-11-12 |
| Earlier profiles (not used) | Jeffco / Xcel 58k-sf secondary profiles, 43,900 sf campus profile; all superseded by 69593. | Gavin | `comstock/schools/` | Yes (files exist) | 2026-11-03 |

## 2. Site and feeder

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Site | Englewood MS/HS, 3800 S Logan St, Englewood CO 80113 (39.64679, -104.98093). 239,000 GSF, opened 2015 (Wikipedia, per memory; no URL saved). | Gavin | Memory `englewood-hs-site` | Partly (site address and lat/lon are his inputs; GSF not re-checked) | 2026-11-04 |
| Land | About 34 ac (range 28-39) estimated from a satellite screenshot, +/-10%. Assessor/GIS blocked; parcel IDs unverified. | Derived | satellite screenshot estimate (image removed from repo 2026-12-17) | No | 2026-11-04 |
| Roof area for PV | 175,000 sf (69593 ComStock geometry); `kw_per_square_foot` 0.01 | Gavin (area); REopt default (density) | `englewood_abb6_inputs.md` p.14, 18 | Yes | 2026-11-18 |
| Feeder | 13.8 kV from West Substation (115/13.8 kV), 0.6 mi, underground conduit suitable for DER interconnection. | Gavin | Memory; `microgrid/school_microgrid_one_line_concept.png` | n/a (decision) | 2026-11-12 |
| Hosting capacity | 1-5 MW per Xcel hosting-capacity map; 1,000 kW low end used as the interconnection limit. **Not applied in current presets.** | Gavin | Memory (Gavin, 11-18). No map link saved. | No | 2026-11-18 |
| PV tilt / azimuth / array | 20 deg / 180 deg / rooftop fixed | REopt default | `englewood_abb6_inputs.md` p.17 | Yes | 2026-11-18 |

## 3. Tariff

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Rate schedule | Xcel/PSCo **Schedule PG** (primary), URDB `69bdaaa62fd47e7aa2021d1b`. $923.91/mo, dist $5.79/kW, G&T $18.63 (P1) / $24.42 (P2) per kW, eff. 2026-01-01. Gavin confirmed primary service 2026-11-04; earlier marked "TBD, review later"; Gavin 2026-11-18: assume PG is correct and settled. | Gavin (settled 2026-11-18) | https://apps.openei.org/USURDB/rate/view/69bdaaa62fd47e7aa2021d1b | Prior (WebFetch 2026-11-04; blind validator read the label in the results) | 2026-11-04 |
| PG in REopt | Demand billed on all-hours monthly max; no ratchet or minimum represented. Not checked against the tariff text. | Derived | Blind validation REPORT.md M2 | Yes (file read); tariff text No | 2026-11-18 |
| SG comparison | SG flat: $91.79/mo, dist $9.66/kW, G&T $18.11 / $24.34, $0.04771/kWh. https://apps.openei.org/USURDB/rate/view/69bda362beca13d34008ca0d. SG beat SGL (about $259k vs $490k/yr) at ~0.22 LF on the earlier 800 kW basis. | Derived | `xcel-co-rates/sg_vs_pg_800kw_monthly.csv`, `sg_vs_sgl_800kw_monthly.csv`; memory `xcel-co-commercial-rates` | Prior | 2026-11-04 |
| Rider amounts, TOU grids | Blank or unreadable in URDB web fetch; riders not included. | Derived | Memory | Yes (known gap) | 2026-11-04 |
| Energy-charge escalation | 1.66%/yr | **REopt default** | See section 8 | Yes | 2026-11-18 |

## 4. Export and net metering rules

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Net metering limit | 900 kW (`net_metering_limit_kw`). Cap in law is 120% of annual use and service entrance capacity; REopt counts only PV kWdc toward the 900 kW. | Gavin (value); REopt behavior Derived | `englewood_abb6_inputs.md`; Blind validation REPORT.md M3 | Yes | 2026-11-18 |
| Legal basis | C.R.S. 40-2-124 and 4 CCR 723-3-3664 (amended eff. 2023-12-15): 120% of avg annual use; monthly 1:1 kWh credit; year-end excess at AHIC (2.672 c/kWh for 2022, later values unverified) or roll-over election. No link saved. | Derived | Memory `xcel-co-export-compensation` | No (search/secondhand; xcelenergy.com and puc.colorado.gov blocked) | 2026-11-04 |
| Battery net metering (scenario B) | Battery may net meter only energy from on-site solar, not grid energy. REopt approximation: `can_net_meter = true`, `can_grid_charge = false` (loses grid-charged peak shaving). **Source found 2026-12-05:** Xcel's Colorado interconnection manual states: "Electric storage systems are eligible for inclusion with renewable generation under net metering if the storage is only charged by the renewable generation." and "Electric storage systems that are charged by any other source may not participate in power export to the utility through the utility delivery meter." (Safety, Interference and Interconnection Guidelines, PSCo d/b/a Xcel Energy, Aug 6, 2020, section "Metering and Architecture Considerations When Electric Storage Is Present", PDF p. 31). Xcel Guidance No. 3 (DC side) quotes the PUC-approved term: storage on the same side of the production meter as a NEM-eligible generator "is charged exclusively by the onsite renewable generation" (Proceeding 15AL-0048; Decision C16-1075, Attachment A, pp. 20-21). PUC Rule 3853(c)(VI) (4 CCR 723-3) is the regulatory counterpart but covers production-meter placement and incentive eligibility, not net metering credit. Rule 3664 (net metering) and C.R.S. 40-2-130 do NOT state a charging-source condition. Caveats: Xcel documents are 2018-2020 vintage and are utility interconnection guidance, not PUC rule text; the Decision C16-1075 text itself was not read. Grid charging stays allowed only if the battery is non-exporting. | Gavin (value); source: Xcel tariff-adjacent guidance (Derived from fetched text) | Xcel CO DG Tech Manual: https://www.xcelenergy.com/staticfiles/xe-responsive/Working%20With%20Us/How%20to%20Interconnect/CO%20DG%20Tech%20Manual%2008062020_R0.pdf ; Xcel Storage Guidance No. 3: https://www.xcelenergy.com/staticfiles/xe-responsive/Working%20With%20Us/How%20to%20Interconnect/Storage%20Guidance%203%2008062020_R0.pdf ; Rule 3853: https://www.law.cornell.edu/regulations/colorado/4-CCR-723-3-3853 ; Rule 3664: https://www.law.cornell.edu/regulations/colorado/4-CCR-723-3-3664 ; C.R.S. 40-2-130: https://codes.findlaw.com/co/title-40-utilities/co-rev-st-sect-40-2-130/ ; RBC installer guide (program, solar-only charging for incentive): https://www.xcelenergy.com/staticfiles/xe-responsive/Working%20With%20Us/Renewable%20Developers/CO%20Renewable%20Battery%20Connect%20Interconnection%20Application%20Installer%20Guide_2024.pdf | Yes (Xcel manual quote read from fetched PDF); rule text of 3664/40-2-130 Yes (read, no charging condition) | 2026-11-18 (value); 2026-12-05 (source) |
| Export credit on PG | Energy-only value, about 4-6 c/kWh (inference, no demand credit). | Derived | Memory | No | 2026-11-04 |
| Export beyond NEM / annual excess | $0 (`export_rate_beyond_net_metering_limit`, `wholesale_rate` empty). Conservative vs Xcel avoided-cost payment. | REopt default | Blind validation REPORT.md I1 | Yes | 2026-11-18 |
| Battery counted vs interconnection | B's PV (about 667 kWac) + battery (508 kW) is about 1,175 kW of export capability; REopt does not count the battery toward limits. **Open flag.** | Derived | Blind validation REPORT.md M3 | Yes | 2026-11-18 |
| Standby charge | Likely exempt for PV alone (2017 tariff; check current). | Derived | Memory | No | 2026-11-04 |

## 5. Outage and resiliency

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Requirement | Islanded, cover **6 total hours** of critical load via EITHER solar OR battery. Other resiliency metrics pending Gavin's keep/drop decision. | Gavin | Gavin decision 2026-11-12 (earlier draft archived in `_archive/formulation/`) | n/a (decision) | 2026-11-12 |
| Outage window | Wed 2018-06-27 13:00-19:00 (steps 4262-4267), 6 h, probability 1.0, `min_resil_time_steps = 6`. Chosen as max critical energy not covered by PV at a 792 kW PV reference. | Derived (rule), Gavin accepted | `presets/englewood_worst_case_outage.md`; `worst_case_outage.py` | Yes | 2026-11-18 |
| **Open flag** | Single start hour. The blind validator found other windows (e.g. 4284, Jun 28 11:00) need up to 2,301 kWh and 578 kW at A's PV size, more than A or B supplies; B's inverter is 507.7 kW vs 527-529 kW needed. Resilience claim should read "meets the Jun 27 13:00 window". | Derived | Blind validation REPORT.md H1 | Yes | 2026-11-18 |
| Battery SOC floor in outage | `soc_min_applies_during_outages = false` (battery may drain to 0%). Works only in the multi-outage form, which the current presets use. | Gavin | `presets/*.json` `_meta.decisions` | Yes | 2026-11-18 |
| Value of lost load in REopt (baseline) | $0 (min-resilience forces full service). Unchanged; the rows below are candidates and are NOT in the baseline. | REopt default | Blind validation REPORT.md I1 | Yes | 2026-11-18 |
| Avoided outage: $/kWh not served, low (candidate, not in the baseline) | $3.00/kWh. Port Arthur ISD general VoLL (school district; NREL says VoLL is subjective). | NREL (Pullutasig, Belding) | https://docs.nlr.gov/docs/fy25osti/87735.pdf (fetched, slides 5, 7) | Yes (value read); method not documented there | 2026-11-18 |
| Avoided outage: $/kWh not served, high (candidate, not in the baseline) | $12.50/kWh. LBNL ICE medium/large C&I, 2013$: 4 h $12.1, 8 h $12.9 per unserved kWh, linear interpolation to 6 h. C&I average, not school-specific; school likely lower (no revenue loss, instruction can be made up). 1 h value is $21.8. | LBNL (Sullivan, Schellenberg, Blundell 2015); interpolation derived | https://www.osti.gov/servlets/purl/1172643 (fetched, Table ES-1) | Yes (table); 2013$ not inflated | 2026-11-18 |
| Avoided outage: $/kWh not served, point (candidate, not in the baseline) | $7.75/kWh = midpoint of low and high. PAISD emergency-shelter VoLL is $9.67/kWh, not used (Englewood shelter status unknown). | Derived | Midpoint of the two rows above | Derived | 2026-11-18 |
| Avoided outage: outage frequency, low/point/high (candidate, not in the baseline) | Equivalent 6-h events per yr = SAIDI / 60 / 6 h: 0.28 (CO 2023, SAIDI 99.2 min), 0.33 (point: Colorado SAIDI 117 min without major events, Gavin-supplied), 0.71 (CO 2024, 255.1 min). Point: Gavin-supplied 117 min (usenergydata.org, not fetched by us). Low/high: Colorado state-level all-event SAIDI (141.5 / 99.2 / 255.1 min for 2022 / 2023 / 2024), NOT PSCo-specific. Input; Gavin to set. | Derived from EIA state data | Point: https://usenergydata.org/charts/saidi/?tab=chart&time=2013..2025&states=Colorado (Gavin-supplied). Low/high: https://ferc.gov/how-affordable-and-reliable-your-power (EIA data; search snippet only, host blocked) | Point: Gavin-supplied, not fetched. Low/high: NO, unverified | 2026-11-18 |
| Avoided outage: critical load and energy per event (candidate, not in the baseline) | 92.5% x 800.17 kW = 740.2 kW x 6 h = 4,441 kWh per event (the REopt dispatch actually serves 2,662 kWh in the Jun 27 13:00-19:00 window because the load falls after school hours). | Gavin (92.5%, 6 h); derived | workbook sheet "Avoided Outage" | Derived | 2026-11-18 |
| Avoided outage: result (candidate, not in the baseline) | Annual avoided cost $3.7k / $11.2k / $39.3k; PV over 20 yr at 5% (annuity 12.462) $46k / $139k / $490k, low / point / high. NPV incl. DR + avoided: $617k / $711k / $1,062k vs baseline $572k. Not added to the headline NPV. | Derived | reopt/avoided_outage_cost.md | Derived | 2026-11-18 |
| ERP / avoided outage cost / microgrid upgrade fraction | Not used in the baseline. REopt web-report items (ERP 97%/98% availability, $5/kWh/yr avoided outage cost, 30% microgrid upgrade) were post-processing sliders. `microgrid_upgrade_cost_fraction = 0`. | REopt default | `englewood_abb6_inputs.md` | Yes | 2026-11-18 |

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
| **Generic VPP/DR revenue (candidate, not yet modeled)** | Low $12.6 / point **$60** / high $200 per kW-yr on about 500 kW enrolled (about $6k / $30k / $100k per yr). Point is a judgment (about 25% of AVPP gross $238.11; the 25% share is unsourced). Not in any run | Derived (my judgment; not Gavin's) | `revenue/vpp_generic_assumption.md`; [vpp.services AVPP](https://vpp.services/colorado/avpp.html), [Utility Dive: Eversource pilots](https://www.utilitydive.com/news/eversource-launches-targeted-load-management-pilots-in-massachusetts/824248/), [voltus.co](https://www.voltus.co) | Cited pages Yes; DOE Liftoff, Brattle, National Grid, Cape Light blocked, No; aggregator share No | 2026-11-18 |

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
| Bldg 63547, 800/168 kW basis, Jeffco/58k/43.9k-sf profiles | Superseded by 69593 | Gavin chose 69593 | Gavin | Memory | 2026-11-12 |
| Westlake REopt v2 (PV 500 kW @ $1,772, batt 198 kW / 894 kWh, NPV $245k) | Reference only, old load basis | Not a benchmark | Derived | `reopt/westlake_reopt_v2_pv_battery_costs.md` | 2026-11-12 |
| 1,000 kW injection limit | Not applied in presets | Intentional; flagged as open in section 4 | Gavin | Blind validation REPORT.md M3 | 2026-11-18 |

## 12. Standing rules (apply to all threads)

- Label REopt defaults as defaults, never as Gavin's choices.
- Every REopt run includes the 30% storage ITC.
- API key via env var only; never commit it.
- Threads start on Sonnet (project instruction).

## Open items

- **Bond financing:** haircut applied in `b_itc_sr_mgc_5pct` (storage ITC 25.5%); assumes tax-exempt bond proceeds are at least 15% of the storage capital account, not verified for this district.
- **Discount rate:** 5% by Gavin; run in `b_itc_sr_mgc_d5` and `b_itc_sr_mgc_5pct`. Older results are still at 6.24%.
1. Done: 5% runs (`_d5`, `_5pct`).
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
| Tax-exempt bonds reduce 48E credit (**applied in `b_itc_sr_mgc_5pct`**) | Lesser of 15% or the tax-exempt-financed fraction. Assuming 100% bond financing, the 15% cap binds: storage ITC 30% × 0.85 = **25.5%** | Gavin (bond financing) / Source | [26 USC 48E(d)(2)](https://www.law.cornell.edu/uscode/text/26/48E) ("rules similar to 45(b)(3)"), [26 USC 45(b)(3)](https://www.law.cornell.edu/uscode/text/26/45), [26 USC 48(a)(4)](https://www.law.cornell.edu/uscode/text/26/48), [IRS elective pay FAQ Q42](https://www.irs.gov/credits-deductions/elective-pay-and-transferability-frequently-asked-questions-elective-pay) | Yes (fetched); no 48E-specific reg text found | 2026-11-18 |
| DPS UTGO rating | Moody's Aaa (Aa1 before), Jan 2025 | Source | [Bond Buyer](https://www.bondbuyer.com/news/moodys-upgrades-denver-public-schools-bond-ratings) | Yes | 2026-11-18 |

## Baseline

Baseline model (Gavin 2026-11-18): `englewood_abb6_b_itc_sr_mgc_5pct` (scenario B, Solar*Rewards Tier 3, controller, 5% discount rate, storage ITC 25.5%). New runs copy this preset.

## Demand response (baseline, revised 2026-11-18)

- **Value:** $31.00/kW-yr = 20% x $155/kW-yr. The $155 is Xcel AVPP generation $134 + transmission $21, from Xcel's AVPP Program Plan (Hearing Exhibit 117, Attachment ZDP-1 Rev.1; PDF saved in `revenue/sources/`; see PR 5 and `revenue/vpp_generic_assumption.md`).
- **20% share:** Gavin's assumption. Unsourced; chosen to be very conservative (replaced an earlier 50%).
- **Enrolled kW:** 406 kW = 80% of the 508 kW battery (20% SOC reserve); cap 500 kW per DER. Input cell on the Cash Flow sheet. Annual value about $12.6k.
- **Term:** 5 years only, matching the AVPP payment term. Zero after year 5; no extension assumed (earlier 20-year version dropped).
- **Method:** post-processed outside REopt (no DR input in REopt; run and sizing unchanged). Flat, no escalation, discounted at 5%.
- **Not modeled (Gavin):** competition between DR enrollment and the outage reserve or Solar*Rewards/net-metering dispatch.
- **Result:** REopt NPV +$517k; NPV including demand response +$572k (PV of DR $54k). The pie of positive buckets includes it (1.4%).

| Payback tolerance for Colorado schools (supporting evidence, not a model input) | Colorado school districts accept ~15-year simple payback: Adams 12 Five Star Schools EPC, $2.097M guaranteed max cost, 14.9-yr simple payback incl. interest (2.2% rate), self-funding. Same deck: 35% of Colorado EPC projects are in school districts; average EPC financing period 11 years; Colorado Energy Office vetted the contract | Gavin (source supplied) | [Adams 12 Five Star Schools board EPC presentation, 2020-12-02 (BoardDocs)](https://go.boarddocs.com/co/adams12/Board.nsf/files/BVWN3C5DBDF9/$file/EPC%20Presentation%202020-12-02.pdf) (URL supplied by Gavin, not fetched by us); local copy `revenue/sources/Adams12_EPC_Presentation_2020-12-02.pdf` | Yes (read the PDF); one district, 2020 data; link supplied by Gavin | 2026-11-18 |


## EV bus sandbox, not in baseline (added 2026-11-18, thread: Sandbox single EV bus model)

Files: `reopt/ev_bus_sandbox/` (`build_ev_bus_sandbox.py`, `ev_bus_sandbox.xlsx`). Standalone; no REopt; baseline untouched. Article figures verified against a PDF copy of the EESI page supplied by Gavin (eesi.org is blocked from the cloud session): `revenue/sources/EESI_electric_school_buses_Colorado_2022-01-26.pdf`.

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| EV bus sandbox, not in baseline: diesel fuel cost | $0.43/mi ("cost of fueling ... about $0.43 per mile for a comparable diesel bus"); fuel only | Gavin (article) | [EESI article](https://www.eesi.org/articles/view/new-electric-school-buses-in-colorado-provide-safer-cleaner-cheaper-rides) | Yes (PDF copy) | 2026-11-18 |
| EV bus sandbox, not in baseline: EV fuel cost | $0.16/mi (West Grand bus, Kremmling); fuel only | Gavin (article) | same | Yes (PDF copy) | 2026-11-18 |
| EV bus sandbox, not in baseline: maintenance savings | $0/mi placeholder. Article gives no $/mi, only that operation and maintenance costs are "much lower" | Placeholder | same | Yes (none stated) | 2026-11-18 |
| EV bus sandbox, not in baseline: EV bus price | $400,000 ("or nearly twice the cost of a diesel bus") | Gavin (article) | same | Yes (PDF copy) | 2026-11-18 |
| EV bus sandbox, not in baseline: operating life | 20 yr ("20-year expected lifetime") | Gavin (article) | same | Yes (PDF copy) | 2026-11-18 |
| EV bus sandbox, not in baseline: EV minus diesel bus price delta | $140,000 (La Plata quote); implies diesel bus about $260k (derived) | Source; implied value derived | same | Yes (quote); derived value not in article | 2026-11-18 |
| EV bus sandbox, not in baseline: avoided diesel bus purchase | $0 default (full $400k as capex per Gavin spec); $260k alternative shown on Sensitivity sheet | Default; Gavin to decide | same (derived) | n/a | 2026-11-18 |
| EV bus sandbox, not in baseline: discount rate | 5% | Gavin (standing rule) | [municipalbonds.com](https://www.municipalbonds.com/news/2025/09/23/school-district-bonds-rally-as-federal-funding-cliff-approaches/) | Per project log | 2026-11-18 |
| EV bus sandbox, not in baseline: annual miles | 12,000 mi/yr (range 12k-15k). NOT in the article | Sandbox assumption (derived from search results) | [School Bus Fleet](https://www.schoolbusfleet.com/10010279/why-miles-matter) (12,000); EDF/AFDC use 15,000 | No (seen in search results, not fetched) | 2026-11-18 |
| EV bus sandbox, not in baseline: bidirectional charger cost | $50,000 UNSOURCED PLACEHOLDER. Article gives no charger price (Durango used $210,000 grants + utility funds for bus + charger) | Claude placeholder; Gavin to set | none (resources.org notes V2G premium can exceed $100k incl. grid upgrades; not fetched) | No | 2026-11-18 |
| EV bus sandbox, not in baseline: incentives | $0 (article: grants funded the Colorado buses; RAQC Alt Fuels Colorado, USDA RESP loan for the charger) | Default; Gavin to decide | same | n/a | 2026-11-18 |
| EV bus sandbox, not in baseline: V2G/DR annual value | $0, not modeled. Article gives no battery kWh or charger kW; La Plata says peak shaving can repay the $140k delta plus charger in 5 years (utility-side claim, no $ figures) | Default | same | n/a | 2026-11-18 |


## Carbon (added 2026-11-19, thread: slide deck)

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Grid CO2 emission factor | 1,036.6 lb CO2/MWh (EPA eGRID 2023, RMPA subregion). REopt's own CO2 output is 0 for this site (Cambium lookup failed), so the figure is computed outside REopt: grid purchases fall 1,178,976 to 366,670 kWh/yr (812,306 kWh/yr) x 1,036.6 lb/MWh = 842,037 lb = about 382 metric t CO2/yr avoided. Average (not marginal) rate; no grid decarbonization or PV degradation applied. | Gavin (factor); derived (calculation) | https://www.epa.gov/egrid/power-profiler#/RMPA | Factor: from Gavin's screenshot, not fetched by us. Grid kWh: Yes (results JSON). | 2026-11-19 |

## Gym shelter scenario (added 2026-11-19, thread: slide deck)

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| Gym shelter resiliency scenario (not in baseline, not run in REopt) | Separate scenario from the school outage: 30 kW shelter load, 48 hours of consistent power = 1,440 kWh, against the baseline battery of 2,128 kWh. Shown on the deck's Core Resiliency Framing slide as a simple energy check. A REopt outage run (48 h, 30 kW constant) has not been done. | Gavin | Thread message 2026-11-19 | n/a (decision); energy check derived | 2026-11-19 |

## EV bus (VICE-BEB sandbox), not in baseline (added 2026-11-18/19)

Sandbox only; does not touch `b_itc_sr_mgc_5pct`. Files: `reopt/ev_bus_vicebeb/` (`input_mapping.md`, `results_1bus_defaults.md`, `results_1bus_v2g.md`, workbooks). Model: NREL VICE-BEB workbook (release 2021-02-05), report https://www.nlr.gov/docs/fy20osti/74832.pdf.

| Assumption | Value | Set by | Source | Verified | Date |
|---|---|---|---|---|---|
| EV bus (VICE-BEB sandbox), not in baseline: all inputs not listed below | NREL workbook defaults (3.6% discount, 32,814 mi/yr, 12-yr bus and battery, $887,308 EV bus, $480,000 diesel bus, $50,000 + $17,050 charger, 70 kW, $0.64/$0.88 per mi maintenance) | VICE-BEB default (Gavin: "default to the workbook inputs in all situations") | [NREL report](https://www.nlr.gov/docs/fy20osti/74832.pdf); cell-level sources in workbook column I | Yes (workbook read) | 2026-11-18 |
| EV bus (VICE-BEB sandbox), not in baseline: number of buses | 1 (default 4) | Gavin | thread instruction | n/a | 2026-11-18 |
| EV bus (VICE-BEB sandbox), not in baseline: grant | $0 (default $1,500,000 for 4 buses) | Gavin (no grant approved) | thread | n/a | 2026-11-18 |
| EV bus (VICE-BEB sandbox), not in baseline: V2G rate | $31/kW-yr, flat, every year of the 12-yr bus life (not diluted) | Gavin (20% of $155 AVPP convention) | Xcel AVPP Program Plan Ex. 117 ZDP-1 Rev.1 (`revenue/sources/`); 20% share unsourced | Prior | 2026-11-19 |
| EV bus (VICE-BEB sandbox), not in baseline: V2G enrolled kW | 56 kW = 80% x 70 kW workbook charger default | Derived (80% mirrors baseline battery enrollment; 70 kW is a charge-only VICE-BEB default, not a bidirectional spec) | workbook E59; `revenue/vpp_generic_assumption.md` | No | 2026-11-19 |
| EV bus (VICE-BEB sandbox), not in baseline: article figures (EV bus $400k, diesel ~$260k, 20 yr, $0.43/mi, $0.16/mi) | Mapped, NOT entered | Gavin (hold) | EESI, 2022-01-26 (`revenue/sources/`) | Yes | 2026-11-18 |
| EV bus (VICE-BEB sandbox), not in baseline: school-bus annual miles (candidate, not entered) | about 9,000 mi/yr = 20,000 mi/day / ~400 buses x 180 days | Gavin method; 180 days Gavin judgment | CPR News, Rae Solomon, 2026-09-23 (PDF supplied by Gavin, no URL); DPS 2026-27 calendar, 174.5 contact days ([URL supplied by Gavin, not fetched](https://files-backend.assets.thrillshare.com/documents/asset/uploaded_file/4086/Dps/7213239b-4f99-4fa5-be53-886b3b5158f2/DPS-Calendar-2026-27_ENGLISH.pdf?disposition=inline)) | Article: Yes; calendar: No | 2026-11-18 |
| EV bus (VICE-BEB sandbox), not in baseline: result | 1 bus, no grant: NPV -$180,412; with V2G 12 yr -$163,735 (5-yr comparison -$172,596) | Derived | `results_1bus_v2g.md` | Yes (LibreOffice recalculation) | 2026-11-19 |

## Data vintages (added 2026-11-19, thread: flag data freshness on dependency slide)

Used on the Data Dependency slide (deck slide 11). Measure = source publish date, checked 2026-11-19. Flag (Gavin 2026-11-19, no Stale category): Current = 1 yr or less; Dated = over 1 yr; "date not verified" = no date confirmed by us. No dates invented.

| Source | Published | Flag | How the date was found |
|---|---|---|---|
| NREL/NLR ComStock 2025 R3 (AMY 2018) | 2025-12-05 | Current | `README.md` in the OEDI release folder says "Published 12/05/2025"; `citation.txt` says 2025 |
| Xcel Schedule PG (USURDB `69bdaaa62fd47e7aa2021d1b`) | Effective 2026-01-01; USURDB listing date not verified | Current (effective date) | Effective date from the URDB record (ASSUMPTIONS tariff row) |
| Xcel Colorado hosting capacity map | November 2026 | Current | Date supplied by Gavin 2026-11-19, not independently verified. Public map: https://co.my.xcelenergy.com/s/renewable/developers/interconnection/hosting-capacity-map; xcelenergy.com blocked in this container, web search found no date |
| REopt default PV/battery costs | Date not verified | Unverified | REopt version noted in this file (v1.0.1); cost-default publish date not checked |
| NREL TP-5D00-67821 (microgrid controller cost) | October 2018 | Dated | Title page of the PDF |
| Xcel Solar*Rewards C&I page | 2026-11-02 | Current | Page date in text pasted by Gavin; link not fetched |
| Xcel AVPP Program Plan, Hearing Ex. 117 Att. ZDP-1 Rev.1 (as filed) | 2025-01-31 | Dated | PDF cover date "JANUARY 31, 2025" (`revenue/sources/`); final decision C25-0903 is Dec 2025 |
| IRS 48E / elective pay guidance | 2026 (year only) | Current | Year supplied by Gavin 2026-11-19, not independently verified; exact date unknown. Any 2026 date is under 1 yr old |
| SAIDI 117 min, usenergydata.org | 2025 (year only) | Dated | Year supplied by Gavin 2026-11-19, not independently verified; exact date unknown, so it could be over 1 yr old and is flagged Dated. Series range 2013-2025 per the chart URL; host not reachable from this container |
| LBNL ICE Calculator (Sullivan, Schellenberg, Blundell) | 2015 | Dated | Report year in the ASSUMPTIONS source row (2013$ values) |
| NREL Port Arthur TX case study, $3.00/kWh VoLL (https://docs.nlr.gov/docs/fy25osti/87735.pdf) | November 2024 | Dated | Date supplied by Gavin 2026-11-19, not independently verified |
| municipalbonds.com school-district bond article (5% discount rate) | 2025-09-23 | Dated | Date in the article URL |


## Solar*Rewards C&I IQ/DIC track (added 2026-12-01, thread: Add IQ/DIC Solar*Rewards adder preset)

Preset family `englewood_abb6_b_itc_sr_mgc_5pct_iqdic*` = baseline `b_itc_sr_mgc_5pct` with only the Solar*Rewards inputs changed. Source for every program term below: program text pasted by Gavin 2026-12-01 from Xcel's Solar*Rewards page (contact iqdicsolarcommercialco@xcelenergy.com). No link was supplied and none is invented; not fetched by us.

| Assumption | Value | Set by | Source | Verified | Added |
|---|---|---|---|---|---|
| IQ/DIC pay-for-performance tiers | Unchanged: $0.04 (8-250 kWac), $0.0475 (250.1-500), $0.045 (500.1 kW-1 MW) per kWh, 20-yr REC contract, system size measured in AC, capacity target 10 MW/yr. Whole-system rate by size tier (same reading as baseline). | Gavin | Pasted program text | No (pasted, not fetched) | 2026-12-01 |
| IQ/DIC upfront incentive | $0.15/Watt. Default reading: per W-AC, so $150/kWac; with DC:AC 1.2 that is $125/kWdc, entered as `PV.utility_rebate_per_kw = 125` (year-0 capex reduction; no tax effect, tax rate 0). Sensitivity: per W-DC = $150/kWdc. The text does not say AC or DC; Gavin to confirm. | Gavin (rate); AC reading is my assumption | Pasted program text | Rate: pasted. Basis: NO | 2026-12-01 |
| Upfront adder budget check | 2026 adder budget $600,000, $574,800 remaining. Computed adder $100.4k (AC reading, 669 kWac x $150) = 17.5% of remaining; $120.5k (DC reading) = 21.0%. Fits. No per-project cap is stated in the pasted text; availability beyond 2026 budget unknown. Annual incentive budget $653,101 ($161,243 allocated, $491,858 available) is the PBI budget; the project's ~$58k/yr PBI is far below it. | Gavin (budgets); derived (check) | Pasted program text | Derived | 2026-12-01 |
| Solar*Rewards deposit | $50/kWac, a COST in the financial model (Gavin 2026-12-01), reversing the 11-18 "assumed refunded, excluded from NPV" note. Modeled as non-refunded upfront outflow: $50/kWac / 1.2 = $41.667/kWdc added to `PV.installed_cost_per_kw` (1,772 -> 1,813.67); scales with PV size, so it can affect sizing. No refund at completion assumed. The pasted text says deposit is forfeited on a 6-month extension but not whether it is refunded at completion; refund treatment is open. | Gavin (cost); treatment mine | Pasted program text | n/a | 2026-12-01 |
| Timeline | 18 months from deposit receipt; 6-month extension with forfeiture. Deposit paid ~Jan 2028 build window start not modeled; in-service late 2027 (Gavin 11-18) may conflict with a deposit-then-build sequence. Not modeled; flag. | Gavin | Pasted program text | n/a | 2026-12-01 |
| DIC eligibility | CONFIRMED by Gavin 2026-12-01 using the Colorado Disproportionately Impacted Community map, citing Colorado Revised Statute 24-4-109 (no link supplied). Program also requires the customer to serve income-qualified customers; no project note addresses that part. | Gavin | Gavin's statement, thread 2026-12-01 | Gavin-confirmed; not independently verified by us | 2026-12-01 |
| IQ/DIC results (REopt, 5%, storage ITC 25.5%, controller; PV kWdc / battery kW/kWh; NPV) | **Headline = AC reading + deposit:** PV 803.2 kWdc (669 kWac), 507.7 kW / 2,128 kWh, REopt NPV **+$587.5k**; +DR (+$54.5k) = **+$642.0k**; + DR + avoided outage point (+$139.4k) = **+$781.4k**. Baseline for comparison: +$517.0k / +$571.5k / +$710.9k. Deposit effect alone: -$35.6k, sizing unchanged. Without deposit: +$623.1k. DC reading + deposit: PV 803.2 kWdc, NPV +$608.7k (+DR +$663.2k). DC reading, no deposit: PV 813.9 kWdc, 506/2,116, +$644.4k. | Derived (REopt API runs 2026-12-01) | `reopt/api_notebook/results/*_iqdic*`, `reopt/api_notebook/results/iqdic_comparison.md` | Yes (run outputs; workbook reconciles to REopt within $5) | 2026-12-01 |

## Colorado school electrical-outage closure rule (added 2026-12-05, thread: Cite Colorado school two-hour outage rule)

| Item | Value | Who set it | Source | Verified? | Date |
|---|---|---|---|---|---|
| Rule citation | 6 CCR 1010-6 (CDPHE, Division of Environmental Health and Sustainability, "Rules and Regulations Governing Schools in the State of Colorado"), section 6.9.1(C), under 6.9 Mechanical Requirements / 6.9.1 Electrical. | Derived from official text | https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=6211 (Gavin's designated link); same text in https://www.sos.state.co.us/CCR/GenerateRulePdf.do?ruleVersionId=7490 | Yes: wording read directly from the Colorado Secretary of State CCR PDFs (both versions), 2026-12-05 | 2026-12-05 |
| Exact wording, 6.9.1(C) | "When an electrical service interruption exceeds a period of two hours, the school shall be closed, unless dismissal of the pupils would be detrimental to their physical well being, or unless accessible approved alternatives for providing lighting, temperature control, and hot water are available that meet the requirements of the Department." | Official text | Same two links | Yes, identical in versionId 6211 and 7490 | 2026-12-05 |
| Effective date | ruleVersionId 7490: "Adopted by the Board of Health on January 17, 2018; effective, March 17, 2018." ruleVersionId 6211: effective date not extracted from the PDF (Editor's Notes), wording of 6.9.1(C) identical. Check the SOS rule history page for any later amendment before citing "current". | Official text | Same two links | 7490 date verified; 6211 date NOT verified; currency of both not checked against the SOS history page | 2026-12-05 |
| Related provisions, same rule | 6.9.1(A) operational electrical service and artificial lighting at all times when occupied. 6.7.1(C) same two-hour closure trigger for total water service interruption (alternatives: drinking water approved by the Department). 6.9.4 Heating: minimum 60 F (shops, gymnasiums) and 65 F at 30 in. above floor (classrooms). | Official text | Same two links | Yes (read in versionId 7490) | 2026-12-05 |
| IBC/IFC check | No equivalent two-hour closure provision located in IBC/IFC; not checked against the code text itself (no access). The rule is a CDPHE health rule, not a building-code provision. | Claude (search only) | none | No | 2026-12-05 |
| Use in model | Context for outage design basis only (supports a 6-hour islanded critical-load requirement); not a REopt input. Where it goes in the report is Gavin's decision. | Gavin | n/a | n/a | 2026-12-05 |
