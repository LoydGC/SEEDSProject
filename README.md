# SEEDS

School microgrid sizing project (PV + battery, REopt API) for a Colorado secondary school on Xcel/PSCo service.

## Folders
- `reopt/` – API-via-Python notebook/client and validation
- `comstock/` – `load_69593/` (load basis, ComStock bldg 69593), `lineage/` (lineage notebook), `schools/` (Xcel CO secondary-school data)
- `xcel-co-rates/` – SG vs PG 800 kW monthly bill comparison
- `revenue/` – Xcel CO revenue opportunity notes
- `microgrid/` – concept one-line diagrams

## Secrets
The REopt API key is read from the `REOPT_API_KEY` environment variable only. Never commit keys.
