# Offline comparison (no live calls; network blocked, no key)

Two no-context agents each wrote a script from docs. Dry-run payloads compared field by field (21 fields incl. 8760-load count/min/max/sum).

- Identical except `ElectricLoad.year`: A=2023, B=2022 (both non-leap; harmless).
- Same endpoints (`POST /stable/job`, `GET /stable/job/<uuid>/results`), same field names, same key param (`api_key` query).
- Shared unverified: statuses besides `Optimizing...`/`optimal`; `Financial.npv` presence; `ElectricTariff.year_one_*_cost_before_tax` names; blended demand rate units; encoding of "no tax incentives" (both ITC 0, MACRS 0, bonus 0, tax rate 0); hosted REopt.jl version (PV cost fields differ by docs version).
- Handling differences: A treats statuses not starting with optimizing/queued/processing/running/pending as terminal, retries 429/5xx; B treats anything but optimizing/queued/running as terminal, retries 404 right after submit.
- Live results comparison: PENDING (needs allowed host + REOPT_API_KEY).
