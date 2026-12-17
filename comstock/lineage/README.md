# ComStock lineage notebook

`comstock_lineage.ipynb` rebuilds, from the public NREL ComStock 2025 R3 data on OEDI S3, every number used for the school load basis (building 69593), and checks each step against the files committed in this repo. Outputs are saved in the notebook, so it reads on GitHub (including mobile) without running anything.

## Run it
- **Codespaces:** open the repo in a Codespace (the `.devcontainer` installs everything), open the notebook, Run All.
- **Local:** `pip install -r comstock/lineage/requirements.txt`, then `jupyter lab`.
- First run pulls the metadata and time series over anonymous S3 (about 1 to 5 minutes, ~150 MB cached in `comstock/lineage/cache/`, git-ignored). Needs about 8 GB RAM.
- Re-execute from the command line: `jupyter nbconvert --to notebook --execute --inplace comstock/lineage/comstock_lineage.ipynb`

## Secrets
None. The bucket is public and read anonymously. No API key is read, written or committed.

## Reference files compared against
`comstock/schools/comstock2025r3_xcel_co_schools.csv`, `comstock_school_load_factors_per_building.csv`, `comstock_secondary_enduse_breakdown.csv`, and `comstock/load_69593/*.csv`.
