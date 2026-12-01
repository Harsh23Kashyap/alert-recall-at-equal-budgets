# Site: CenAlert at equal alert budgets

Static site for this study: the question and finding, the paper half, our extension, and the event desk (pick a real reported event, read its evidence, compare it with a second event, download a case sheet).

- `index.html`, `404.html`, `src/`: the page. `src/draw.ts` draws the trace with the matching window; `src/main.ts` runs the desk.
- `build/project_data.py`: writes `public/data.json` from the validated run outputs (hashes checked against `results/extension-validation.json`) and the pinned series files (checked against `environment/inputs.sha256`). It needs the artifact in `private/upstream/`; if it is missing, run `environment/.venv/bin/python scripts/fetch_inputs.py` from the package folder first.
- `build/fill_claims.py`: copies the claim sentences from `claims.json` into `index.html`; run it after claims change.
- `build/check_projection.py`: compares `dist/data.json` and the page's claim sentences back to `claims.json` and `results/`.
- `tools/check_export.py`: checks a downloaded case sheet, from the package folder: `python3 website/tools/check_export.py <file>`.

Build: `npm ci && npm run build` (projection, type check, Vite build, projection check) writes `dist/` with `index.html`, `404.html` and `data.json`. Preview: `npm run preview`. QA: `cd ../../toolkit/qa && node qa.mjs ../../projects/study-010`. The base path comes from `SITE_BASE` (default `./`). The home link in `404.html` is `SITE_BASE` when that is an absolute path or URL and `/` otherwise, because a host serves the 404 page at any depth.
