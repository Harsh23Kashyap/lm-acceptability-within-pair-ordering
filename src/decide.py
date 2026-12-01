"""Pre-registered decision rule for the primary endpoint (PROTOCOL.md, Analysis plan)."""

# Equivalence margin for the within-pair accuracy difference, as a share of pairs. Fixed before the seal.
MARGIN = 0.04


def decide(acc_ci, r_gain_ci, margin=MARGIN):
    """acc_ci: 95% interval of MORCELA minus SLOR within-pair accuracy. r_gain_ci: 95% interval of the pooled r gain."""
    lo, hi = acc_ci
    if r_gain_ci[0] <= 0:
        return "inconclusive: the pooled r gain of MORCELA over SLOR did not replicate"
    if -margin <= lo and hi <= margin:
        return "supported: within-pair tie inside the margin, with a pooled r gain"
    if lo > 0:
        return "refuted: MORCELA orders pairs better than SLOR"
    if hi < 0:
        return "refuted: MORCELA orders pairs worse than SLOR"
    return "inconclusive: the interval crosses the margin"
