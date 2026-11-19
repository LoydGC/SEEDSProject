# VICE-BEB one bus + simplest V2G revenue row (sandbox, not in REopt baseline)

Added by us (not NREL): inputs `V2G_rate`, `V2G_kW`, `V2G_years` in `Inputs & Outputs!E75:E77`, a revenue row `Model!row 33`, and `+V2G` in the net cash flow (`Model!row 34`). Revenue per year (years 1..V2G_years) = V2G_kW x V2G_rate, flat, no escalation, discounted at the workbook rate. All else = run 1 of `results_1bus_defaults.md` (1 bus, grant $0, workbook defaults, 12-yr life, 3.6%).

| Case | V2G rate | kW | Years | NPV | Change vs no V2G |
|---|---|---|---|---|---|
| No V2G (run 1) | $0 | 56 | n/a | -$180,412 | |
| V2G, full 12-yr bus life | $31/kW-yr | 56 | 12 | **-$163,735** | +$16,677 |
| V2G, AVPP-style 5 years (comparison) | $31/kW-yr | 56 | 5 | -$172,596 | +$7,816 |

- $31/kW-yr = 20% of $155/kW-yr (baseline DR convention; Gavin's conservative unsourced 20% share; $155 from Xcel AVPP Program Plan Ex. 117 ZDP-1 Rev.1).
- 56 kW = 80% x 70 kW. 70 kW is the VICE-BEB default charger power (a charge-only default, not a bidirectional spec); 80% mirrors the baseline battery enrollment. Both are assumptions.
- Payback outputs stay "12" (never pays back).
- Linear check: NPV = -$180,412 + $538 x rate ($/kW-yr) at 56 kW and 12 years. Break-even rate about $335/kW-yr at 56 kW; at the third-party $238/kW-yr figure NPV is about -$52k. Break-even enrolled kW at $31 would be about 600 kW, many times one bus.
- Not modeled: V2G degradation, extra charger/inverter cost, round-trip losses, battery warranty limits, dispatch conflicts with school route energy.
- Discount rate is the workbook's 3.6%, not the project 5% rule (Gavin: workbook defaults).
