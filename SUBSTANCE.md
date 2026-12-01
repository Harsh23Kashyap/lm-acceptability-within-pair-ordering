# Substance

## What an expert learns

MORCELA's gain over SLOR shows up inside minimal pairs too: at Pythia 410M with the end-of-text token prepended it orders more of them (535 against 518 of 601, +0.028, interval 0.012 to 0.047), entirely through pairs whose sentences differ in length or unigram mass, though under the paper's BOS-free scoring the within-pair gain (+0.012, interval -0.005 to 0.034) stays inside the 0.04 margin.

## Strongest objection

The label flips with the scoring setting. The primary setting (token prepended) was chosen on a 124-pair development slice where BOS-free scoring failed the paper's ordering at 14M, yet on the 601-pair cohort the BOS-free setting reproduces the paper's Table 2 more closely (14M beta 0.891 against 0.892, gamma 9.33 against 8.211), and under it the sealed rule returns "supported". The "refuted" label also rests on an interval end 0.007 past a 0.04 margin this study set itself. A fair reading is that MORCELA's within-pair advantage is small, setting-dependent and confined to pairs of unequal length or unigram mass.

## Auditor verdict

Accept (2026-12-01, final audit). It is not thin: a sealed within-pair prediction failed on 601 held-out pairs under the primary setting, the BOS-free result and the slice-chosen setting are reported beside it, and the numbers survive a separate validator (434 of 434 checks) and a clean rerun (0 of 40,000 values differ). The re-check after fixes found 17 of 17 claims matching their evidence: claim C8 now gives both counts of pairs with equal length and unigram mass (151 of 601 with the token prepended, 164 of 601 BOS-free), so the earlier condition is cleared. AUDIT.md has the details.
