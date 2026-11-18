# Englewood B_itc_sr family: assumptions and sources

| Assumption | Value | Source / note |
|---|---|---|
| Load | ComStock bldg 69593, 1,178,976 kWh/yr, 800 kW peak, year 2018 | NREL ComStock; lineage notebook PR 3 |
| Tariff | Xcel PG (URDB 69bdaaa62fd47e7aa2021d1b) | Gavin; review pending |
| PV / battery costs | REopt defaults ($1,772/kW; $527/kW + $278/kWh) | Gavin accepted defaults for the API runs |
| Scenario | B: battery net meters solar only, no grid charging | Gavin; Xcel CO rule |
| Outage | 6 h, critical load, window Jun 27 13:00-19:00, multi-outage form | worst_case_outage.py; single window only |
| Storage ITC | 30% base, school-owned via elective pay, FEOC met, no PV ITC, no MACRS | Gavin standing rule |
| ITC haircut (tax-exempt bonds) | 15% reduction -> 25.5% effective, applied in `_5pct` run | 26 USC 48E(d)(2) "rules similar to 45(b)(3)": https://www.law.cornell.edu/uscode/text/26/48E ; 45(b)(3) = reduce credit by the lesser of 15% or (tax-exempt bond proceeds / additions to capital account): https://www.law.cornell.edu/uscode/text/26/45 ; same rule for 48 at 48(a)(4): https://www.law.cornell.edu/uscode/text/26/48 ; IRS elective pay FAQ Q42 (tax-exempt bond financing "may result in a reduction of the underlying credit"): https://www.irs.gov/credits-deductions/elective-pay-and-transferability-frequently-asked-questions-elective-pay |
| Solar*Rewards | $0.045/kWh Tier 3, 20 yr, whole-system output, DC:AC 1.2; $50/kWac deposit assumed refunded | https://co.my.xcelenergy.com/s/renewable/solar-rewards (Gavin, updated 11/02/2026) |
| Microgrid controller | $155,000/MW x 0.74 MW = $114.7k, no ITC; via Financial.microgrid_upgrade_cost_fraction 0.05635 | NREL Microgrid Cost Study Phase I, Sec. 3.3.1, pp. 26-27: https://docs.nlr.gov/docs/fy19osti/67821.pdf |
| Discount rate | 5% (REopt default was 6.24%) | Gavin; https://www.municipalbonds.com/news/2025/09/23/school-district-bonds-rally-as-federal-funding-cliff-approaches/ |
| Tax rate | 0 (tax-exempt school) | Gavin |
| AVPP / VPP revenue (NOT modeled in any run) | As-filed $134 gen + $21 trans = $155/kW-yr, + $69 distribution = $224/kW-yr (eligible areas only); aggregator-paid, customer share unknown | `revenue/sources/Hearing_Exhibit_117_Attachment_ZDP-1_AVPP_Program_Plan_Rev1.pdf`, Table 1 p.4 (as filed Jan 2025; not confirmed against final tariff). Screen: `revenue/vpp_generic_assumption.md` |

Haircut caveats: assumes tax-exempt bond proceeds are at least 15% of the storage capital account (the 15% cap then binds; with 100% bond funding the fraction is 1). 48E cross-references 45(b)(3) with "rules similar to", so the mechanics follow 45(b)(3) but I did not find 48E-specific regs in the text fetched. The reduction applies per facility to the credit, and the installed controller is outside the ITC basis.
