# ITC on storage only: A / B vs A_itc / B_itc (REopt API, 2026-11-18)

- A = `englewood_abb6_corrected_multi`, B = `englewood_abb6_scenario_b` (unchanged baselines, no ITC).
- A_itc = `englewood_abb6_a_itc`, B_itc = `englewood_abb6_b_itc`: same as A and B except `ElectricStorage.total_itc_fraction = 0.30`. PV ITC 0, no MACRS, tax rate 0 (tax-exempt school), PG tariff, REopt default costs.
- Run summaries and workbooks (4 sheets, formulas recalculated, NPV reconciles within $7): `results/*.xlsx`.

| | A | B | A_itc | B_itc |
|---|---|---|---|---|
| PV (kW-DC) | 602 | 801 | 554 | 735 |
| Battery (kW / kWh) | 534 / 2,405 | 508 / 2,128 | 541 / 2,466 | 516 / 2,201 |
| NPV vs BAU | $-574k | $-521k | $-302k | $-274k |
| Capex, gross | $2.02M | $2.28M | $1.95M | $2.19M |
| Storage ITC (30% of battery cost) | - | - | $291k | $265k |
| Capex net of credit (credit discounted 1 yr) | $2.02M | $2.28M | $1.68M | $1.94M |
| Lifecycle cost | $3.54M | $3.49M | $3.27M | $3.24M |
| Year-1 bill before export credit (BAU $200.2k) | $56k | $51k | $59k | $55k |
| Year-1 export credit | $6k | $23k | $5k | $20k |
| Demand savings vs BAU | $111k | $113k | $110k | $111k |
| Battery exports (MWh/yr) | 0 | 184 | 0 | 177 |
| Grid charging (MWh/yr) | 85 | 0 | 93 | 0 |
| Outage unserved (kWh) | 0 | 0 | 0 | 0 |

## Assumptions
- **FEOC compliance is fully met** (Gavin's assumption): the full 30% storage credit, no foreign-entity haircut.
- **Ownership:** the school owns the system and claims the credit as an elective-pay (direct pay) payment. Per the project, the credit is for storage only; PV gets none.
- **Tax rate 0 does not zero the credit.** REopt still applies `total_itc_fraction` as a cash credit in year 1 (confirmed: year-1 cash flow is +$186k in A_itc, which includes the $291k credit). No rebate workaround was needed. Because REopt receives it in year 1 and discounts it, the net capex figure is 30% of battery cost divided by 1.0624 (A_itc: $1,951,919 gross, $1,677,867 net).

## Reading
- The credit improves NPV by about $272k in A (-$574k -> -$302k) and $247k in B (-$521k -> -$274k), close to the discounted credit itself.
- The credit makes batteries cheaper, so the optimizer shifts toward more battery and less PV (A: PV 602 -> 554 kW, battery 2,405 -> 2,466 kWh). B moves the other way for the same reason: PV 801 -> 735 kW and battery 2,128 -> 2,201 kWh.
- B still beats A (B_itc -$274k vs A_itc -$302k). Neither is positive.

## Outage test caveat
The worst-case outage test covers a single start hour (Wed Jun 27, 13:00-19:00, step 4262), chosen at a 792 kW PV reference. A blind validator flagged this. All four runs use that one window, and the results still do. At the optimal PV sizes other windows (for example Jun 28, 11:00-17:00) need similar energy (within about 1-2%), but power and energy at those other start hours were not run through REopt. Multiple start steps (`outage_start_time_steps` over the top candidates, with `min_resil_time_steps=6`) would test them directly.
