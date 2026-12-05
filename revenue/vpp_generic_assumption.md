# Generic VPP / demand-response revenue assumption (commercial or school battery)

Researched 2026-11-18. Status: **candidate, not yet modeled**. AVPP basis updated 2026-11-18 to the Xcel as-filed exhibit (see "Xcel AVPP as filed" below). No REopt run. Not Colorado-specific.
Verified = I fetched the page this session and read the number. Several primary sources (DOE Liftoff PDF, Brattle report, National Grid, Cape Light Compact) were blocked by the environment network policy and are marked UNVERIFIED.

## Recommendation (per kW of enrolled battery, customer-side, before ITC)

| Case | $/kW-yr | Basis |
|---|---|---|
| Low | **12.6** | Voltus online calculator (project data point; generic, no program named) |
| **Point** | **60** | Judgment. Unchanged judgment. Was framed as about 25% of $238.11; now about 39% of $155 or 27% of $224. Aggregator share is NOT sourced. |
| High | **200** | Northeast C&I battery programs, $200-275/kW-summer (Cape Light figure UNVERIFIED; Eversource pilot verified but is a pilot) |

Applied to this project: enrollable power is about 500 kW (AVPP per-DER cap; battery is 507.7 kW). Point = about $30k/yr; low = about $6k/yr; high = about $100k/yr. Gross AVPP ceiling at 500 kW = about $77.5k/yr (as-filed $155) or $112k/yr (as-filed $224, distribution area only); the earlier $119k used the third-party $238.11.
The range is wide because payment design differs: capacity-style programs (AVPP, ConnectedSolutions) pay $200+/kW-yr, while Xcel PPR and Voltus-style generic DR pay about $10/kW-yr. Which program the school can actually join drives the number far more than the exact point.

## Data points

| # | Figure | $/kW-yr | Source | Verified |
|---|---|---|---|---|
| 1 | **Xcel AVPP as filed (primary source):** generation $134 + transmission $21 = $155/kW-yr; + distribution $69 = $224/kW-yr (distribution only in eligible areas). Up to 100 events/yr, min 1/quarter, 24/7, <=4 consecutive h, 5-yr term. Paid to the aggregator quarterly; aggregator fee $13.86/kW-yr paid by the aggregator. | 155 / 224 gross to aggregator | `revenue/sources/Hearing_Exhibit_117_Attachment_ZDP-1_AVPP_Program_Plan_Rev1.pdf` (Hearing Ex. 117, Att. ZDP-1 Rev.1, Proceeding Nos. 24A-0547E & 25A-0061E, Jan 31 2025, as filed), Table 1 p.4, p.11, p.13 | Yes (PDF read directly); final tariff No |
| 1b | Third-party AVPP figure (superseded as primary): gen $151.70 + trans $21.67 + dist $64.74 = $238.11 at a 90% performance line ($264.56 nameplate); summer-only paid 70%; reports the $13.86 fee eliminated. | 238.11 | [vpp.services AVPP page](https://vpp.services/colorado/avpp.html) (third-party; tariff sheets not retrieved) | Page Yes; tariff No |
| 2 | AVPP events: up to 80/yr year-round or 60/season summer-only. Per-event duration not on page; project log has <=4 h from Decision C25-0903. | n/a | [vpp.services](https://vpp.services/colorado/avpp.html); [Decision C25-0903](https://earthjustice.org/document/colorado-puc-decision-december-2025) (via ASSUMPTIONS.md) | Page Yes; decision Prior |
| 3 | Eversource ConnectedSolutions+ pilot, SE Mass.: $275/kW Jun-Sep + $100/kW Apr, May, Oct, Nov; up to 150 events/yr; residential and commercial. Greater Boston pilot: businesses average $250/kW battery curtailment; 2-10 pm, Jun-Sep. These are targeted-substation pilots, not the statewide rate. | 250-275 (summer) | [Utility Dive](https://www.utilitydive.com/news/eversource-launches-targeted-load-management-pilots-in-massachusetts/824248/) | Yes (article read; event length not stated) |
| 4 | Voltus homepage: "up to" $174/kW-yr CAISO, $450/kW-yr NYISO, $470/kW-yr ISO-NE. "Earnings values are gross and approximate." Revenue share not stated. These are market-wide DR, not battery-specific. | 174-470 gross, up to | [voltus.co](https://www.voltus.co) | Yes (page read) |
| 5 | Voltus online calculator, 1 MW commercial | 12.6 | Coordinator-provided; no link | Not re-fetched |
| 6 | Xcel Peak Partner Rewards: $2/kW-mo Jun-Sep ($8/kW-yr) + $0.70/kWh; Xcel dispatched 4 events in 2023 | about 8-12 | `revenue/xcel_peak_partner_rewards.md` | Prior |
| 7 | Brattle "Real Reliability" (2023, for Google): VPP net cost to utility 40-60% below gas peaker or utility-scale battery for 400 MW; 60 GW VPP saves $15-35B over a decade. Residential-heavy resource mix. No $/kW-yr in the article. | n/a | [Utility Dive](https://www.utilitydive.com/news/vpps-provide-same-resource-adequacy-as-gas-peakers-large-batteries-at-up-t/649570/) (secondary) | Article Yes; Brattle report UNVERIFIED (blocked) |
| 8 | DOE VPP Liftoff: 80-160 GW by 2030; about $10B/yr grid cost savings; most VPP capacity today is DR. No $/kW-yr found. | n/a | [Utility Dive](https://www.utilitydive.com/news/virtual-power-plant-vpp-doe-liftoff-tesla-voltus/693525/) (secondary) | Article Yes; Liftoff PDF UNVERIFIED (blocked) |

## Xcel AVPP as filed (verified from the exhibit, 2026-11-18)
Source: `revenue/sources/Hearing_Exhibit_117_Attachment_ZDP-1_AVPP_Program_Plan_Rev1.pdf` (Hearing Ex. 117, Att. ZDP-1 Rev.1, Proceeding Nos. 24A-0547E & 25A-0061E, Jan 31 2025, as filed). Read directly from the PDF. NOT confirmed against the final approved tariff (Decision C25-0903 changed some terms).

| Item | As filed | Page |
|---|---|---|
| Generation capacity value | $134/kW-yr (derived from cost of a 4-hour battery) | 4, 11 |
| Transmission capacity value | $21/kW-yr (Denver Metro constraint) | 4, 11 |
| Distribution capacity value | $69/kW-yr, applicable areas only; feeder list given to aggregators confidentially | 4, 10 |
| Events | up to 100/yr, min 1/quarter, 24/7, up to 4 consecutive h/day | 4 |
| Term | 5 years; values fixed at enrollment, subject to change in later solicitations | 4, 11 |
| Payment | quarterly (within 60 days of quarter end) to the aggregator; Figure 2 example: $155 = $39/kW per quarter | 11-13 |
| Performance | average adjusted performance x quarterly rate; each event <80% of obligation = 0; capped at 110%; battery measured by average discharge kW AC at the inverter | 12-13 |
| Removal | average adjusted performance <80% in two event quarters within 24 months: removal plus liquidated damages on the aggregator (remainder of program year) | 13 |
| Aggregator Service Fee | $13.86/kW-yr of committed capacity, paid by the aggregator | 11 |
| Size limits | aggregation >= 100 kW AC ; each individual DER <= 500 kW nameplate | 7 |
| Battery rules | keep >= 20% storage after an event; federal tax credits for storage allowed (p.4); DER already in a performance-based Xcel DR program (e.g. PPR) cannot enroll (p.4) | 4, 8 |

The 500 kW figure is the per-DER nameplate cap, not an aggregation minimum. The 507.7 kW battery exceeds it by 7.7 kW, so enroll at most 500 kW (or derate the inverter).
The cover page carries a draft note, "MONS TO REPLACE W XCEL PAGE", so the filing was still a draft-format document.

### Old $238.11 vs 134 + 21 + 69
- As filed: $155 without / $224 with distribution value. The vpp.services $238.11 is $14 higher than $224 (+6%) and $83 higher than $155 (+54%).
- The third-party figure is quoted "at a 90% performance line" with a $264.56 nameplate; back-solving gives components of about $168.6 / $24.1 / $71.9 (nameplate) versus filed $134 / $21 / $69 (+26% / +15% / +4%). The page does not say where those components come from. Plausible cause: values revised in the final decision or tariff. I did not verify that. The two sources are not comparable until the final tariff is read.
- Distribution value: Englewood is **unknown**. Xcel gives the eligible-feeder list only to aggregators, confidentially. The school's 13.8 kV feeder from West Substation is not on any list I can see. Treat $155 as the base and $224 as upside, to be confirmed by an aggregator (e.g. Voltus).

### Revenue to the school screen (gross to aggregator, before any share)
Enrolled capacity: 80% of 508 kW = 406 kW (Gavin's framing), and 500 kW (per-DER cap, 100% obligation) for reference. Aggregator fee at $13.86/kW-yr is paid by the aggregator out of its take.

| Enrolled | Rate | Gross $/yr | Fee $13.86 (aggregator) | School keeps 100% | 75% | 50% | 25% |
|---|---|---|---|---|---|---|---|
| 406 kW | $155 | 62,990 | 5,630 | 62,990 | 47,240 | 31,500 | 15,750 |
| 406 kW | $224 | 91,030 | 5,630 | 91,030 | 68,280 | 45,520 | 22,760 |
| 500 kW | $155 | 77,500 | 6,930 | 77,500 | 58,130 | 38,750 | 19,380 |
| 500 kW | $224 | 112,000 | 6,930 | 112,000 | 84,000 | 56,000 | 28,000 |

Shares are illustrative; the aggregator split is unsourced. Caveats: payment scales with average adjusted performance (full pay at 100% of obligation, nothing for any event under 80%); delivering above obligation pays at most 110%, so enrolling 406 kW while the battery can deliver 508 kW wastes capacity; events draw the battery down to 20% SOC, which competes with the 6 h resilience requirement; AVPP and Peak Partner Rewards are exclusive for the same kW. Not run in REopt; baseline unchanged.

## Unverified leads (search snippets only; do not use as inputs)
- National Grid MA battery page: $275/kW for average Jun-Sep performance (residential page). https://www.nationalgridus.com/MA-Business/Connected-Solutions/BatteryProgram (blocked)
- Cape Light Compact C&I: $200/kW-summer, 30-60 events/summer, 5-year lock. https://www.capelightcompact.org/wp-content/uploads/2025/05/CI-DR-Program-Materials-April-2025.pdf (blocked)
- Brattle 2026 work via secondary report: $200/kW-yr home battery performance payment, $150 EV, $50 thermostat. No link retrieved.
- California DSGS: $2/kWh incremental load reduction (CEC slides); funding renewal uncertain. Per kWh, not per kW-yr, so not converted. Not fetched.
- LBNL: older mass-market DR study says emergency DR is typically under 100 h/yr and 2-4 h minimum calls; LBNL VPP Profiles and Inventory covers 180 VPP programs (https://www.osti.gov/biblio/2502074, page read; no payment data on the page).

## Aggregator revenue share
No sourced figure found. AVPP page says the aggregator's terms with the customer set the share, with no approved minimum. Voltus does not state its share publicly. The 25% net in the point value is a placeholder judgment; replace it with a Voltus quote.

## Event counts and durations
- AVPP: 80/yr (60 summer-only), <=4 h per Decision C25-0903 (Prior).
- Eversource pilots: 40-60 (Boston battery, residential) up to 150/yr; window 2-10 pm Jun-Sep.
- Cape Light C&I (unverified): 30-60 per summer.
- Xcel PPR: 4 events dispatched in 2023.

## Conflict with resilience
- AVPP as-filed rules require a 20% SOC reserve after events (from ASSUMPTIONS.md; Hearing Ex. 117 ZDP-1 Rev.1). A 20% floor of 2,128 kWh is about 426 kWh, below the 6 h critical-load requirement (about 740 kW x 6 h = 4.4 MWh from solar plus battery), so enrolled kW competes with resilience unless PV covers the 6 h.
- Event hours of 2-10 pm on summer days fall when the school is mostly out of session, which lowers the conflict with the load profile.
- Battery charges from PV only, so event energy is not replaced from the grid; frequent events (60-80/yr) may leave the battery partly discharged going into an outage.
- AVPP excludes DERs also enrolled in Peak Partner Rewards (see ASSUMPTIONS.md); do not stack them.
- Per-DER cap of 500 kW vs 507.7 kW battery: enroll about 500 kW.

## Open items
1. Fetch the blocked primaries (DOE Liftoff PDF, Brattle report, National Grid, Cape Light) once those hosts resolve. They were added to the allowlist but did not resolve in this session.
2. Get a Voltus quote (revenue share, C&I battery eligibility under AVPP).
3. Confirm the final Schedule AVPP tariff sheets (as-filed $134/$21/$69 vs final).
4. Ask an aggregator whether the school feeder is a distribution-value area.
