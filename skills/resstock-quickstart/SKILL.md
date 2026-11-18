---
name: resstock-quickstart
description: Pull NREL ResStock (End-Use Load Profiles, OEDI S3) residential load profiles for any US state/county/city. Use for 15-min home load files, representative homes by heating type, building metadata (insulation, ACH50, HVAC), or upgrade (retrofit) scenarios.
---

# ResStock quickstart (any location)

Rule: never guess column names or category strings. Look them up in the release's own data dictionary and in the actual metadata values (steps 2 and 4). Checked live 2026-11-07 against release `resstock_amy2018_release_1` (2025.1); list `.../2025/` for newer releases first.

## 1. Layout (public S3, anonymous)
Root: `oedi-data-lake/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/2025/resstock_amy2018_release_1/` (omit `nrel-pds-building-stock/` and the listing is empty). Other releases at `2025/`: `resstock_amy2012_release_1` (typical-year weather), `comstock_*`.

| What | Path under root |
|---|---|
| Docs | `README.md`, `ResStockTechnicalReferenceGuide_2025_1.pdf`, `citation.txt`, `manifest.json` |
| **Data dictionary** | `data_dictionary.tsv` (columns: field_name, field_location, data_type, units, field_description, allowable_enumerations `a\|b\|c`) |
| **Enumeration dictionary** | `enumeration_dictionary.tsv` (metadata_column, enumeration, enumeration_description) |
| Upgrade names | `upgrades_lookup.json` (id -> name; 0 = baseline; ~33 measures: heat pumps, envelope, water heaters, EV, demand flex) |
| Column renames vs older releases | `Column Name Crosswalk.csv` |
| Metadata + annual results | `metadata_and_annual_results/by_state/full/parquet/state=<ST>/<ST>_upgrade<N>.parquet` (also `/csv`, and `national/full`) |
| Individual 15-min series | `timeseries_individual_buildings/by_state/upgrade=<N>/state=<ST>/<bldg_id>-<N>.parquet` |
| Pre-aggregated series | `timeseries_aggregates/{by_state,by_ashrae_iecc_climate_zone_2004,by_building_america_climate_zone,by_iso_rto_region}/upgrade=<N>/...` e.g. `by_state/upgrade=0/state=MN/up00-mn-single-family_detached.csv` (one CSV per building type; weighted state totals) |
| Weather (hourly, per county) | `weather/state=<ST>/<GISJOIN>_2018.csv` (e.g. `G2700530_2018.csv`; Dry Bulb in deg C, RH, wind, GHI/DNI/DHI) |
| Geography | `geographic_information/` (PUMA geojsons, `spatial_tract_lookup_table.csv`) |

- Use `full` metadata, not `basic` (only `full` has all `in.*` columns).
- There is no by_county aggregate; filter metadata by county/city and aggregate individual series with `weight`.
- Timeseries: 35,040 rows, 15-min, calendar 2018 actual weather, timestamp = interval END (first row 00:15). Models are synthetic, not metered homes.
- Cloud container reaches S3 directly; data.openei.org web pages are proxy-blocked.

## 2. Look things up in the real dictionaries first
```python
import pandas as pd
R = 'https://oedi-data-lake.s3.amazonaws.com/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/2025/resstock_amy2018_release_1/'
dd = pd.read_csv(R+'data_dictionary.tsv', sep='\t')          # 715 KB
en = pd.read_csv(R+'enumeration_dictionary.tsv', sep='\t')   # 6 MB; load only when needed
def find(term):                       # search field names + descriptions
    mk = dd.field_name.str.contains(term, case=False) | dd.field_description.str.contains(term, case=False)
    return dd.loc[mk, ['field_name','field_location','units','field_description']]
def allowed(col):                     # valid category strings for an in.* column
    return dd.loc[dd.field_name==col, 'allowable_enumerations'].iloc[0].split('|')
# find('insulation'); allowed('in.hvac_heating_type_and_fuel')
```
- `field_location`: `metadata_and_annual` (metadata columns, ~750) vs `timeseries_aggregates` (column names in the timeseries/aggregate files).
- Dictionary enumerations are release-wide (all states) and can be wrong for a field's real values: `in.county` is documented as county names but actually holds GISJOIN codes (`G2700530`). Always confirm with `df[col].unique()` on the real state file.

## 3. Setup and metadata read (parameterize by state)
```bash
pip install pyarrow pandas matplotlib
```
```python
import pyarrow.parquet as pq, pyarrow.fs as fs
S3 = fs.S3FileSystem(anonymous=True, region='us-west-2')
P = 'oedi-data-lake/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/2025/resstock_amy2018_release_1/'
st, up = 'MN', 0
mpath = P+f'metadata_and_annual_results/by_state/full/parquet/state={st}/{st}_upgrade{up}.parquet'
schema = pq.read_schema(mpath, filesystem=S3)        # cheap: column names without data
print([n for n in schema.names if 'insulation' in n])  # discover columns for this release
cols = ['bldg_id','weight','in.sqft..ft2','in.state','in.county','in.county_name','in.city','in.puma',
        'in.weather_file_city','in.geometry_building_type_recs','in.vintage','in.heating_fuel',
        'in.hvac_heating_type_and_fuel','in.hvac_heating_efficiency','in.hvac_cooling_type',
        'in.insulation_wall','in.insulation_ceiling','in.insulation_floor','in.insulation_foundation_wall',
        'in.insulation_slab','in.insulation_roof','in.insulation_rim_joist','in.infiltration',
        'in.duct_leakage_and_insulation','in.windows','in.geometry_foundation_type','in.geometry_stories',
        'in.bedrooms','in.occupants','in.heating_setpoint','in.cooling_setpoint','in.water_heater_fuel',
        'out.electricity.total.energy_consumption..kwh','out.natural_gas.total.energy_consumption..kwh']
m = pq.read_table(mpath, columns=cols, filesystem=S3).to_pandas()   # always pass columns= (file is ~771 wide)
m['kwh'] = m['out.electricity.total.energy_consumption..kwh']
m['therms'] = m['out.natural_gas.total.energy_consumption..kwh']/29.3071
```
Other upgrades: change `up`; filename and series suffix become `-<N>`.

## 4. Filter by place (check real strings, they differ by state)
```python
print(m['in.city'].value_counts().head(20))                 # format: "MN, Minneapolis"; many places are "<ST>, Not in a census Place"
print(m.groupby(['in.county','in.county_name']).size().head())   # GISJOIN code <-> name
print(m['in.geometry_building_type_recs'].unique())          # Single-Family Detached/Attached, Multi-Family with 2 - 4 Units, Multi-Family with 5+ Units, Mobile Home
sel = m[(m['in.county_name']=='Hennepin County') & (m['in.geometry_building_type_recs']=='Single-Family Detached')]
# city-level: add  & (m['in.city']=='MN, Minneapolis')
```
- Small cities/rural counties may have few or zero models: widen to county, then PUMA (`in.puma`), then climate zone.
- Weather: `in.weather_file_city` names the TMY-style weather source; the actual hourly county file is `weather/state=<ST>/<in.county>_2018.csv`.
- Population-level stats: weight by `weight`. "Typical model" picks: unweighted median is fine.

## 5. Pick representative homes
```python
def pick(df):  # closest to group median in kWh and therms (normalized)
    d = ((df.kwh-df.kwh.median())/df.kwh.median())**2 + ((df.therms-df.therms.median())/max(df.therms.median(),1))**2
    return int(df.loc[d.idxmin(),'bldg_id'])
print(sel['in.hvac_heating_type_and_fuel'].value_counts())   # choose groups from what exists locally
# one pick per (heating type, vintage) group you care about, e.g.
# for (h,v),g in sel.groupby(['in.hvac_heating_type_and_fuel','in.vintage']): print(h,v,len(g),pick(g))
```
Heating fields: `in.heating_fuel` (fuel), `in.hvac_heating_type_and_fuel` (e.g. `Natural Gas Fuel Furnace`, `Electricity ASHP`, `Electricity Baseboard`, `Propane Fuel Furnace`, `None`), `in.hvac_heating_efficiency` (`Fuel Furnace, 80% AFUE`, `ASHP, SEER 15, 8.5 HSPF`), `in.hvac_secondary_heating_fuel`.
Envelope: `in.insulation_wall` (`Wood Stud, R-7`), `in.insulation_ceiling` (attic, `R-49`), `_floor`, `_foundation_wall`, `_slab`, `_roof`, `_rim_joist`; `in.infiltration` = ACH50 string (`30 ACH50`; parse `int(s.split()[0])`); `in.duct_leakage_and_insulation`; `in.windows`. Parse R-values with a regex on the string; uninsulated shows as `Uninsulated`/`None`.
Always give the user `bldg_id` + the full metadata row for each pick.

## 6. Load one building's series
Units: every `out.*` timeseries column is kWh per 15 min, gas included. kW = kWh*4; therm/hr = kWh*4/29.3071.
```python
tpath = lambda b: P+f'timeseries_individual_buildings/by_state/upgrade={up}/state={st}/{b}-{up}.parquet'
names = pq.read_schema(tpath(bid), filesystem=S3).names      # ~192 cols; list real end uses
enduse = [n for n in names if n.startswith('out.') and n.endswith('energy_consumption..kwh')]
t = pq.read_table(tpath(bid), columns=['timestamp']+enduse, filesystem=S3).to_pandas().set_index('timestamp')
kw = t.filter(like='out.electricity')*4
therm_hr = t.filter(like='out.natural_gas')*4/29.3071
```
End-use names follow `out.<fuel>.<enduse>.energy_consumption..kwh`. Fuels: `electricity`, `natural_gas`, `propane`, `fuel_oil`, `site_energy`. Electric end uses include `heating`, `heating_fans_pumps`, `heating_hp_bkup`, `heating_hp_bkup_fa`, `cooling`, `cooling_fans_pumps`, `hot_water`, `lighting_interior/exterior/garage`, `plug_loads`, `refrigerator`, `freezer`, `dishwasher`, `clothes_washer`, `clothes_dryer`, `range_oven`, `ceiling_fan`, `mech_vent`, `ev_charging`, `pv`, `net`, `total`. Gas: `heating`, `hot_water`, `clothes_dryer`, `range_oven`, `fireplace`, `grill`, `total`. Total electric heating = `heating` + `heating_fans_pumps` + `heating_hp_bkup` (+`_fa`); gas-furnace homes still have blower kWh. Look up any unfamiliar one with `find()`.
Outdoor temp is not in the series: join `weather/state=<ST>/<in.county>_2018.csv` (hourly, deg C; interval-start vs end offsets: check timestamps).

## 7. Sanity checks
- Series annual sum equals metadata `out.electricity.total.energy_consumption..kwh` for that bldg_id.
- Report peak both ways (15-min vs hourly differ, e.g. 22.0 vs 18.4 kW for an ASHP home).
- Reference (Minneapolis SFD, 315 models): median 9,280 kWh, 1,604 therms, 1,698 sf; ~79% gas furnace, ~93% any gas heat; typical gas home peaks 5-7 kW in summer; all-electric ASHP ~23,000 kWh, ~22 kW winter peak. Expect very different mixes in the South/West (electric heat, no gas).

## 8. Pitfalls
- Gas is in kWh in the files; therms = kWh/29.3071.
- Timestamps are interval end; 2018 has 35,040 rows (no leap day).
- Column names contain `..` before units; copy exactly; metadata uses `in.sqft..ft2`, timeseries uses `in.sqft`.
- "Home" is ambiguous; confirm single-family detached vs attached/multifamily/mobile (default SFD, say so).
- Value strings (city, vintage, insulation) are exact and state-specific; never hardcode from another state's example.
- A model is a PUMA-level synthetic sample using county weather, not a specific address.
- Upgrades: baseline = 0; for retrofit scenarios compare the same `bldg_id` across `upgrade=N` files, check `applicability` and the name in `upgrades_lookup.json`.
- Large reads: select columns; `national/full` is huge; prefer by_state.

## 9. Deliverables and memory
Per home: 15-min CSV (kW by end use, gas therm/hr, optional outdoor temp) + hourly CSV; one summary CSV (bldg_id, annual kWh/therms, 15-min and hourly peak with timestamp, load factor, and all metadata columns above); one PNG. Record bldg_ids, release, state/county/city filters and the pick rule in project memory.

## 10. ComStock cross-reference
Same bucket: `2025/comstock_amy2018_release_3`. Has `timeseries_aggregates/by_county/upgrade=0/county=<GISJOIN>/` CSVs by building type; utility filter `in.electric_utility_eia_code` (Xcel/PSCo = 15466, `full` only); fixed building-size bins; aggregate with `weight`. It has its own `data_dictionary.tsv`/`enumeration_dictionary.tsv`; use the same lookup pattern.
