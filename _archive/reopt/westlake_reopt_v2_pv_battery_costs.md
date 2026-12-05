# Westlake HS REopt v2: PV and battery costs

Source: WestlakeReOptv2.pdf (17 pp, REopt web tool). "In" = input assumption, "Out" = REopt result.

## PV
| Item | Value | Type | Page |
|---|---|---|---|
| Installed cost | $1,772/kW-DC | In (default) | 13 |
| O&M | $18/kW-DC/yr | In (default) | 13 |
| Size bounds | 500–800 kW-DC, rooftop fixed, 20° tilt, DC/AC 1.2 | In | 11, 13 |
| Optimal size | 500 kW-DC (pinned at the minimum) | Out | 1, 7 |
| PV capex (derived) | 500 × $1,772 = $886,000 | Derived | — |
| Production | 763,045 kWh/yr (~1,526 kWh/kW) | Out | 3 |
| PV LCOE | $0.058/kWh | Out | 7 |
| Federal ITC | 30% | In (default) | 13 |
| State / utility rebates, PBI | $0 | In | 13–14 |
| MACRS | 5-yr, 100% bonus | In (default) | 14 |

## Battery
| Item | Value | Type | Page |
|---|---|---|---|
| Energy cost | $278/kWh | In (default) | 14 |
| Power cost | $527/kW | In (default) | 14 |
| Constant cost | $0 | In | 14 |
| O&M | 4.0% of upfront cost per yr | In (default) | 14 |
| Replacement cost (kW, kWh, constant) | $0, year 10 | In (default) | 14–15 |
| Optimal size | 198 kW / 894 kWh (~4.5 h) | Out | 1, 7 |
| Battery capex (derived) | 198×$527 + 894×$278 = $352,878 | Derived | — |
| ITC | 30% | In | 15 |
| MACRS | 5-yr, 100% bonus | In | 15 |
| Size class | Large Commercial (400–10,000 kW); result is outside it | In / flag | 1, 11 |

## Combined results
| Item | Value | Type | Page |
|---|---|---|---|
| Upfront capital before incentives | $1,238,922 | Out | 7 |
| Capital + replacements after incentives (PV) | $631,210 | Out | 6 |
| Year 1 O&M before tax | $23,117 (PV ~$9.0k + batt ~$14.1k) | Out | 7 |
| Lifecycle O&M (PV) | $277,442 | Out | 6 |
| Year 1 utility bill | $220,964 → $115,762 (−$105,202; demand −$68,089, energy −$30,035, export −$7,078) | Out | 6 |
| 25-yr LCC | $2,423,305 BAU → $2,178,207 | Out | 7 |
| NPV | $245,098 | Out | 2, 7 |
| Simple payback | 9.09 yr | Out | 7 |
| IRR | 9.5% | Out | 7 |
| Financial | 25 yr, 6.24% discount, 26% tax rate, 1.66% elec escalation, 2.5% O&M escalation | In (default) | 12 |

## Flags
- Tax-exempt owner: the 26% tax rate plus 100% bonus MACRS give a district depreciation value it cannot use (third-party ownership is set to No). The ITC is still available via elective pay. Rerun with tax rate 0% and no MACRS (or with TPO) to get a NPV that holds up.
- Battery size class: the class is 400–10,000 kW, but the result is 198 kW. REopt itself warns that small-class costs ($/kW, $/kWh) are higher, so the battery may shrink or drop out.
- Battery replacement is $0 at year 10. The 4%/yr O&M may be meant to cover augmentation, but the report does not say so.
- PV is pinned at its 500 kW minimum, so the optimum may be below 500 kW. Rerun with min = 0.
- Net metering is modeled at full retail with a 1,766,016 kW size limit. That number is the 120% kWh cap (1,766,016 kWh) entered as kW. On PG, exports likely offset energy only, not demand.
- Hourly model with a 15-min demand charge: REopt cautions that demand savings ($68k/yr, the largest item) may be overstated.
- Not in the report: interconnection, soft costs, microgrid controls/switchgear, Solar*Rewards REC, and outage-value costing. Resilience was checked only via ERP (24 h, 50% critical load).

## Site vs. school microgrid case
- Load is the same basis: simulated secondary school, 1,471,680 kWh/yr = 168 kW average, Xcel PG (pp 10–11).
- Peak: the load-duration chart tops out around 650–700 kW, not 800 kW (p 4, read from the chart).
- Location 39.65, −104.98 is the Englewood MS/HS site (3800 S Logan), even though the run is named "Westlake HS" (p 10).

---

# v3 rerun (WestlakeReOptv3.pdf, 17 pp)

## Inputs changed vs v2
| Item | v2 | v3 | Page |
|---|---|---|---|
| Battery size class | Large Commercial (400–10,000 kW) | Commercial (40–400 kW) | 11 |
| Battery energy cost | $278/kWh | $560/kWh | 14 |
| Battery power cost | $527/kW | $676/kW | 14 |
| Net-metering size limit | 1,766,016 kW | 1,140 kW | 10 |
| Everything else (PV $1,772/kW, 30% ITC, 26% tax, 100% bonus MACRS, $0 battery constant/replacement, PV 500–800 kW bounds) | — | unchanged | 12–15 |

## Results
| Item | v2 | v3 | Page |
|---|---|---|---|
| PV | 500 kW | 500 kW (still at min bound) | 1, 7 |
| Battery | 198 kW / 894 kWh | 66 kW / 156 kWh (~2.4 h; inside class range, no warning) | 1, 7 |
| Battery capex (derived) | $352,878 | 66×$676 + 156×$560 = $131,976 | — |
| Upfront capital before incentives | $1,238,922 | $1,017,992 | 7 |
| Capital + replacements after incentives (PV) | $631,210 | $518,624 | 6 |
| Year 1 O&M | $23,117 | $14,280 | 7 |
| Year 1 bill | $115,762 (−$105,202) | $147,611 (−$73,352) | 6 |
| — demand savings | −$68,089 | −$40,899 | 6 |
| — energy savings | −$30,035 | −$25,390 | 6 |
| NPV | $245,098 | $114,447 | 7 |
| Payback / IRR | 9.09 yr / 9.5% | 10.27 yr / 8.2% | 7 |

## Flags after v3
- Resolved: battery class mismatch. Net-metering limit is now a realistic kW value (it did not bind in either run).
- Still open: 26% tax rate plus 100% bonus MACRS on a tax-exempt school; battery constant cost and replacement still $0; PV still pinned at 500 kW; hourly model may overstate the 15-min demand savings.
