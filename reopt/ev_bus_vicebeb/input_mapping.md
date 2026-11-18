# EESI article figures -> NREL VICE-BEB input mapping (NOT entered; mapping only)

Status: mapping only. No article number has been entered, no scenario has been run, and the NREL workbook is unmodified (defaults). Not part of the REopt baseline (`b_itc_sr_mgc_5pct`).

Sources
- Article: EESI, *Electric school buses in Colorado*, 2022-01-26 (`revenue/sources/EESI_electric_school_buses_Colorado_2022-01-26.pdf`). Figures are for the West Grand / La Plata Electric Blue Bird bus.
- Model: NREL VICE-BEB workbook, release 2021-02-05 (sheet "Inputs & Outputs", values in column E, named ranges in column D; sheet "Model" is the 20-year cash flow).
- Method report: https://www.nlr.gov/docs/fy20osti/74832.pdf (supplied by Gavin as `financial_analysis_be_transit_buses.pdf`). Section refs below are to its "General / Diesel Bus / BEB / Charger Costs" bullets and Appendix Table A-1.

How the model works (short)
- It is an incremental cash flow: BEB project vs. buying a diesel bus. Year-0 outlay = (EB price - diesel price) x buses + chargers + installation - grant (`Model!D7:D11`). Later years add avoided diesel fuel and diesel maintenance, subtract electricity, EB maintenance and charger O&M.
- Timeline is columns D..X = years 0..20. Year 0 and the final year each count 6 months (`Model!D2:X2`), so `Bus_Life` = 20 is the maximum the sheet supports.
- Output cells: NPV `Inputs & Outputs!D3` (`NPV`), discounted payback `D4`, simple payback `D5`, GHG `D6`.
- Defaults reproduce the report's baseline for 4 depot-charged transit buses with a $1.5M grant. Cached workbook values at defaults: NPV $747,290, discounted payback 3.62 yr, simple payback 3.38 yr (the report quotes $785,000 / 3.6 yr; the workbook is a slightly newer version).

## A. Article figures and where they would plug in

| Article figure | Sheet / cell | Named range | VICE-BEB default (unit) | Conversion / note |
|---|---|---|---|---|
| EV bus $400,000 | Inputs & Outputs!E28 | `Price_Electric_Bus` | $887,308 per bus (TCRP Synthesis 130 average) | Direct entry, $/bus. Whole-bus price including battery. The workbook does not add battery cost on top (the report's Table A-1 does; see section D). |
| Diesel bus ~$260,000 (implied: $400k "nearly twice", $140k delta) | Inputs & Outputs!E16 | `Cost_Diesel_Bus` | $480,000 per bus (CARB 2016, 40-ft transit) | Direct entry, $/bus. The article never states $260k; it is $400k - $140k. |
| $140,000 premium | Inputs & Outputs!E46 (calculated) | `Inc_Cost` | $407,308 per vehicle (= E28 - E16) | Do NOT type it. It falls out of E28 - E16. Entering $400k and $260k gives $140k, matching the article. |
| 20-year expected lifetime | Inputs & Outputs!E14 | `Bus_Life` | 12 years (APTA procurement guideline) | Direct entry, years. Also sets `EVSE_Life` (E64 = Bus_Life) and the horizon of the cash flow. 20 is the sheet's maximum (columns up to year 20). Battery replacement logic then triggers; see section C. |
| Diesel fuel $0.43/mi | Inputs & Outputs!E17 (+ E18) | `Diesel_efficiency` (gal/100mi), `Diesel_Price` ($/gal) | 22.57 gal/100mi (4.43 mpg, Gillig 40-ft); $3.18/gal (EIA 2018) = $0.718/mi | Model has no $/mi input. $/mi = (gal/100mi / 100) x $/gal. Pick one and solve the other. Option 1, keep default $3.18/gal: mpg = 3.18 / 0.43 = 7.40 mpg -> E17 = 100/7.40 = 13.52 gal/100mi. Option 2, keep default 4.43 mpg: price = 0.43 x 4.43 = $1.91/gal (unrealistic). Option 1 or a sourced school-bus mpg + back-solved price is the sensible route. Note the E17 unit is gal per 100 mi, not mpg. |
| EV fuel $0.16/mi | Inputs & Outputs!E31 (+ E42, E66) | `EV_efficiency` (kWh/100mi), `Electricity_Price` ($/kWh), `EVSE_Efficiency` | 181.46 kWh/100mi; $0.1275/kWh; 91.4% = $0.253/mi | Billed electricity includes charger loss: $/mi = (kWh/100mi / 100) / 0.914 x $/kWh. Option 1, keep default $0.1275/kWh: E31 = 0.16 x 0.914 / 0.1275 x 100 = 114.7 kWh/100mi (1.15 kWh/mi). Option 2, keep default 181.46 kWh/100mi: price = 0.16 x 0.914 / 1.8146 = $0.0806/kWh. The article does not say whether $0.16 includes demand charges or charger loss; this assumes it is energy only, delivered at the meter. |
| "Operation and maintenance costs are much lower" (no numbers) | Inputs & Outputs!E39, E20 | `EB_Maint_Costs`, `Diesel_Maint` | $0.64/mi and $0.88/mi (TCRP 130; Utilimarc/AFLEET) | Article gives no $/mi, so nothing to enter. Defaults are transit-bus figures and stay unless a school-bus source is found. |
| Bidirectional charging station (Blue Bird bus + bidirectional charger), cost not stated | Inputs & Outputs!E56, E57 | `EVSE_Price`, `EVSE_Installation` | $50,000 and $17,050 per EVSE (depot, TCRP 130) | Article says the $140k delta "plus the cost of a bidirectional charging station" but gives no price. No number to enter. Keep defaults until a sourced bidirectional figure is found; flag as a placeholder. |
| V2G / peak-shaving savings ("cover the delta in five years") | none | none | none | VICE-BEB has no V2G revenue or export row. It would need a new line on the Model sheet (not an existing input). The article's claim is qualitative and not tied to a $/kW figure. |
| Grants ($210,000 plus utility funds, partly zero-interest loan) | Inputs & Outputs!E13 | `Grant_amount` | $1,500,000 total (FTA Low-No 2018 median, 4 buses) | Gavin has not approved any grant. For one bus the default $1.5M would dominate the result, so it must be set to $0 explicitly; it is not an article-driven input. |
| Bus count: one bus | Inputs & Outputs!E12 | `No_Vehicles` | 4 | Not an article figure (article describes one bus). `No_EVSEs` (E55) follows it for depot charging. |

## B. Inputs the article does not cover (would stay at NREL defaults)

Ordered roughly by NPV influence in the NREL report (Table ES-1), then by how badly the transit default fits a school bus.

| Input | Cell / named range | Default (unit) | Why it matters for one school bus |
|---|---|---|---|
| Annual miles | E11 `Annual_mi` | 32,814 mi/yr (APTA 2018 transit average) | Biggest mismatch. Fuel and maintenance savings scale linearly with it. Per the report, VMT is the 5th most influential input. A school bus drives far fewer miles; needs a sourced school-bus figure. At the article's $0.43 - $0.16 = $0.27/mi, fuel savings are about $8.9k/yr at 32,814 mi but about $3.2k/yr at 12,000 mi (arithmetic only, no model run). |
| Days per year driven | E32 `days_per_year` | 312 (6 days/wk x 52) | Transit schedule; a school year is about 180 days. Only affects daily distance, charges/day and (in "cycles" mode) battery life. No effect on cash flow in default "years" mode. |
| Discount rate | E10 `Discount_Rate` / `ROR` | 3.6% (S&P Municipal Bond Index, 5-yr return, April 2019) | Project standing rule is 5% (municipalbonds.com, 2025-09-23). Not an article figure; Gavin's rule would override the default when entered. |
| EB maintenance | E39 `EB_Maint_Costs` | $0.64/mi | 2nd-largest cost driver after diesel maintenance in the report. Transit average. |
| Diesel maintenance | E20 `Diesel_Maint` | $0.88/mi | 4th most influential input in the report. Transit average. |
| EB maintenance under warranty | E40, E41 | 1 year at $0.18/mi | One-year Proterra warranty assumption. |
| Charger count, price, install | E55, E56, E57 | 1 per bus; $50,000; $17,050 | Article gives no cost; see bidirectional row above. |
| Charger power | E59 `EVSE_Peak_draw` | 70 kW | Used only for the demand charge (`Total_Peak_draw` = power x chargers). A bidirectional school-bus charger is typically much smaller; value would need a source. |
| Demand charge, load delta | E43 ($3.45/kW), E24 (132 depot buses), E60 (= E24 x 1.54 kW = 203 kW) | see left | With one 70 kW charger, 70 < 203 so the monthly demand charge = $0 (`Model!D23`). The delta is tied to the number of diesel buses at a depot, which does not describe a school building. The cached default (4 chargers, 280 kW) is $265/month. |
| Electricity price escalation / diesel price escalation | E44 (-0.1%/yr), E19 (+0.7%/yr) | EIA AEO 2019 | Applied compounding from year 1, so the article's $/mi would hold only in year 0. |
| Battery capacity | E30 `Battery_Capacity` | 351 kWh (depot average, 9 transit models) | Feeds battery cost (E45 = capacity x $137/kWh = $48,087), residual, range and cycles. A school bus pack is smaller. Does not enter the purchase price. |
| Battery life, replacement, salvage | E33 `Years_or_Cycles`="years", E34 `Expected_battery_life`=12, E37 `Battery_Cost_Redux`=8.24%/yr, E52, E53 | see section C | Not in the article. At a 20-year bus life the 12-year battery replacement turns on. |
| Residual values | E25 (diesel 15%), E38 (EB 15% of price excluding battery), E65 (charger 0%) | 15% / 15% / 0% | Not in the article. |
| Driver time savings | E22 ($19.61/h), E23 (0 h/wk) | | Zero effect at default. |
| GHG | E67 12.5464 kg/gal, E68 0.4173 kg/kWh, E69 $0/kg | | Does not touch NPV at $0/kg. Only affects the D6 GHG output. |
| Diesel station ops | E21 | $0/yr | Retail diesel price assumed to include it. |

## C. Battery replacement at a 20-year life (default logic)

- `Battery_Life` (E36) = ROUND(`Expected_battery_life`) = 12 in "years" mode. Because 12 < `Bus_Life` (20), the model charges one replacement in year 12 (`Model!row 19`) and credits battery salvage then (row 16).
- Replacement cost (E52) = `Battery_Cost` x (1 - 0.0824 x 12) = $48,087 x 0.0112 = about $539 per bus. The linear 8.24%/yr cost decline reaches about 99% by year 12, so the replacement is essentially free. The formula has no floor: a battery life above about 12.1 years would give a negative replacement cost.
- Salvage: E53 = (100/157) x the same $539 = about $343 at year 12; a second salvage line at year 20 is smaller still (`Model!row 17`).
- Practical effect: at defaults the battery adds almost nothing to a 20-year case. This is a modeling artifact (the cost-decline schedule is a straight line), not a real battery price forecast. Flag before relying on any 20-year result.
- "cycles" mode (E33) instead computes life = cycles / (days/yr x charges/day), capped at `Bus_Life`; irrelevant to the default.

## D. Discrepancies between the NREL report and the workbook

- Battery cost: report says $268/kWh (DOE 2015); workbook E45 uses $137/kWh (BNEF 2020). Only affects residual and replacement.
- Incremental cost: report Table A-1 = (EB price + battery cost + shipping) - diesel price. Workbook E46 = EB price - diesel price (no battery or shipping term). With a whole-bus price like $400k this matters: the workbook treats $400k as the full price.
- EB residual: report says same % as diesel on the bus; workbook applies 15% to (price - battery cost) and handles the battery separately.
- Cost-decline rate: report text "8%", workbook 8.24%.
- Report baseline NPV $785,000, workbook default NPV $747,290.

## E. Next step (awaiting Gavin)

Entering the article numbers needs: a school-bus annual-mileage source, a decision on the diesel $/gal vs mpg split (section A), charger cost/power, whether to override the 12-year battery assumption, and an explicit grant = $0 and one bus. The old sandbox's -$410k NPV is a different model and is not comparable until those are set.

## F. Annual miles and school days (Gavin's method, 2026-11-18; not yet entered)

| Item | Cell / name | Value | Basis |
|---|---|---|---|
| Miles per bus per school day | (derived) | about 50 mi/day = 20,000 mi/day / about 400 buses | CPR News, "The soaring cost of diesel means a bumpy road for school buses in Colorado," Rae Solomon, 2026-09-23 (supplied by Gavin as `school_bus_numbers.pdf`): Jefferson County fleet of "close to 400 school buses" covering "more than 20,000 miles a day." |
| School days per year | E32 `days_per_year` | 180 (Gavin's call) | Article gives no count. Gavin found a Denver Public Schools calendar with 174.5 student contact days ([DPS 2026-27 calendar](https://files-backend.assets.thrillshare.com/documents/asset/uploaded_file/4086/Dps/7213239b-4f99-4fa5-be53-886b3b5158f2/DPS-Calendar-2026-27_ENGLISH.pdf?disposition=inline), URL supplied by Gavin, not fetched by us: host blocked by the environment proxy); 180 allows for trips and other extra days. |
| Annual miles | E11 `Annual_mi` | about 9,000 mi/yr = 50 x 180 | Replaces the 32,814 transit default (APTA 2018) if Gavin approves. |

Assumption gaps (flagged by Gavin: "not perfect"):
- "Close to 400" and "more than 20,000" are both approximate; 20,000 is a floor, so 50 mi/day is slightly low.
- It is one district, a fleet average that mixes routes and the "twice a day" run; an electric bus may be assigned shorter or longer routes than the average bus. Field trips and sports trips are not counted.
- Denver Public Schools is quoted at about 12,000 mi/day but the article gives no bus count, so it cannot be turned into a per-bus figure.
- School-day count 180 is Gavin's judgment, anchored to a DPS calendar (174.5 student contact days; [DPS 2026-27 calendar](https://files-backend.assets.thrillshare.com/documents/asset/uploaded_file/4086/Dps/7213239b-4f99-4fa5-be53-886b3b5158f2/DPS-Calendar-2026-27_ENGLISH.pdf?disposition=inline), URL supplied by Gavin, not fetched by us).
- E32 changes only daily distance and charges/day; in the default "years" battery mode it does not change cash flow.
- Side note: the article reports Colorado diesel at $6.22/gal (AAA, Sep 2026) versus the workbook default $3.18/gal (E18). Not used; workbook default stays unless Gavin says otherwise.
