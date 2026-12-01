# Gap

Paper: Tjuatja, Neubig, Linzen and Hao, "What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length", NAACL 2025, arXiv 2411.02528v3. Read at express depth (8 of 14 pages in full, 6 skimmed; coverage in READ_COVERAGE.json).

## Demonstrated

- Data: 1,450 sentences (725 minimal pairs) from Sprouse, Schütze and Almeida (2013), with Likert ratings from US English speakers, z-scored per annotator (Section 3.3).
- MORCELA adds two learned parameters to SLOR: beta on the unigram term and an additive gamma before division by length. It correlates better with human ratings than SLOR at all 9 Pythia and all 7 OPT sizes (Figure 2). The largest gains are +0.17 r over SLOR at Pythia 6.9B and 12B (Section 4.1). At the 4 smallest Pythia sizes MORCELA r is 0.375, 0.457, 0.569 and 0.613 (Table 2), against SLOR at about 0.31, 0.37, 0.44 and 0.47 (Figure 2, read by eye).
- Every fitted beta is below 1 and every gamma is above 0. beta falls and gamma rises as models grow (Table 2, Figure 4).
- In the ablation (Figure 3), MORCELA with beta = 1 nearly matches full MORCELA at small sizes, and MORCELA with gamma = 0 tracks SLOR, so gamma carries most of the gain there.
- Assumptions behind these numbers: one Pearson r over all sentences pooled across pairs; one fit per model; 5-fold cross-validation over sentences with an unseeded shuffle (from reading the released code); Pythia scored without a BOS token and with the first token dropped (Section 3.2 footnote).

## Reproducible here

- Pythia 14M deduped, 70M, 160M and 410M (4 of 9 sizes) run on this CPU: forward passes over 1,450 short sentences, then small regressions. Data and the Pile unigram table ship with the code.
- Not reproducible here: Pythia 1B and above (the headline +0.17 r sizes), all OPT results (the OPT unigram estimate needs OPT-30B generations), and the 0.860 inter-group upper bound (the CSV holds per-sentence means, not per-participant ratings).
- The released code has no license, so it stays private and the method is reimplemented from the equations.

## Weakness

- The paper scores a linking function by one pooled r over sentences from all 725 pairs. That number mixes two abilities: ranking sentences from different constructions against each other, and ordering the two sentences inside one minimal pair. The paper does not report which of the two MORCELA improves.
- The algebra suggests an answer. MORCELA equals SLOR plus (1 - beta) u/l plus gamma/l. Inside a pair, those extra terms act only through the length and unigram differences between the two sentences. For a pair with equal length and equal unigram mass they cancel, and MORCELA and SLOR must order the pair the same way. So MORCELA could raise pooled r while leaving within-pair ordering almost unchanged.
- Smaller issues: the cross-validation shuffle is unseeded, so seed-to-seed spread is unknown; sentence-level folds can put the two sentences of a pair on opposite sides of a split; there is one English dataset with n = 1,450 (Section 8).

## Prior work

- The paper's own Discussion (Section 6, page 7, skimmed; read from the LaTeX source) covers targeted syntactic evaluation with minimal pairs (BLiMP, SyntaxGym). It notes that forced-choice setups drop information about differences within and across pairs, and that minimal pairs control length and frequency at construction. It cites Leong and Linzen (2023), "Language Models Can Learn Exceptions to Syntactic Rules", which correlates within-pair LM differences with within-pair human differences. The paper does not split MORCELA's gain into within-pair and between-pair parts.
- Sprouse, Yankama, Indurkhya, Fong and Berwick (2018), "Colorless Green Ideas Do Sleep Furiously: Gradient Acceptability and the Nature of the Grammar", The Linguistic Review 35(3), cited by the paper, compares a gradience metric with categorical and experimental-logic metrics for n-gram and RNN models and reports trade-offs between them. Known here only from its abstract in the paper's bibliography file.
- No literature search was run (quick depth), so later work that does this split for MORCELA may exist and was not checked.

## Outcomes

- Useful: on the 601-pair evaluation cohort, a split of the MORCELA over SLOR gain into a within-pair part and a pooled part at 4 Pythia sizes, with intervals that resolve the within-pair part to the pre-set margin.
- Tie (the hypothesis): the within-pair accuracy difference sits inside the equivalence margin while the pooled r gain replicates. MORCELA then acts as a between-item calibration, and minimal-pair benchmarks would not register its gain.
- Clear alternative: MORCELA orders pairs better (or worse) than SLOR by more than the margin.
- Failure: the pooled r gain does not replicate on the cohort, or the interval crosses a margin edge. Both are reported as inconclusive, never as support.
