# Baseline fidelity

Written on 2026-12-01 before the baseline ran. The Reported, Ours and Tolerance sections were not edited after the run; the Verdict was added after it.

## Reported

Source: Tjuatja, Neubig, Linzen and Hao, NAACL 2025, arXiv 2411.02528v3. Values marked "about" were read off a plot by eye.

| Pythia size | log prob r (Figure 2, page 5) | SLOR r (Figure 2) | MORCELA r (Table 2, page 13) | beta (Table 2) | gamma (Table 2) |
|---|---|---|---|---|---|
| 14M (deduped) | about 0.15 | about 0.31 | 0.375 | 0.892 | 8.211 |
| 70M | about 0.19 | about 0.37 | 0.457 | 0.896 | 9.026 |

- Ordering in Figure 2: MORCELA above SLOR above raw log probability at every Pythia size.
- Figure 3 (page 5): MORCELA with beta = 1 overlaps full MORCELA at 14M and 70M; MORCELA with gamma = 0 tracks SLOR within about 0.015.
- Data: 1,450 sentences (725 minimal pairs) with z-scored Likert ratings; r is Pearson r averaged over 5 cross-validation test folds.
- The authors release data and scripts but no scores, fitted outputs, logs or fit checkpoints. There is no released output to check our pipeline against, so the baseline is a small fresh run on the development slice.

## Ours

- Code: a reimplementation from the paper's equations (src/linking.py, src/score.py). The released scripts carry no license and have argument and path mismatches on reading, so they were not run.
- Slice: development slice only, 124 pairs (248 sentences) from 17 of the 97 Linguistic Inquiry examples. Rule: an example is in the slice when the sha256 of its ID is 0 mod 5. The other 601 pairs (1,202 sentences, 80 examples) are the evaluation cohort and are not scored before the seal.
- Models: Pythia 14M deduped (revision 7386d9a4) and 70M (revision a39f36b1), the 2 smallest of the paper's 9 Pythia sizes. float32 on CPU, torch 2.15.0, transformers 5.24.1.
- Scoring: BOS-free as in the Section 3.2 footnote. No BOS token is added, the first token is not scored, and l counts tokens 2 to n. Tokens come from the pinned tokenizer.json with add_special_tokens=False.
- Unigram term: each scored token ID is decoded to its string and looked up in the released Pile unigram table. A token missing from the table gets the table minimum, and the count of such tokens is reported. The released eval script splits a decoded string on spaces instead; we do not follow that path.
- Fitting: ordinary least squares with an intercept (numpy). The paper uses one unseeded shuffled 5-fold split; we repeat 5-fold cross-validation over sentences with seeds 0 to 4 and report the mean and range. beta and gamma come from one fit on all slice sentences.

## Tolerance

Stated before running. The slice is 248 sentences, so the standard error of r near 0.4 is about 0.05, and the slice values can sit away from the full-data values by sampling alone.

1. Ordering (required): at both sizes, mean cross-validated r is MORCELA > SLOR > log prob.
2. Each r within 0.10 of the reported value.
3. beta below 1 and gamma above 0 at both sizes; beta within 0.15 and gamma within 4 of Table 2.
4. Ablations: MORCELA with beta = 1 within 0.03 of full MORCELA, and MORCELA with gamma = 0 within 0.03 of SLOR.

Decision rule: all 4 hold gives "within tolerance". A failed ordering (item 1) is a discrepancy that stops the design until it is explained. Items 2 to 4 failing alone are recorded and checked again on the full cohort in the sealed run.

## Verdict

Added after the runs on 2026-12-01. Two attempts, both on the 124-pair development slice and both kept: results/baseline-a1 (the BOS-free setting above) and results/baseline-a2-bos (a diagnostic added after a1). Receipts are in each folder's receipts/; per-sentence scores are in private/runs/. No unigram lookups missed in either attempt (0 of 2,242 and 0 of 2,490 scored tokens). Scoring took 12 to 16 seconds per model. r is the mean over seeds 0 to 4 (range in brackets).

| Attempt and size | log prob r | SLOR r | MORCELA r | beta = 1 r | gamma = 0 r | beta | gamma |
|---|---|---|---|---|---|---|---|
| a1 BOS-free, 14M | -0.087 (-0.227 to -0.026) | 0.427 | 0.417 | 0.419 | 0.426 | 0.718 | 1.19 |
| a1 BOS-free, 70M | 0.099 | 0.465 | 0.476 | 0.471 | 0.471 | 0.671 | 3.94 |
| a2 BOS prepended, 14M | 0.078 | 0.390 | 0.439 | 0.436 | 0.387 | 0.729 | 16.14 |
| a2 BOS prepended, 70M | 0.150 | 0.509 | 0.564 | 0.554 | 0.511 | 0.687 | 10.73 |
| Reported, 14M | about 0.15 | about 0.31 | 0.375 | about 0.375 | about SLOR | 0.892 | 8.211 |
| Reported, 70M | about 0.19 | about 0.37 | 0.457 | about 0.457 | about SLOR | 0.896 | 9.026 |

Verdict for a1 (the setting stated in the Section 3.2 footnote): discrepancy. Item 1 fails: at 14M MORCELA (0.417) is below SLOR (0.427), and at 70M the gap is +0.011 against about +0.09 reported. gamma comes out at 1.19 and 3.94 against 8.2 and 9.0. Under the decision rule this stopped the design.

Explanation tested: the released README tells users to set --use_bos_token for Pythia, which contradicts the footnote (open question 2 in READ_COVERAGE.json). Attempt a2 prepends <|endoftext|> and scores every sentence token. Item 1 then passes at both sizes (MORCELA > SLOR > log prob). Item 4 passes: beta = 1 sits within 0.010 of MORCELA, and gamma = 0 within 0.003 of SLOR. Items 2 and 3 fail on magnitude. r runs high on this slice: SLOR is 0.509 against about 0.37 at 70M (+0.14), and MORCELA is 0.564 against 0.457 (+0.107). beta is lower (0.729 and 0.687 against 0.89 and 0.90), and gamma at 14M is 16.1 against 8.2. gamma at 70M (10.7 against 9.0) is inside tolerance.

Decision before the seal: the sealed run uses the a2 setting (BOS prepended) as primary, because it is the only setting that shows the paper's ordering and ablation pattern here. The a1 setting runs beside it on the cohort as a secondary measure. The magnitude gaps are recorded, not explained: the slice holds 17 of 97 examples, so slice composition alone can move r and beta, and the full cohort will show whether the gaps persist. This is a partial reproduction (ordering and ablation pattern yes, magnitudes no), not a match.
