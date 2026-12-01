"""Aggregate statistics shared by the baseline and extension runners. Inputs are per-sentence p, u and l."""
import numpy as np

from linking import (FUNCTIONS, cluster_bootstrap_mean, cluster_of, cv_predict, fit, params, pearson, stack,
                     within_pair_correct)


def pooled_r_gain(pred_a, pred_b, y, pair_idx, pair_clusters, n_boot=2000, seed=0):
    """Pooled out-of-fold r of a minus b, with a 95% interval from resampling Linguistic Inquiry examples."""
    names = np.unique(pair_clusters)
    rows_of = {c: np.flatnonzero(np.isin(pair_idx, np.flatnonzero(pair_clusters == c))) for c in names}
    est = pearson(pred_a, y) - pearson(pred_b, y)
    rng = np.random.default_rng(seed)
    gains = np.empty(n_boot)
    for b in range(n_boot):
        idx = np.concatenate([rows_of[names[i]] for i in rng.integers(0, len(names), len(names))])
        gains[b] = pearson(pred_a[idx], y[idx]) - pearson(pred_b[idx], y[idx])
    lo, hi = np.percentile(gains, [2.5, 97.5])
    return float(est), float(lo), float(hi)


def analyse(pairs, feats, seeds, k=5, n_boot=2000):
    p, u, l, y, pair_idx = stack(pairs, feats)
    sentence_idx = np.arange(len(y))
    clusters = np.array([cluster_of(q["good_id"]) for q in pairs])
    out = {"pairs": len(pairs), "sentences": int(len(y)), "clusters": int(len(np.unique(clusters))),
           "seeds": list(seeds), "folds": k}

    # The paper's protocol: 5-fold cross-validation over sentences, r averaged over test folds.
    out["r_sentence_folds"] = {}
    for fn in FUNCTIONS:
        rs = [cv_predict(fn, p, u, l, y, sentence_idx, k, s)[1] for s in seeds]
        out["r_sentence_folds"][fn] = {"mean": float(np.mean(rs)), "min": float(np.min(rs)), "max": float(np.max(rs))}
    out["r_full_data_fixed"] = {"logprob": pearson(p, y), "slor": pearson((p - u) / l, y)}
    out["params_full_data"] = {fn: params(fn, fit(fn, p, u, l, y)) for fn in ("morcela", "morcela_beta1", "morcela_gamma0")}

    # Extension measures: folds grouped by pair, so both sentences of a pair are always held out together.
    good, bad = np.arange(0, len(y), 2), np.arange(1, len(y), 2)
    per_seed = []
    for s in seeds:
        pred = {fn: cv_predict(fn, p, u, l, y, pair_idx, k, s) for fn in FUNCTIONS}
        keep, corr_m = within_pair_correct(pred["morcela"][0][good], pred["morcela"][0][bad], y[good], y[bad])
        _, corr_s = within_pair_correct(pred["slor"][0][good], pred["slor"][0][bad], y[good], y[bad])
        _, corr_lp = within_pair_correct(pred["logprob"][0][good], pred["logprob"][0][bad], y[good], y[bad])
        r_gain = pooled_r_gain(pred["morcela"][0], pred["slor"][0], y, pair_idx, clusters, n_boot, seed=s)
        diff = corr_m.astype(float) - corr_s.astype(float)
        est, lo, hi = cluster_bootstrap_mean(diff, clusters[keep], n_boot, seed=s)
        dl = (l[good] - l[bad])[keep]
        du = (u[good] - u[bad])[keep]
        disc = corr_m != corr_s
        same = (dl == 0) & (np.abs(du) < 1e-9)
        per_seed.append({
            "seed": s, "pairs_kept": int(keep.sum()),
            "acc_morcela": float(corr_m.mean()), "acc_slor": float(corr_s.mean()), "acc_logprob": float(corr_lp.mean()),
            "acc_diff_morcela_minus_slor": est, "acc_diff_ci95": [lo, hi],
            "discordant_pairs": int(disc.sum()), "discordant_share": float(disc.mean()),
            "discordant_share_dl0": float(disc[dl == 0].mean()) if (dl == 0).any() else None,
            "discordant_share_dl_nonzero": float(disc[dl != 0].mean()) if (dl != 0).any() else None,
            "pairs_dl0": int((dl == 0).sum()), "pairs_same_l_and_u": int(same.sum()),
            "discordant_same_l_and_u": int(disc[same].sum()),
            "r_pair_folds": {fn: pred[fn][1] for fn in FUNCTIONS},
            "r_pooled_oof": {fn: pearson(pred[fn][0], y) for fn in FUNCTIONS},
            "r_gain_morcela_minus_slor": r_gain[0], "r_gain_ci95": [r_gain[1], r_gain[2]],
        })
    out["pair_fold_runs"] = per_seed
    return out
