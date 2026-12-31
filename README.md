# Where MORCELA's gain over SLOR sits: a within-pair study

An independent study of "What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length" (Tjuatja, Neubig, Linzen and Hao, NAACL 2025, arXiv 2411.02528v3); not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/lm-acceptability-within-pair-ordering/)
- [GitHub repository](https://github.com/Harsh23Kashyap/lm-acceptability-within-pair-ordering)

## The question

The paper shows that MORCELA, a linking function from language-model log probabilities to acceptability ratings, correlates better than SLOR with human ratings. That gain is measured as one Pearson r over all sentences pooled across minimal pairs. This study asks whether the gain comes from ordering the two sentences of a minimal pair better, or only from ranking sentences of different constructions against each other.

## The finding

Primary setting, sealed before any cohort sentence was scored: Pythia 410M, `<|endoftext|>` prepended, seed 0, 601 evaluation pairs from 80 Linguistic Inquiry examples.

- MORCELA ordered 535 of 601 pairs correctly (0.890). The control, SLOR, fit by the same regression on the same folds, ordered 518 of 601 (0.862). Difference +0.028, 95% cluster-bootstrap interval 0.012 to 0.047; 18 of the 19 discordant pairs went to MORCELA.
- Pooled out-of-fold r rose by 0.169 over SLOR (0.112 to 0.235).
- The sealed prediction was that pooled r would rise while within-pair accuracy stayed within 0.04 of SLOR's. The interval passes the 0.04 margin, so the sealed rule returns "refuted: MORCELA orders pairs better than SLOR" at 5 of 5 seeds. The prediction failed.
- Raw log probability ordered 530 of 601 pairs in the same setting, more than SLOR.
- Mechanism check: 0 discordant pairs among the pairs with equal length and equal unigram mass, in all 8 runs at seed 0 (151 of 601 pairs with the token prepended, 164 of 601 under BOS-free scoring).

The label depends on the scoring setting. Under the paper's BOS-free scoring the 410M difference is +0.012 (-0.005 to 0.034), and the same rule returns "supported" at 5 of 5 seeds. The primary setting was chosen on a 124-pair development slice, where BOS-free scoring put MORCELA (0.417) below SLOR (0.427) at 14M. On the cohort, BOS-free scoring lands close to the paper's Table 2 (14M: MORCELA r 0.372 against 0.375 reported, beta 0.891 against 0.892, gamma 9.33 against 8.211).

`FINDINGS.md` has the full results and `CLAIMS.md` the 17 claims with their evidence.

## What was reproduced, extended and built

- Reproduced: the paper's linking functions, reimplemented from its equations, on Pythia 14M deduped, 70M, 160M and 410M. Under the paper's own protocol at 410M with the token prepended, mean r is 0.329 for log probability, 0.448 for SLOR and 0.616 for MORCELA. The authors' scripts carry no license and were not run.
- Extended and measured: within-pair accuracy of each linking function on a held-out cohort of 601 pairs, with a sealed protocol (`PROTOCOL.md`), a separately written validator and a clean rerun.
- The application (`website/`): a static site where a visitor picks a scoring setting, reads its values and claims, compares it with a second setting and downloads an evidence record that `website/tools/check_export.py` can check.

## Install

Tested on macOS 26, Apple silicon, CPU only. Needs uv (0.11.31 used) and Python 3.11.

```
cd environment && uv sync --frozen --python 3.11 && cd ..
```

Then fetch the 4 Pythia checkpoints at the pinned revisions (`environment/README.md`, step 3) and check them against `environment/models.sha256`. The two data files come from the authors' repository and are not redistributed here (`DATA_AND_LICENSES.md`).

## Run the tests, validator and rerun

From this folder:

```
environment/.venv/bin/python -m pytest -q tests        # 13 passed
environment/.venv/bin/python validate/validate_extension.py --out "$(mktemp -d)/extension-validation.json"
```

The validator and the rerun comparison (`validate/compare_rerun.py`) read per-sentence scores and the ratings file, which are private, so they run only where those files are present. The sealed run is `scripts/run_extension.py` (`scripts/README.md`); it refuses to overwrite results, so a rerun goes in a fresh copy of the sealed files.

## Build and preview the site

```
cd website
npm ci
npm run build      # writes public/data.json from validated results, then dist/
npm run check      # compares dist/data.json with claims.json and a fresh projection
npm run preview    # serves dist/ on 127.0.0.1
```

`SITE_BASE` sets the base path at build time (default `./`).

## Evidence labels

Each claim in `CLAIMS.md` carries one label: `actual local execution` (ran here), `locally frozen` (sealed before scoring), `separately implemented local validation` (recomputed by the separate validator), `clean rerun` (matched by the rerun) or `unrun`. The site was `locally QA checked`: 41 of 41 checks passed, on localhost only.

## Limits

- One cohort pair has identical good and bad text, so every function ties on it and it counts as not ordered.
- The "refuted" label rests on an interval end 0.007 past a 0.04 margin this study chose.
- Pythia only, 4 of the paper's 9 sizes (14M to 410M), and 601 of 725 pairs; the 124 development pairs are excluded.
- Table 2 comparisons use fits on the 1,202 cohort sentences; the paper fits all 1,450.
- The validator does not recompute the sentence-fold r values; those rest on the clean rerun (tolerance 0.002).
- Unrun: Pythia 1B and larger, the OPT models, the authors' released scripts and a literature search for prior work on within-pair ordering.

## Licenses and credits

Our code and aggregate results: MIT (`LICENSE`). Data, model and paper licenses: `DATA_AND_LICENSES.md`. Fonts and design-review credits: `THIRD_PARTY_NOTICES.md`. Ratings from Sprouse, Schütze and Almeida (2013) as shipped by the paper's authors; Pythia checkpoints from EleutherAI (apache-2.0).

Built by Harsh Kashyap. An independent study of "What Goes Into a LM Acceptability Judgment?"; not affiliated with or endorsed by its authors.
