# Sensitivity: battery grid charging allowed (vs baseline)

Preset: `presets/englewood_abb6_b_itc_sr_mgc_5pct_gridcharge.json`. Built from baseline `englewood_abb6_b_itc_sr_mgc_5pct` with only two changes: `ElectricStorage.can_grid_charge` false -> true and `ElectricStorage.can_net_meter` true -> false. Baseline controller fraction, 5% discount, 25.5% storage ITC, Solar*Rewards, PG tariff, outage window unchanged. REopt API run `ca07b589-c93a-40ee-99a6-371cac14fda3` (optimal). Sensitivity only; baseline and deck not changed.

| Metric | Baseline (5pct) | Grid charging | Delta |
|---|---|---|---|
| PV (kWdc) | 803.2 | 791.5 | -11.7 |
| Battery kW / kWh | 507.7 / 2,127.9 | 509.3 / 2,190.0 | +1.6 / +62.1 |
| REopt NPV | $517,048 | $434,401 | -$82,648 |
| Initial capex | $2,399,253 | $2,396,159 | -$3,094 |
| Year-1 bill before export credit | $51,142 | $46,282 | -$4,860 |
| Year-1 export credit | $22,874 | $13,852 | -$9,022 |
| Year-1 bill net of export credit | $28,268 | $32,430 | +$4,162 |
| Grid -> battery (kWh/yr) | 0 | 50,177 | +50,177 |
| Peak grid demand (kW) | 166.4 | 123.7 | -42.7 |
| Grid purchases (kWh/yr) | 366,670 | 329,323 | -37,347 |
| Worst-case outage (Jun 27, 6 h): critical load served | 2,661.5 kWh (PV 786.0 + battery 1,875.5) | 2,661.5 kWh (PV 774.5 + battery 1,887.0) | none unserved in either |

Reading: grid charging lowers the demand charge (peak 166 -> 124 kW) but net metering is lost, so export credit drops and the bill net of export credit is $4.2k/yr higher. REopt NPV falls $83k. Sizing is nearly unchanged.

## Post-processed lines (labeled, not in REopt NPV)
- Demand response (20% of $155/kW-yr = $31/kW-yr, 80% of battery kW, 5 yr, 5%): baseline $54.5k; grid-charge $54.7k (407.4 kW enrolled). Change is +$0.2k from battery size only.
- Avoided outage ($7.75/kWh point estimate, 0.325 events/yr x 4,441 kWh, 20 yr at 5%): $139.4k in both cases; it depends on critical load and event length, not on sizing, and the outage is fully served in both runs. No change.
- NPV incl. DR: baseline $571.6k; grid-charge $489.1k. Incl. DR + avoided outage: baseline $711.0k; grid-charge $628.5k.

Note: the Xcel CO rule (battery may net meter only on-site solar energy, not grid energy) is why the baseline sets can_grid_charge=false. This run drops net metering for the battery as the alternative to allow grid charging.
