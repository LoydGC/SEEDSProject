# Tariff sensitivity: Schedule PG (baseline) vs Schedule SG

Only `ElectricTariff.urdb_label` changed. Run 26bd43c1-c8ac-4b9b-8e71-25af6f420327 (2026-12-01).

| | PG baseline | SG | Change |
|---|---|---|---|
| REopt NPV | $517,048 | $725,384 | +$208,336 |
| NPV incl. DR | $572K | $780,145 | +$208K |
| NPV incl. DR + avoided outage (point) | $711K | $919,542 | +$208K |
| PV (kWdc) | 803.2 | 786.4 | -16.8 |
| Battery kW / kWh | 507.7 / 2,127.9 | 509.9 / 2,146.9 | +2.2 / +19 |
| Year-1 energy cost (with system) | $15,429 | $16,893 | +$1,464 |
| Year-1 demand cost (with system) | $24,627 | $28,424 | +$3,797 |
| Year-1 fixed cost | $11,087 | $1,101 | -$9,986 |
| Year-1 export credit | $22,874 | $16,876 | -$5,998 |
| Year-1 net bill (with system) | $28,268 | $29,542 | +$1,274 |
| Year-1 BAU bill | $200,211 | $213,112 | +$12,901 |
| Year-1 bill savings incl. export credit | $171,943 | $183,570 | +$11,627 |
| Capex | $2,399,253 | $2,374,582 | -$24,671 |

Why: NPV is measured against each tariff's own no-system bill. SG's BAU bill is $12.9k/yr higher (higher demand rates), so the same load reduction saves more. The with-system net bill is nearly the same on both tariffs (+$1.3k on SG). This is not a statement that SG is cheaper to be on; the school is on primary service (PG).
