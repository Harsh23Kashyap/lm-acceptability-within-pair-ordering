# Protocol: does MORCELA's gain over SLOR reach within-pair ordering?

## Status at registration

UNRUN; locally frozen on 2026-12-01 with `python3 -m prt seal` (results/freeze.json). Nothing in the evaluation cohort has been scored by any model. The development slice was used before the seal (BASELINE_FIDELITY.md, results/exposure-ledger.md).

## Question

Tjuatja, Neubig, Linzen and Hao (NAACL 2025, arXiv 2411.02528v3) show that MORCELA correlates better than SLOR with human acceptability ratings, measured as one Pearson r over all sentences pooled across minimal pairs. Does that gain come from ordering the two sentences of a minimal pair better, or only from ranking sentences of different constructions against each other?

## Hypothesis

Mechanism: within a pair, MORCELA and SLOR differ only by (1 - beta) times the difference in u/l and gamma times the difference in 1/l between the two sentences. Both are zero for pairs of equal length and unigram mass. On the development slice, 75 of 124 pairs had equal length and 53 of 124 had equal length and unigram mass.

Prediction: at Pythia 410M on the evaluation cohort, MORCELA's pooled out-of-fold r exceeds SLOR's (95% interval above 0), while MORCELA's within-pair accuracy differs from SLOR's by no more than 0.04 (95% interval inside -0.04 to +0.04).

## Data

- 725 minimal pairs (1,450 sentences) of Linguistic Inquiry examples with z-scored Likert ratings from Sprouse, Schütze and Almeida (2013), as shipped in data/linguistic_inquiry_data.csv of https://github.com/lindiatjuatja/morcela at commit 1897ab59c3c26c7e4de6d6614517d7d4cff2926f, sha256 67fd46140206ad6ba532c496645a7b56bde0684d37fe696be8a2fd9bf8185130. No license is stated, so the file stays in private/data/.
- Pile unigram log probabilities, data/pile_unigram_logprobs.json from the same commit, sha256 cbd698ec6bf8619d71c88ff0ce8ec487bc1b7ea32651e659166f54e4416278d4, private.
- Pythia checkpoints (apache-2.0): 14M deduped at revision 7386d9a4ae45aef494a6e704910394def3037fc5, 70M at a39f36b100fe8a5377810d56c3f4789b9c53ac42, 160M at 50f5173d932e8e61f858120bcb800b97af589f46 and 410M at 9879c9b5f8bea9051dcb0e68dff21493d67e9d4f. The 14M and 70M safetensors sha256 are pinned in scripts/common.py. The 160M and 410M files are not downloaded yet; their sha256 is recorded in the run receipts.

## Evaluation cohort

- Rule, fixed before any scoring: a pair belongs to the development slice when the sha256 of its Linguistic Inquiry example ID (the pair ID without its last two fields) is 0 mod 5, and to the evaluation cohort otherwise (src/linking.py, split). Whole examples fall on one side, so no cohort construction was seen during development.
- Development slice: 124 pairs (248 sentences) from 17 examples, used before the seal for the baseline and the design checks.
- Evaluation cohort: 601 pairs (1,202 sentences) from 80 examples. All 601 are used. The precision floor (95% interval half-width at most 0.02 on the within-pair difference) needs 577 pairs under the worst-case discordance share of 0.06 (1.96 squared times 0.06, divided by 0.02 squared, rounded up). The cohort only just clears that, so no subsample is drawn.

## Methods

- Scoring (src/score.py), primary setting: <|endoftext|> (id 0) prepended, every sentence token scored, p = summed token log probability, u = summed Pile unigram log probability of the scored tokens, l = number of sentence tokens. float32 on CPU. This setting was chosen on the development slice because the BOS-free setting of the paper's footnote did not show the paper's ordering there (BASELINE_FIDELITY.md).
- Linking functions (src/linking.py): log prob, SLOR, MORCELA, MORCELA with beta = 1, MORCELA with gamma = 0, each fit by least squares with an intercept.
- Cross-validation for the endpoint: 5 folds grouped by pair (both sentences of a pair always held out together), seeds 0 to 4. Out-of-fold predictions give the within-pair decisions and the pooled out-of-fold r.
- Within-pair accuracy: share of pairs where the function orders the two sentences as their mean human ratings do. The cohort has no tied pair.
- Runner: scripts/run_extension.py checks the seal, refuses to overwrite results, keeps one gzip receipt per scoring call and logs progress as JSONL.

## Control

SLOR on the same p, u and l, fit by the same regression on the same folds. It is the paper's baseline and has the same information as MORCELA except the 2 free parameters. Raw log prob and the 2 MORCELA ablations are reported beside it.

## Primary endpoint

MORCELA minus SLOR within-pair accuracy at Pythia 410M, primary scoring, seed 0, with a 95% cluster-bootstrap interval. Numerical target for support: interval inside -0.04 to +0.04 and pooled r gain interval above 0.

## Analysis plan

- Independent unit: the minimal pair (601 in the cohort).
- Clustering: pairs are lexical variants of 80 Linguistic Inquiry examples. Every interval resamples examples, not pairs (2,000 resamples, bootstrap seed equal to the fold seed).
- Minimum detectable effect and sample size: on the development slice, MORCELA and SLOR disagreed on 2 or 3 of 124 pairs (share 0.016 to 0.024). Projected 95% half-width on 601 pairs is about 0.012 at share 0.024 and 0.020 at the worst-case share of 0.06; the detectable within-pair difference at 80% power is about 0.018 to 0.028. For the pooled r gain, the slice interval width (about 0.12 to 0.14 over 17 examples) scales to a half-width of about 0.03 over 80 examples, so gains of 0.05 or more are detectable. The paper reports about 0.14 at 410M.
- Discordant-pair floor: 10. With fewer than 10 discordant pairs, the report also gives the bound |difference| at most D/601 beside the interval. The decision still uses the interval.
- Equivalence margin for a tie: 0.04 (4 percentage points of pairs). That is about twice the projected worst-case half-width, and half the smallest gap between raw log prob and SLOR within-pair accuracy on the slice (0.75 against 0.83 at 70M).
- Decision (src/decide.py): supported if the pooled r gain interval is above 0 and the accuracy interval is inside the margin; refuted (better) if the accuracy interval is above 0 and not inside the margin; refuted (worse) if it is below 0 and not inside the margin; inconclusive if the pooled gain interval reaches 0 or the accuracy interval crosses a margin edge.
- Seeds: decisions are computed at all 5 seeds. If they disagree, the final label is "inconclusive: seed-sensitive".
- Mechanism check: at every size and both scoring settings, 0 discordant decisions among pairs with equal length and equal unigram mass, and a higher discordant share among pairs whose lengths differ than among pairs of equal length. A violation of the first part means an implementation fault and triggers Failure handling.

## Secondary measures

- The paper's protocol: 5-fold cross-validation over sentences, mean test-fold r for all 5 functions at all 4 sizes, with seed range; fitted beta and gamma on the full cohort.
- The same endpoint and measures under the BOS-free scoring of the paper's footnote.
- Within-pair accuracy of raw log prob; pooled r gain at 14M, 70M and 160M; discordant counts by length difference.

## Costs

Measured on the slice: 7 to 16 seconds to score 248 sentences per model at 14M and 70M on CPU. Estimated for the cohort: under 2 minutes per run at 14M and 70M, and roughly 5 to 10 minutes per run at 410M, so about 20 to 30 minutes for 8 scoring runs. Downloads for 160M and 410M: about 1.1 to 2.3 GB together (16-bit or 32-bit weights), depending on the stored precision; not measured. Analysis takes seconds. No paid service.

## Rerun tolerance

A clean rerun from the same lockfile and checkpoints must give the same endpoint decision, within-pair accuracies identical to 3 decimals, and r values within 0.002. Per-sentence p may differ by float32 rounding of at most 0.001 nats.

## Failure handling

A scoring failure stops the run, keeps its receipt and writes results/extension-run.json with failure_kept. A mechanism-check violation, or any change of code or settings after the seal, is handled through AMENDMENT-<n>.md and a new run directory, never by editing a sealed file or overwriting results.

## Validation scope

The design tests one property of MORCELA, where its gain sits, on one English dataset and 4 Pythia sizes up to 410M, under a scoring setting chosen on the development slice. It does not test the paper's magnitudes, sizes of 1B and above, OPT or the 0.860 upper bound. A tie supports "no within-pair change beyond 4 points at these sizes", not "no change at all".

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Before it: download Pythia 160M and 410M at the pinned revisions (environment/README.md, step 3).
- Pythia 1B to 12B, all OPT sizes, the inter-group upper bound, the released scripts and any literature search.
