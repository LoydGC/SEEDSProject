# Xcel Solar*Rewards (C&I) vs. base, PG tariff, storage ITC, worst-case outage

Incentive: pay-for-performance on whole-system PV output, 20 yr, flat (no escalation). DC:AC 1.2. Tier set by resulting kWac; each result re-checked against its tier.
Tiers: 8-250 kWac $0.04; 250.1-500 $0.0475; 500.1 kW-1 MW $0.045. Max 1 MWac = 1,200 kWdc.

| Run | Tier rate | PV kWdc | PV kWac | Batt kW / kWh | NPV | Net capex (after ITC) | Yr-1 bill | Yr-1 export credit | PV of incentive (20 yr) |
|---|---|---|---|---|---|---|---|---|---|
| A_itc (no SR) | - | 554 | 462 | 541 / 2,466 | -$302k | $1.68M | $58.8k | - | - |
| B_itc (no SR) | - | 735 | 612 | 516 / 2,201 | -$274k | $1.94M | $55.2k | - | - |
| **A_itc_sr** | $0.045 | 789 | 658 | 509 / 2,190 | **+$290k** | $2.03M | $46.4k | $14.0k | $631k |
| **B_itc_sr** | $0.045 | 801 | 667 | 508 / 2,128 | **+$362k** | $2.04M | $51.3k | $23.0k | $640k |
| A_itc_sr cap 500 kWac | $0.0475 | 600 | 500 | 534 / 2,431 | +$203k | $1.75M | $55.0k | $6.2k | $506k |
| B_itc_sr cap 500 kWac | $0.0475 | 600 | 500 | 534 / 2,350 | +$215k | $1.73M | $64.1k | $14.0k | $506k |

Tier iteration: A at $0.0475 landed at 658 kWac (Tier 3), so it was rerun at $0.045 (consistent). B at $0.045 landed at 667 kWac (consistent). Larger systems at $0.045 beat capping at 500 kWac for $0.0475 (A +$290k vs +$203k; B +$362k vs +$215k).

Notes
- Deposit $50/kWac (A ~$33k, B ~$33k at 658/667 kWac) assumed refunded; excluded from NPV.
- Incentive is not taxed (tax rate 0). Excel Cash Flow has a Production incentive column; PBI degradation is solved to match REopt's lifecycle incentive (reconciles within $8).
- Not modeled: 18-month build window (+6 months with deposit forfeiture). Budget: $491,858 of the 2026 annual incentive budget was available on 11/02/2026; each system's nominal 20-yr incentive is about $1.15M (about $58k/yr), so confirm how the program reserves budget for multi-year payments.
- Program text: rate applies to whole-system output per the program page; confirm in the REC contract.
- Outage test is still the single Jun 27 13:00 window; 1,000 kW injection limit not applied.

## Microgrid controller (b_itc_sr_mgc)
Controller $155,000/MW x 0.74 MW (critical-load basis) = $114,700. Source: NREL Microgrid Cost Study Phase I, Sec. 3.3.1, pp. 26-27 (mean controller cost), https://docs.nlr.gov/docs/fy19osti/67821.pdf.
Method: REopt has no lump-sum cost field outside storage. Used Financial.microgrid_upgrade_cost_fraction = 0.05635 x net-present capex of the PV+storage serving the outage; realized cost $114,710. REopt adds it to the objective once, with no ITC/MACRS applied (confirmed: the workbook reconciles to REopt NPV within $6 with ITC on storage only). The fraction scales with capex, so it could shift sizing; here sizing did not change.

| | PV kWdc | Battery kW / kWh | NPV | Capex (gross) |
|---|---|---|---|---|
| B_itc_sr | 801 | 508 / 2,128 | +$361.6k | $2.278M |
| B_itc_sr_mgc | 801 | 508 / 2,128 | +$246.9k | $2.393M |

## 5% discount rate and tax-exempt-bond ITC haircut
Sources and caveats: see ../ASSUMPTIONS.md. Storage ITC 30% -> 25.5% (15% reduction, 26 USC 48E(d)(2) / 45(b)(3)).

| Run | Rate | Storage ITC | PV kWdc | Batt kW/kWh | NPV | Gross capex | Net capex | ITC $ (yr 1) | Controller $ |
|---|---|---|---|---|---|---|---|---|---|
| b_itc_sr_mgc | 6.24% | 30% | 801 | 508/2,128 | +$246.9k | $2.393M | $2.150M | $257.7k | $114.7k |
| b_itc_sr_mgc_d5 | 5% | 30% | 803 | 508/2,128 | +$555.9k | $2.397M | $2.152M | $257.7k | $114.8k |
| b_itc_sr_mgc_5pct | 5% | 25.5% | 803 | 508/2,128 | +$517.0k | $2.399M | $2.191M | $219.1k | $116.9k |

Discount-rate effect +$309k; haircut effect -$39k. The controller cost rises by about $2k as the ITC shrinks because the fraction applies to net-present capex.
