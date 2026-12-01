# Data and licenses

## Our files

- Code in `src/`, `scripts/`, `tests/`, `validate/`, `website/src/`, `website/build/` and `website/tools/`: MIT (`LICENSE`).
- Aggregate results in `results/` and the site data `website/public/data.json`: computed here, released under the same MIT terms.

## Inputs that are not redistributed

- Minimal pairs with z-scored Likert ratings: 725 pairs (1,450 sentences) of Linguistic Inquiry examples, ratings from Sprouse, Schütze and Almeida (2013), file `data/linguistic_inquiry_data.csv` of https://github.com/lindiatjuatja/morcela at commit 1897ab59c3c26c7e4de6d6614517d7d4cff2926f, sha256 67fd46140206ad6ba532c496645a7b56bde0684d37fe696be8a2fd9bf8185130. No license is stated, so the file stays in `private/data/` and public files carry aggregates only.
- Pile unigram log probabilities: `data/pile_unigram_logprobs.json` from the same commit, sha256 cbd698ec6bf8619d71c88ff0ce8ec487bc1b7ea32651e659166f54e4416278d4. No license is stated; kept in `private/data/`.
- Per-sentence scores (p, u and l for the 1,202 cohort sentences) under `private/runs/`: derived from the unlicensed sentences, so they stay private. The validator needs them, so it runs only on the private package.
- Pythia checkpoints 14M deduped, 70M, 160M and 410M from EleutherAI, apache-2.0, at the revisions and sha256 listed in `environment/models.sha256`. They are read from a shared model folder and not redistributed.
- The authors' scripts in the same repository (no license): read in `private/` only, never run and never copied. The linking functions were reimplemented from the paper's equations.

## The paper

Tjuatja, Neubig, Linzen and Hao, "What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length", NAACL 2025, https://arxiv.org/abs/2411.02528v3, CC BY-NC-SA 4.0 per the arXiv abstract page. It is cited, not copied; reported values from its Table 2 are quoted for comparison in `BASELINE_FIDELITY.md` and `FINDINGS.md`.

## Python environment

62 packages pinned in `environment/uv.lock` (torch 2.15.0, transformers 5.24.1, tokenizers 0.23.3, numpy 2.4.6, pytest 9.2.0), installed by uv under their own licenses and not shipped.

## Site assets

Fonts and design-review credits are listed in `THIRD_PARTY_NOTICES.md`.
