# Solar*Rewards C&I IQ/DIC preset vs settled baseline (2026-12-01)

Base: `englewood_abb6_b_itc_sr_mgc_5pct` (PG, 5% discount, storage ITC 25.5%, controller $114.7k). Only Solar*Rewards inputs changed. Runs via REopt API; workbooks reconcile to REopt NPV within $5.

Program terms: Gavin's pasted text from Xcel's Solar*Rewards page (not fetched; no link). Upfront incentive $0.15/W. DIC eligibility confirmed by Gavin (Colorado DIC map, C.R.S. 24-4-109); income-qualified-customer service not addressed anywhere in project notes.

| Case | Upfront $/kWdc | Deposit | PV kWdc / kWac | Battery kW / kWh | REopt NPV | + DR ($54.5k) | + DR + avoided (point $139.4k) | Simple payback (yr) |
|---|---|---|---|---|---|---|---|---|
| Baseline b_itc_sr_mgc_5pct | 0 | not modeled | 803.2 / 669.3 | 507.7 / 2,128 | $517.0k | $571.5k | $710.9k | 11.47 |
| IQ/DIC, AC reading, no deposit | 125 | no | 803.3 / 669.4 | 507.7 / 2,128 | $623.1k | $677.6k | $817.0k | 10.93 |
| **IQ/DIC, AC reading, deposit (headline)** | 125 | $50/kWac, not refunded | 803.2 / 669.3 | 507.7 / 2,128 | **$587.5k** | **$642.0k** | **$781.4k** | 11.11 |
| IQ/DIC, DC reading, no deposit | 150 | no | 813.9 / 678.3 | 506.3 / 2,116 | $644.4k | $698.9k | $838.3k | 10.84 |
| IQ/DIC, DC reading, deposit | 150 | $50/kWac, not refunded | 803.2 / 669.3 | 507.7 / 2,128 | $608.7k | $663.2k | $802.6k | 11.01 |

## Reading
- Adder worth about +$106k NPV (AC reading), +$127k (DC reading). Deposit costs about -$35.6k (AC) / -$35.7k (DC); it is $33.5k nominal at 669 kWac, year 0, no refund.
- Sizing is essentially unchanged: the adder is a flat $/kW credit and PV is already sized by the 900 kW net-metering limit / economics. The DC reading no-deposit case grows PV ~11 kW; with the deposit it returns to 803.2.
- Budget: AC-reading adder $100.4k = 17.5% of the $574,800 remaining 2026 adder budget; DC reading $120.5k = 21.0%. Fits. No per-project cap in the pasted text.
- DR (+$54.5k) and avoided outage (+$139.4k) are unchanged post-processed lines (battery size unchanged).

## Open items
- $0.15/W per AC or DC: Gavin to confirm (AC default).
- Deposit refund at completion: not assumed; text does not say.
- 18-month build window vs late-2027 in-service date: not modeled.
- Income-qualified-customer service: unverified.
