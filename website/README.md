# Website

A static site for this study: the paper's question, method and our reproduction, the extension and its result, and one application that lets a visitor pick a scoring setting, read its values and claims, compare it with a second setting and download an evidence record.

## Build and preview

```
npm ci
npm run build      # writes public/data.json from validated results, then dist/
npm run check      # compares dist/data.json back to claims.json and a fresh projection
npm run preview    # serves dist/ on 127.0.0.1
```

`SITE_BASE` sets the base path at build time (default `./`, so every path is relative).

The QA runner serves `dist/` as it is and does not build it, so run `npm run build` and `npm run check` before every QA run.

## Data path

- `build/project_data.py` refuses to write `public/data.json` unless `results/extension-validation.json` passed and every result file it lists still has the recorded sha256. Per-sentence inputs under `private/` are rehashed when present; a public copy without them is reported, not failed.
- Every value in the application is checked against its claim's `display_values` in `claims.json` at build time.
- `claims-allow.txt` lists the few structural numbers on the page that are not results.

## Export checker

`python3 website/tools/check_export.py <record.json>` (run from the package folder) accepts a downloaded evidence record only when its package version and data sha256 match the site data, every claim id exists, every value equals the site data for that setting, and each verdict follows from its interval under the sealed margin.

## Design

`UI-SPEC.md` is the design contract, `palette.json` the declared colour pairs (checked by `python3 -m prt contrast`), `design-entry.json` the registry entry, and `UNSLOP_REVIEW.md` the review of the screenshots.
