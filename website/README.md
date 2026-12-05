# website

Static site for this study: the question, the 5-pair result with the ReBRAC control, the mechanism check, a pair inspector with export, and a paired MSE chart. Every number comes from claims.json display_values or claims-allow.txt.

- `npm ci`, then `npm run build` (runs build/project_data.py, then Vite; output in dist/).
- `npm run check` runs build/check_projection.py.
- `npm run preview` serves dist/ on 127.0.0.1.
- `SITE_BASE` sets the base path (default `./`).
- `python3 tools/check_export.py <export.json>` recomputes L from an exported record and checks file hashes against results/primary-validation.json.

Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
