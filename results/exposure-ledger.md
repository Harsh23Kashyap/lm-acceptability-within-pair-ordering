# Exposure ledger

What was seen before the seal, so a reader can judge how far the design could have been tuned to the evaluation cohort.

| When | What was seen | Cohort exposed? |
|---|---|---|
| Reading stage, 2026-12-01 | CSV header and first 2 rows (both in example 32.1.martin.20a) | Yes: 2 cohort pairs, sentences and ratings |
| This stage, 2026-12-01 | CSV header and first 6 rows while checking the file format (all 6 in example 32.1.martin.20a) | Yes: 6 cohort pairs, sentences and ratings, no model scores |
| This stage | Counts over all 725 pairs: 97 examples, 0 tied pairs; the bad sentence is rated above the good one in 12 slice pairs and 43 cohort pairs | Aggregate counts only |
| This stage | An earlier pair-level slice rule (sha256 of the pair ID) gave 140 and 585 pairs and was replaced by the example-level rule before any model ran | Counts only |
| This stage | Model scores, fitted parameters, r values and within-pair decisions for the 124 slice pairs: 2 models times 2 scoring settings (results/baseline-a1, results/baseline-a2-bos) | No: slice only |

Design choices made after looking at slice results: the primary scoring setting (BOS prepended), the equivalence margin of 0.04, the precision floor and the worst-case discordance share of 0.06. No cohort sentence has been scored by any model.
