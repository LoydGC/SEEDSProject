# VICE-BEB, one bus, all other inputs at workbook defaults (sandbox, not in REopt baseline)

Per Gavin 2026-11-18: keep workbook defaults, 12-yr bus and 12-yr battery as in the workbook, go to one bus. Article numbers and the school-bus miles method are NOT entered in these runs. NREL original untouched; copies recalculated with LibreOffice (cached values present, named ranges kept, NREL intro/disclaimer sheet kept).

| Input | Cell | Value used | Source |
|---|---|---|---|
| Number of buses | E12 `No_Vehicles` | 1 (changed from 4) | Gavin |
| Grant | E13 `Grant_amount` | Run 1: $0 (changed from $1,500,000). Run 2: $1,500,000 (VICE-BEB default) | Gavin has not approved any grant; Run 2 shown only because defaults were requested |
| Everything else | | VICE-BEB default (3.6% discount, 32,814 mi/yr, 12-yr bus and battery, $887,308 EV bus, $480,000 diesel bus, $50,000 + $17,050 charger, etc.) | NREL |

| Output | Run 1: 1 bus, no grant (`vice-beb_1bus_no_grant.xlsx`) | Run 2: 1 bus, default $1.5M grant (`vice-beb_1bus_default_grant.xlsx`) |
|---|---|---|
| Net present value | -$180,412 | +$1,319,588 |
| Discounted payback | 12 yr = never within the 12-yr life | 0 (project cash-positive on day 1) |
| Simple payback | 12 yr = never within the 12-yr life | 0 |
| Upfront net cost | $474,358 | -$1,025,642 (grant exceeds cost) |
| GHG reduced over life | 791,221 kg CO2e | same |

Run 2 is not meaningful: the $1.5M default grant was sized for four buses and exceeds the whole one-bus project cost. Use Run 1.

What drives Run 1
- Upfront: $407,308 bus premium + $50,000 charger + $17,050 install = $474,358.
- Years 1-12 net savings about $24k/yr (fuel plus maintenance at 32,814 mi/yr, partly offset by electricity and no demand charge since 70 kW < 203 kW delta), plus residual values at year 12. Total does not recover the premium at 3.6%.
- Year-0 net cash flow -$455k includes half a year of operating savings.
- Both outputs showing 12 mean the payback formula never found a positive cumulative cash flow; read as "no payback."

Open: the article inputs ($400k/$260k, $/mi, 20 yr), 9,000 mi/yr (50 mi x 180 days), 5% discount rate are all still pending Gavin's go; see `input_mapping.md`.
