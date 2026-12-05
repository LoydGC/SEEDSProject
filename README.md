# SEEDS

School microgrid sizing project (PV + battery, REopt API) for a Colorado secondary school on Xcel/PSCo service.

## Folders
- `reopt/` – API-via-Python notebook/client and validation
- `comstock-69593/`, `comstock-lineage/` – load basis (ComStock building 69593) and its lineage notebook
- `openei-co-schools/` – ComStock Xcel CO secondary-school data and load-factor summaries
- `xcel-co-rates/` – SG vs PG 800 kW monthly bill comparison
- `revenue/` – Xcel CO revenue opportunity notes
- `microgrid/` – concept one-line diagrams
- `englewood-hs-parcel/` – Englewood HS site/land area estimate
- `skills/` – ResStock quickstart skill
- `_archive/` – retired material (moved, not deleted; original paths preserved)

## Secrets
The REopt API key is read from the `REOPT_API_KEY` environment variable only. Never commit keys.
