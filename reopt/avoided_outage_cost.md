# Avoided outage cost, Englewood baseline (b_itc_sr_mgc_5pct)

**Status: candidate, NOT in the baseline.** REopt VOLL stays $0. The REopt run, sizing (PV 803 kWdc, battery 508 kW / 2,128 kWh) and headline NPV are unchanged. Workbook: `reopt/api_notebook/results/englewood_abb6_b_itc_sr_mgc_5pct.xlsx`, sheet "Avoided Outage" (formulas, blue = inputs) and Summary H47:I50.

## Formula
avoided cost per yr = events per yr × critical load × duration × $/kWh not served
- Critical load 92.5% × 800.17 kW = 740.2 kW; duration 6 h; **4,441 kWh per event** (the REopt dispatch serves 2,662 kWh in the Jun 27 13:00–19:00 window because load drops after school hours; using 4,441 kWh is the design-level figure).
- PV over 20 yr at 5%, annuity factor 12.462, flat real dollars, no escalation.

## $/kWh not served
| | $/kWh | Source | Notes |
|---|---|---|---|
| Low | 3.00 | NREL Port Arthur TX case study, general VoLL for a school district: https://docs.nlr.gov/docs/fy25osti/87735.pdf | Only school-district number found. NREL calls VoLL "highly subjective". Emergency-shelter VoLL is $9.67/kWh (not used). |
| High | 12.50 | LBNL ICE (Sullivan, Schellenberg, Blundell 2015), medium/large C&I, Table ES-1, 2013$: 4 h $12.1, 8 h $12.9, interpolated to 6 h. 1 h is $21.8. https://www.osti.gov/servlets/purl/1172643 | C&I average, not school-specific; 2013$ not inflated. Summer is ~15% above the annual weighted average (Table ES-2). |
| Point | 7.75 | Midpoint of low and high (derived) | Not a published value. |

Schools likely value an avoided 6 h outage below the C&I average: no lost sales, instruction can often be rescheduled or the school closed. Value that remains: food safety, HVAC/safety, emergency-shelter role if designated, and lost instruction days. Not quantified here. ICE does not report an education category; the model's industry list is Services / Public Administration etc. The LBNL $/kWh figures are per average kW of customer demand, so applying them to peak-based critical load may overstate.

## Frequency (input, Gavin to set)
**Point uses Gavin's 117 min** (Colorado SAIDI without major events, https://usenergydata.org/charts/saidi/?tab=chart&time=2013..2025&states=Colorado; supplied by Gavin, not fetched by us, host blocked). Low and high use all-event state SAIDI (EIA data, as reproduced on https://ferc.gov/how-affordable-and-reliable-your-power): 141.5 min (2022), 99.2 (2023), 255.1 (2024); SAIFI 0.917 / 0.865 / 1.142. **Unverified: seen only in a search snippet; ferc.gov and eia.gov are blocked in this session. Not PSCo-specific; PSCo-only SAIDI/SAIFI not found.** An older figure (2013 data) for PSCo was 114 min and 1.18 interruptions (Inside Energy, https://insideenergy.org/2015/03/20/ie-questions-how-long-is-your-blackout/, also snippet only).

Conversion used: events/yr = SAIDI / 60 / 6 h (expected outage hours as equivalent 6-h events). SAIFI is not used because most interruptions are far shorter than 6 h (2024 CAIDI ≈ 224 min). The probability of a 6 h+ event is lower than this, and a school-hours event is a subset; both are ignored.

## Result
| Case | SAIDI (min/yr) | Events/yr | $/kWh | Avoided $/yr | PV 20 yr @5% | REopt NPV + avoided | NPV incl. DR + avoided |
|---|---|---|---|---|---|---|---|
| Low | 99.2 (CO 2023) | 0.28 | 3.00 | $3,671 | **$45,751** | $562,794 | **$617,285** |
| Point | 117 (CO, w/o major events, Gavin) | 0.33 | 7.75 | $11,186 | **$139,398** | $656,441 | **$710,932** |
| High | 255.1 (CO 2024) | 0.71 | 12.50 | $39,336 | **$490,217** | $1,007,260 | **$1,061,751** |

Baseline for comparison: REopt NPV +$517k; incl. demand response +$572k. Using the 2,662 kWh actually served in the modeled window instead of 4,441 kWh scales every PV by 0.60.
