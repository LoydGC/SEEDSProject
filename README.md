# SEEDS

School microgrid sizing project (PV + battery, Gurobi/Pyomo model) for a Colorado secondary school on Xcel/PSCo service.

## Folders
- `formulation/` – running DIY model constraints and problem formulation
- `reopt/` – REopt formulation notes, API-via-Python notebook/client, validation, Westlake v2 cost reference
- `openei-co-schools/` – ComStock / Jeffco / Xcel secondary-school load profiles and load-factor summaries
- `openei-mpls-home/` – ResStock Minneapolis home load profiles
- `xcel-co-rates/` – SG vs SGL/PG 800 kW monthly bill comparisons
- `revenue/` – Xcel CO revenue opportunity notes
- `microgrid/` – concept one-line diagrams
- `englewood-hs-parcel/` – Englewood HS site/land area estimate
- `skills/` – ResStock quickstart skill

## Secrets
The REopt API key is read from the `REOPT_API_KEY` environment variable only. Never commit keys.
