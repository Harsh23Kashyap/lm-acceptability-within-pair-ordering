# Ideas

## Candidates

1. Within-pair against between-pair split of MORCELA's gain (chosen). Score both sentences of each minimal pair, then compare how often MORCELA and SLOR order the pair the way the mean human ratings do, beside the pooled r the paper reports. Cost: the same forward passes as the reproduction, plus counting.
2. Pair-grouped folds and seeded spread. The released code shuffles sentences into 5 folds with no seed, so the two sentences of a pair can land on opposite sides of a split. Refit with folds grouped by pair under 5 seeds and report how far r moves. Cheap, but it checks the paper's numbers rather than adding a finding, so it runs as a secondary measure.
3. First-token handling and gamma. Pythia is scored with the first token dropped. Prepending the end-of-text token and scoring the first token would show whether part of gamma absorbs the missing first-token term. The prior is weak: OPT is scored with a BOS token and still has gamma from 12.8 to 14.3 (Table 2).
4. Concentration of the gain across Linguistic Inquiry examples. The 725 pairs come from 97 source examples with several lexical variants each. A per-example breakdown would show whether a few constructions carry the MORCELA gain. With 80 examples in the cohort, many with fewer than 10 pairs, per-example estimates would be noisy.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Leong and Linzen (2023), "Language Models Can Learn Exceptions to Syntactic Rules", cited in Section 6 of arXiv 2411.02528v3. It correlates within-pair differences in LM probability with within-pair differences in human judgments. As described in the paper we read, it does not compare SLOR and MORCELA. Also met: Sprouse et al. (2018), The Linguistic Review 35(3), which compares gradience and pair-based metrics for older models. Candidate 1 may already exist in work not checked here.

## Chosen hypothesis

Mechanism: within a minimal pair, MORCELA and SLOR differ only by (1 - beta) times the difference in u/l and gamma times the difference in 1/l between the two sentences. Both are zero when the two sentences have equal length and unigram mass, and small when the pair differs by a word or two.

Hypothesis: on the evaluation cohort at Pythia 410M, MORCELA raises pooled out-of-fold r over SLOR (95% interval above 0), while its within-pair accuracy differs from SLOR's by no more than the pre-set equivalence margin (95% interval inside plus or minus the margin).

Outcomes that can be told apart:

- Supported: pooled r gain interval above 0 and within-pair difference interval inside the margin.
- Refuted, better: within-pair difference interval above 0 and not inside the margin, so MORCELA also orders pairs better.
- Refuted, worse: interval below 0 and not inside the margin, so MORCELA trades pair ordering for pooled fit.
- Inconclusive: the pooled gain interval reaches 0, or the within-pair interval crosses a margin edge.

Mechanism check: pairs whose two sentences have equal length and equal unigram mass must show 0 disagreements between MORCELA and SLOR, and disagreements must be more frequent in pairs whose lengths differ than in pairs of equal length.
