# Tariff sensitivity: Schedule PG vs PG-CPP (REopt API, 2026-11-18)

A = `englewood_abb6_corrected_multi` (baseline), B = `englewood_abb6_scenario_b` (battery net meters solar only, no grid charging). The PG-CPP runs (`englewood_abb6_a_pg_cpp`, `englewood_abb6_b_pg_cpp`) are identical except `ElectricTariff`, which uses the custom tariff in `presets/tariff_pg_cpp_custom.json`. All four runs are `optimal` with 0 kWh unserved in the worst-case outage.

| | A on PG | B on PG | A on PG-CPP | B on PG-CPP |
|---|---|---|---|---|
| PV (kW-DC) | 602 | 801 | 54 | 609 |
| Battery (kW / kWh) | 534 / 2,405 | 508 / 2,128 | 615 / 2,752 | 533 / 2,177 |
| NPV vs BAU on the same tariff | $-574k | $-521k | $128k | $64k |
| NPV vs BAU on PG (LCC basis, comparable across tariffs) | $-574k | $-521k | $-129k | $-194k |
| Lifecycle cost | $3.54M | $3.49M | $3.10M | $3.16M |
| Capex | $2.02M | $2.28M | $1.18M | $1.97M |
| Year-1 bill before export credit | $56k | $51k | $80k | $50k |
| BAU year-1 bill on that tariff | $200k | $200k | $218k | $218k |
| Year-1 export credit | $6k | $23k | $0k | $20k |
| Year-1 demand cost (BAU on that tariff) | $26k ($138k) | $25k ($138k) | $22k ($114k) | $14k ($114k) |
| Demand savings vs BAU | $111k | $113k | $92k | $100k |
| Year-1 energy cost (BAU) | $18k ($51k) | $16k ($51k) | $48k ($93k) | $25k ($93k) |
| Grid charging of battery (MWh/yr) | 85 | 0 | 322 | 0 |
| Battery exports (MWh/yr) | 0 | 184 | 0 | 185 |
| Outage: PV / battery to critical load (kWh) | 591 / 2,071 | 786 / 1,875 | 53 / 2,609 | 598 / 2,064 |
| Max hourly export (kW) | 466 | 624 | 31 | 535 |

NPV in REopt is measured against BAU on the same tariff. BAU on PG-CPP costs more ($218k vs $200k year 1, because of CPP energy), so to compare across tariffs use the row "NPV vs BAU on PG", which is lifecycle cost of the PG BAU ($2.97M) minus each case's lifecycle cost.

## Reading
- PG-CPP lowers lifecycle cost in both scenarios: A by about $445k, B by about $327k. On a comparable basis, A on PG-CPP is the cheapest case (-$129k vs staying on PG with no system), though still negative.
- The main driver is PG-CPP's G&T demand charge, which applies only 2-6 pm on weekdays (base $7.57/kW vs $9.55/$14.26 on PG, billed on all hours). The battery can cover that window and the 60 CPP hours ($1.40/kWh), so demand plus CPP costs drop sharply.
- A on PG-CPP drops PV to 54 kW and grows the battery to 615 kW / 2,752 kWh. The battery charges 322 MWh/yr from cheap off-peak grid energy and covers the outage almost alone. With demand billed only 2-6 pm, PV's midday demand value falls and its energy value ($0.04-0.08/kWh) is below its $0.108/kWh LCOE.
- B can't grid-charge, so it still needs PV (609 kW) to charge the battery; its battery still exports about 185 MWh/yr of solar.

## PG-CPP tariff: source and assumptions
- **URDB:** no PG-CPP record exists for PSCo (EIA 15466); checked all Commercial and Industrial records on 2026-11-18. Only PG (2026, `69bdaaa62fd47e7aa2021d1b`) is current.
- **Xcel tariff book** (CO PUC No. 8, downloaded 2026-11-18): PG Sheet 55, PG-CPP Sheets 56-56B, both effective 2021-08-01.
  - PG-CPP: $400.14/mo, distribution demand $3.86/kW, G&T demand $7.57/kW (measured 2-6 pm non-holiday weekdays), CPP energy $1.40/kWh, non-CPP energy $0.00458/kWh, plus all Electric Rate Adjustments.
  - PG base: $394.14/mo, distribution $3.86/kW, G&T $14.26 summer / $9.55 winter, energy $0.00458/kWh.
- **Built tariff:** URDB PG 2026 (includes riders) with PG-CPP's base differences applied:
  - Energy same as URDB PG ($0.04076 off-peak, $0.08303 on-peak 5-9 pm weekdays); CPP hours add $1.39542/kWh.
  - Distribution $5.79/kW flat (URDB PG). G&T only 2-6 pm weekdays: $17.73 summer / $16.65 winter, i.e. $7.57 plus PG's rider adders, assumed additive per kW.
  - Fixed $929.91/mo. Ratchet and holidays not modeled.
- **CPP event schedule (assumed):** 15 events (the tariff maximum), 4 h each, 14:00-18:00 MT, on the 15 non-holiday weekdays Jun 1-Sep 30 with the highest site load 14:00-18:00: 2018-06-05, 06-06, 06-08, 06-14, 06-27, 06-28, 06-29, 07-10, 07-11, 07-19, 07-20, 09-12, 09-13, 09-14, 09-17. In reality Xcel calls events day-ahead from system conditions, with at least 22 h notice; site load stands in for system peak, and REopt dispatches with perfect foresight of the events.
- **Unverified:** whether sheets 55/56 have been revised by the 2025 Colorado electric rate review, and whether riders apply to PG-CPP the same way as to PG.

## Eligibility: this site would not qualify for PG-CPP
- PG-CPP requires a monthly load factor above 30% in each of the prior 12 months. 69593's monthly load factor is 0.22-0.30 from May through September.
- Net-metering customers qualify only if PV nameplate is at most 25% of average monthly peak demand: about 107 kW here. The A/B PV sizes on PG (602/801 kW) and B on PG-CPP (609 kW) exceed that. A on PG-CPP (54 kW) would meet the PV limit but still fails the load-factor test.
- Treat these results as a hypothetical sensitivity.
