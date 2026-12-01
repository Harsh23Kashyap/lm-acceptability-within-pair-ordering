# Findings

Paper: Tjuatja, Neubig, Linzen and Hao, "What Goes Into a LM Acceptability Judgment?", NAACL 2025, arXiv 2411.02528v3. Question tested here: does MORCELA's gain over SLOR in pooled Pearson r come from ordering the two sentences of a minimal pair better, or only from ranking sentences of different constructions against each other? All numbers below come from a reimplementation of the paper's equations run locally on Pythia; the authors' scripts carry no license and were not run.

## Primary result

Setting sealed as primary: Pythia 410M, `<|endoftext|>` prepended, seed 0, 601 evaluation pairs from 80 Linguistic Inquiry examples, never scored before the seal.

- Within-pair accuracy: MORCELA 535 of 601 (0.890), SLOR 518 of 601 (0.862). Difference +0.028, 95% cluster-bootstrap interval 0.012 to 0.047.
- 19 of 601 pairs were discordant (the two functions disagree on the order). 18 went to MORCELA and 1 to SLOR, above the discordant-pair floor of 10.
- Pooled out-of-fold r gain of MORCELA over SLOR: 0.169 (0.112 to 0.235).
- Interval half-width 0.017, inside the 0.02 precision floor, so the result is not inconclusive on precision.
- Decision under the sealed rule: "refuted: MORCELA orders pairs better than SLOR", the same at 5 of 5 seeds.

The sealed prediction was that MORCELA's pooled r would beat SLOR's while its within-pair accuracy stayed within 0.04 of SLOR's. The pooled r part held. The within-pair part failed: the interval lies above 0 and its upper end, 0.047, passes the 0.04 margin by 0.007.

## Control

SLOR, the paper's baseline, scored on the same p, u and l and fit by the same regression on the same folds, orders 518 of 601 pairs. Raw log probability orders 530 of 601 at the same setting, more than SLOR.

## Mechanism check

Within a pair, MORCELA and SLOR differ only through the length and unigram-mass terms, and both terms vanish when the two sentences match on both.

- 0 discordant pairs among the 151 of 601 pairs with equal length and equal unigram mass (164 of 601 under BOS-free scoring), in all 8 runs at seed 0.
- Among the 251 of 601 pairs of equal length, the discordant share was 0.000 to 0.012 across the 8 runs. Among the other 350 it was 0.034 to 0.149.
- At 410M with BOS, 16 of the 19 discordant pairs have sentences of unequal length (share 0.046 of 350) and 3 have equal length but unequal unigram mass (share 0.012 of 251).

The cancellation argument held: every pair MORCELA wins over SLOR has sentences that differ in length or unigram mass.

## The result depends on the scoring setting

The paper's Section 3.2 footnote scores Pythia without a BOS token; the released README says to add one. Under the footnote's BOS-free scoring, run beside the primary on the same cohort:

- 410M: difference +0.012 (-0.005 to 0.034), 15 discordant pairs, r gain 0.165 (0.102 to 0.232). The sealed rule returns "supported" at 5 of 5 seeds.
- On the cohort, BOS-free scoring under the paper's sentence folds lands close to Table 2. At 14M: MORCELA r 0.372 against 0.375 reported, beta 0.891 against 0.892, gamma 9.33 against 8.211. At 70M: 0.459 against 0.457, beta 0.897 against 0.896, gamma 9.64 against 9.026. Our fits use the 1,202 cohort sentences, not all 1,450.
- With BOS prepended, the fits drift further from Table 2: beta 0.882 and gamma 24.47 at 14M, 0.849 and 12.68 at 70M.

The primary setting was picked on the 124-pair development slice, where BOS-free scoring failed the paper's ordering at 14M (MORCELA 0.417 against SLOR 0.427, gamma 1.19). On the full cohort that failure did not recur. The sealed decision stays "refuted", and the setting closest to the paper's reported values gives "supported".

## Smaller models (seed 0)

- With BOS: +0.027 at 14M, +0.017 at 70M and +0.015 at 160M. Each interval crosses both 0 and the 0.04 margin, so each is "inconclusive". r gains 0.207, 0.121 and 0.154, every interval above 0.
- BOS-free: 14M (+0.007) and 70M (+0.007) are "supported"; 160M (+0.022, -0.003 to 0.050) is "inconclusive".

## The paper's own protocol

Sentence folds, mean r over 5 seeds, 410M with BOS: log prob 0.329, SLOR 0.448, MORCELA 0.616, the beta = 1 ablation 0.594 and the gamma = 0 ablation 0.449. Full-cohort beta 0.704 and gamma 14.3. MORCELA above SLOR above log prob held in 7 of 8 runs. The exception is 14M with BOS, where SLOR (0.153) fell below log prob (0.187). MORCELA's mean r is above SLOR's in 8 of 8 runs, and its pooled r gain interval at seed 0 sits above 0 in 8 of 8, which agrees with the paper's main claim.

## What failed

- The within-pair half of the prediction, as above.
- The baseline on the 124-pair slice was a partial reproduction. BOS-free scoring failed the ordering at 14M. With BOS prepended the ordering and the Figure 3 ablation pattern matched, but r ran high and beta low against the paper (70M SLOR 0.509 against about 0.37; beta 0.729 and 0.687 against 0.892 and 0.896).

## Checks on these numbers

- A separately written validator, importing no producer code, passed 434 of 434 checks and rejected 8 of 8 planted corruptions. With its own folds and bootstrap it got 535 and 518 of 601, +0.028, interval 0.013 to 0.048 and the same decision.
- A clean rerun from byte-identical copies of the sealed files compared 40,000 values and found 0 differences, with the same decision at 5 of 5 seeds.

## Limits

- One cohort pair has identical good and bad text. Every function ties on it, and it counts as not ordered in every accuracy above.
- The "refuted" label rests on an interval end 0.007 past a margin of 0.04 that this study chose, about twice the projected worst-case half-width.
- Pythia only, 4 of the paper's 9 sizes (14M to 410M), and 601 of 725 pairs; the 124 development pairs are excluded.
- The validator does not recompute the sentence-fold r values; those rest on the clean rerun (tolerance 0.002).
- Reimplementation from the paper's equations, not the released scripts.

## Unrun

- Pythia 1B and larger, and the OPT models.
- The 0.860 upper bound.
- The authors' released scripts (no license; argument and path mismatches on reading).
- A literature search for prior work on within-pair ordering; novelty is not established.
- The 160M and 410M checksums are recorded in the receipts but not yet in environment/ as a download step.
