"""Linking functions from LM sentence log probabilities to acceptability ratings.

Reimplemented from the equations in Tjuatja, Neubig, Linzen and Hao, "What Goes Into a LM
Acceptability Judgment?" (NAACL 2025, arXiv 2411.02528v3). No released code is used here.

Per sentence: p = summed token log probability, u = summed unigram log probability, l = scored tokens.
SLOR scores (p - u) / l. MORCELA scores (p - beta * u + gamma) / l and is fit as the regression
rating ~ a * p/l + b * u/l + c * 1/l + d, so beta = -b / a and gamma = c / a.
"""
import csv
import hashlib

import numpy as np

FUNCTIONS = ("logprob", "slor", "morcela", "morcela_beta1", "morcela_gamma0")


def load_pairs(csv_path):
    pairs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pairs.append({
                "good_id": row["Good ID"], "bad_id": row["Bad ID"],
                "good": row["Good Sentence"], "bad": row["Bad Sentence"],
                "good_ls": float(row["Good Sentence LS"]), "bad_ls": float(row["Bad Sentence LS"]),
            })
    return pairs


def is_dev(cluster, modulus=5):
    """Development slice rule, fixed before any scoring: sha256 of the Linguistic Inquiry example ID is 0 mod 5."""
    return int(hashlib.sha256(cluster.encode("utf-8")).hexdigest(), 16) % modulus == 0


def split(pairs):
    """Whole examples go to one side, so no evaluation construction is seen during development."""
    dev = [q for q in pairs if is_dev(cluster_of(q["good_id"]))]
    cohort = [q for q in pairs if not is_dev(cluster_of(q["good_id"]))]
    return dev, cohort


def cluster_of(pair_id):
    """Linguistic Inquiry example a pair belongs to: the ID without its judgment and variant fields."""
    return ".".join(pair_id.split(".")[:-2])


def design(fn, p, u, l):
    p, u, l = (np.asarray(x, dtype=float) for x in (p, u, l))
    if fn == "logprob":
        cols = [p]
    elif fn == "slor":
        cols = [(p - u) / l]
    elif fn == "morcela":
        cols = [p / l, u / l, 1.0 / l]
    elif fn == "morcela_beta1":
        cols = [(p - u) / l, 1.0 / l]
    elif fn == "morcela_gamma0":
        cols = [p / l, u / l]
    else:
        raise ValueError(f"unknown linking function {fn}")
    return np.column_stack(cols + [np.ones_like(p)])


def fit(fn, p, u, l, y):
    coef, *_ = np.linalg.lstsq(design(fn, p, u, l), np.asarray(y, dtype=float), rcond=None)
    return coef


def predict(fn, coef, p, u, l):
    return design(fn, p, u, l) @ coef


def params(fn, coef):
    a = coef[0]
    if fn == "morcela":
        return {"beta": float(-coef[1] / a), "gamma": float(coef[2] / a)}
    if fn == "morcela_beta1":
        return {"beta": 1.0, "gamma": float(coef[1] / a)}
    if fn == "morcela_gamma0":
        return {"beta": float(-coef[1] / a), "gamma": 0.0}
    return {}


def pearson(x, y):
    return float(np.corrcoef(np.asarray(x, dtype=float), np.asarray(y, dtype=float))[0, 1])


def folds(n_units, k, seed):
    order = np.random.default_rng(seed).permutation(n_units)
    return [order[i::k] for i in range(k)]


def cv_predict(fn, p, u, l, y, unit_of_row, k=5, seed=0):
    """Out-of-fold predictions and the mean test-fold r. Rows sharing a unit stay in one fold."""
    p, u, l, y = (np.asarray(x, dtype=float) for x in (p, u, l, y))
    unit_of_row = np.asarray(unit_of_row)
    units = np.unique(unit_of_row)
    pred = np.empty(len(y))
    fold_r = []
    for test_units in folds(len(units), k, seed):
        test = np.isin(unit_of_row, units[test_units])
        coef = fit(fn, p[~test], u[~test], l[~test], y[~test])
        pred[test] = predict(fn, coef, p[test], u[test], l[test])
        fold_r.append(pearson(pred[test], y[test]))
    return pred, float(np.mean(fold_r))


def within_pair_correct(pred_good, pred_bad, y_good, y_bad):
    """Per pair: does the function order the two sentences as the mean human ratings do? Human ties are dropped."""
    pred_good, pred_bad, y_good, y_bad = (np.asarray(x, dtype=float) for x in (pred_good, pred_bad, y_good, y_bad))
    keep = y_good != y_bad
    return keep, np.sign(pred_good - pred_bad)[keep] == np.sign(y_good - y_bad)[keep]


def cluster_bootstrap_mean(values, clusters, n_boot=2000, seed=0):
    """Percentile 95% interval for the mean of per-pair values, resampling Linguistic Inquiry examples."""
    values = np.asarray(values, dtype=float)
    clusters = np.asarray(clusters)
    names = np.unique(clusters)
    members = [np.flatnonzero(clusters == c) for c in names]
    rng = np.random.default_rng(seed)
    means = np.empty(n_boot)
    for b in range(n_boot):
        pick = rng.integers(0, len(names), len(names))
        idx = np.concatenate([members[i] for i in pick])
        means[b] = values[idx].mean()
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(values.mean()), float(lo), float(hi)


def stack(pairs, feats):
    """Rows: good then bad sentence of each pair. feats maps sentence ID to {p, u, l}."""
    rows = []
    for i, q in enumerate(pairs):
        for side in ("good", "bad"):
            f = feats[q[f"{side}_id"]]
            rows.append((f["p"], f["u"], f["l"], q[f"{side}_ls"], i))
    arr = np.array(rows, dtype=float)
    return arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4].astype(int)
