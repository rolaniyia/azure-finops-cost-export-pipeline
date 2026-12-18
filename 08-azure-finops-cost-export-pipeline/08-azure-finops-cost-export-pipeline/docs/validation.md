# Validation and publication controls

- Source CSV: 15 rows, GBP, usage dates 1–3 December 2026.
- Sanitised CSV preserves costs, dates, service categories and record count. Subscription and resource-group names are replaced; resource IDs, meter IDs, offer IDs and ancillary fields are omitted.
- Lab raw-to-clean reconciliation difference: zero, as reported by the author. Original PBIX calculations were not independently executed.
- Public dataset validation: run `python scripts/validate_costs.py`.
- Before sharing a PBIX, replace the source with the public CSV, remove private queries/parameters and connection paths, refresh, inspect the model and save a new public copy. Review screenshots for residual identifiers.
