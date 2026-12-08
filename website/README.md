# website

A single page that shows the study: pick a stratum and seed, draw the evidence as the twin network or SWIP reads it, compare the three probabilities, and download an export.

- `npm ci`, then `npm run build` (runs build/project_data.py with ../environment/.venv, then vite).
- `npm run check`: build/check_projection.py compares every field in dist/data.json back to the results.
- `python3 tools/check_export.py <export.json> dist/data.json`: accepts an export only if its hash, claim ids and values match.
- `SITE_BASE` sets the base path (default `./`).
- UI-SPEC.md and UNSLOP_REVIEW.md record the design and its review.
