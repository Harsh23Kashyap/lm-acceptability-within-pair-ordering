# src

Library code for scoring and analysis, sealed on 2026-12-01 (`results/freeze.json`). Do not edit these files; a change goes through an `AMENDMENT-<n>.md` and a new run directory.

- `score.py`: scores sentences with one Pythia checkpoint and writes per-sentence p (summed token log probability), u (summed Pile unigram log probability of the scored tokens) and l (scored tokens). Without `--bos` it follows the paper's BOS-free footnote and leaves the first token unscored; with `--bos` it prepends `<|endoftext|>` and scores every sentence token.
- `linking.py`: the development-slice rule and the five linking functions (log prob, SLOR, MORCELA, MORCELA with beta = 1, MORCELA with gamma = 0), their least-squares fits, pair-grouped folds and within-pair decisions.
- `analysis.py`: statistics shared by the baseline and extension runners, including the pooled out-of-fold r gain and its cluster-bootstrap interval.
- `decide.py`: the decision rule for the primary endpoint, with the 0.04 margin fixed before the seal.

These modules are imported by `scripts/`; they have no command line of their own except `score.py`, which the runners call. Tests: `environment/.venv/bin/python -m pytest -q tests` from the package folder.
