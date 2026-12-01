# Claims

Every sentence and number that may appear on the site or in the email. The machine-readable copy is claims.json; IDs match. Labels follow the package evidence labels. Primary setting: Pythia 410M, `<|endoftext|>` prepended, seed 0, 601 evaluation pairs from 80 examples.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | At Pythia 410M with the end-of-text token prepended, MORCELA ordered 535 of 601 minimal pairs correctly (0.890) and SLOR 518 of 601 (0.862). | separately implemented local validation | results/extension/pythia-410m-bos.json, pair_fold_runs[0]; results/extension-validation.json, recomputed |
| C2 | The difference is +0.028, with a 95% cluster-bootstrap interval of 0.012 to 0.047; 18 of the 19 discordant pairs went to MORCELA. | separately implemented local validation | results/extension/endpoint.json (acc_diff, acc_diff_ci95, discordant_pairs); 18 and 1 follow from 535 minus 518 = 17 with 19 discordant |
| C3 | Pooled out-of-fold r rose by 0.169 over SLOR (95% interval 0.112 to 0.235). | separately implemented local validation | results/extension/endpoint.json (r_gain, r_gain_ci95); the validator got 0.169 (0.110 to 0.236) |
| C4 | The sealed prediction was that MORCELA's pooled r would beat SLOR's while its within-pair accuracy stayed within 0.04 of SLOR's at Pythia 410M. | locally frozen | PROTOCOL.md, Hypothesis; results/freeze.json |
| C5 | The interval passes the 0.04 margin, so the sealed rule returns "refuted: MORCELA orders pairs better than SLOR" at 5 of 5 seeds. | separately implemented local validation | results/extension/endpoint.json (decision_by_seed); validator by_seed labels |
| C6 | The interval half-width is 0.017, inside the 0.02 precision floor. | separately implemented local validation | half of 0.047 minus 0.012; floor in PROTOCOL.md, Evaluation cohort |
| C7 | Raw log probability ordered 530 of 601 pairs in the same setting, more than SLOR. | separately implemented local validation | pythia-410m-bos.json acc_logprob; validator logprob_correct |
| C8 | None of the pairs with equal length and equal unigram mass was discordant, in all 8 runs at seed 0; such pairs are 151 of 601 with the end-of-text token prepended and 164 of 601 under BOS-free scoring. | clean rerun | endpoint.json mechanism_check (0 discordant in each of the 8 runs); validator pairs_same_l_and_u, 151 in each of the 4 runs with the token prepended and 164 in each of the 4 BOS-free runs; rerun.json matched |
| C9 | At 410M with the token prepended, 16 of the 19 discordant pairs have sentences of unequal length. | clean rerun | discordant share 0.0457 of the 350 unequal-length pairs = 16; 0.0120 of the 251 equal-length pairs = 3 |
| C10 | Under the paper's BOS-free scoring, the 410M difference is +0.012 (95% interval -0.005 to 0.034), and the same rule returns "supported" at 5 of 5 seeds. | separately implemented local validation | pythia-410m-nobos.json pair_fold_runs[0]; validator by_seed labels for pythia-410m-nobos |
| C11 | BOS-free scoring lands close to the paper's Table 2: at 14M, MORCELA r 0.372 against 0.375 reported, beta 0.891 against 0.892, gamma 9.33 against 8.211. | clean rerun | pythia-14m-deduped-nobos.json (r_sentence_folds, params_full_data); reported values from arXiv 2411.02528v3, Table 2, page 13, as copied in BASELINE_FIDELITY.md |
| C12 | The primary setting was chosen on a 124-pair development slice, where BOS-free scoring put MORCELA (0.417) below SLOR (0.427) at 14M. | actual local execution | results/baseline-a1/summary.json; BASELINE_FIDELITY.md, Verdict |
| C13 | Under the paper's own protocol at 410M with the token prepended, mean r is 0.329 for log probability, 0.448 for SLOR and 0.616 for MORCELA. | clean rerun | pythia-410m-bos.json r_sentence_folds (not recomputed by the validator; rerun within 0.002) |
| C14 | A separately written validator passed 434 of 434 checks and rejected 8 of 8 planted corruptions. | separately implemented local validation | results/extension-validation.json |
| C15 | A clean rerun compared 40,000 values and found 0 differences. | clean rerun | results/rerun.json (values_compared, differences, matched) |
| C16 | One cohort pair has identical good and bad text, so every function ties on it and it counts as not ordered. | separately implemented local validation | results/extension-validation.json, pairs_with_identical_texts |
| C17 | Pythia 1B and larger, the OPT models, the authors' released scripts and a literature search for prior work were not run. | unrun | PROTOCOL.md, Unrun |

Limits that travel with these claims: C1 to C5 hold for the primary setting only, and C10 gives the opposite label under the paper's footnote setting, so any sentence quoting C5 must sit beside C10 and C12. C11 compares fits on the 1,202 cohort sentences with the paper's fits on all 1,450.
