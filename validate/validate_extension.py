"""Separate validator for the sealed extension run in results/extension/.

Recomputes counts, fits, correlations and the primary endpoint from the per-sentence features
(private/runs/extension/), the ratings CSV and PROTOCOL.md. It imports no module from src/ or scripts/.
Fold assignment and bootstrap draws are this file's own, so fold-dependent numbers are compared within
the tolerances in TOL; fold-free numbers must match exactly.

Run: environment/.venv/bin/python validate/validate_extension.py [--out results/extension-validation.json]
"""
import ast
import copy
import csv
import gzip
import hashlib
import json
import os
import re
import sys

import numpy as np


def local_model_path(recorded):
    """Receipts keep the absolute checkpoint path from the machine that ran them. Elsewhere, look for the same
    cache/models/... path under this workspace (the package folder's grandparent), as environment/README.md downloads it."""
    if os.path.exists(recorded):
        return recorded
    i = recorded.replace(os.sep, "/").find("/cache/models/")
    if i < 0:
        return recorded
    workspace = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(workspace, recorded.replace(os.sep, "/")[i + 1:])

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN_DIR = "results/extension"
FEAT_DIR = "private/runs/extension"
CSV_PATH = "private/data/linguistic_inquiry_data.csv"
MODELS = ("pythia-14m-deduped", "pythia-70m", "pythia-160m", "pythia-410m")
VARIANTS = ("bos", "nobos")
PRIMARY = "pythia-410m-bos"
SEEDS = (0, 1, 2, 3, 4)
MARGIN = 0.04
FLOOR = 10
BOOT = 2000
# Fold-dependent values: my folds differ from the producer's, so these get a tolerance.
# Set after the second trial run, whose largest deviations were 4 pairs and 0.0128 in r.
TOL = {"acc_pairs": 5, "r": 0.015, "ci_edge": 0.01}
FUNCS = ("logprob", "slor", "morcela", "morcela_beta1", "morcela_gamma0")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def protocol_pins():
    text = open(os.path.join(PKG, "PROTOCOL.md"), encoding="utf-8").read()
    csv_sha = re.search(r"linguistic_inquiry_data\.csv.*?sha256 ([0-9a-f]{64})", text, re.S).group(1)
    uni_sha = re.search(r"pile_unigram_logprobs\.json.*?sha256 ([0-9a-f]{64})", text, re.S).group(1)
    revs = {"pythia-14m-deduped": re.search(r"14M deduped at revision ([0-9a-f]{40})", text).group(1),
            "pythia-70m": re.search(r"70M at ([0-9a-f]{40})", text).group(1),
            "pythia-160m": re.search(r"160M at ([0-9a-f]{40})", text).group(1),
            "pythia-410m": re.search(r"410M at ([0-9a-f]{40})", text).group(1)}
    return csv_sha, uni_sha, revs


def load():
    d = {"csv_sha": sha256(os.path.join(PKG, CSV_PATH))}
    with open(os.path.join(PKG, CSV_PATH), encoding="utf-8", newline="") as f:
        d["pairs"] = [{"good_id": r["Good ID"], "bad_id": r["Bad ID"], "good": r["Good Sentence"], "bad": r["Bad Sentence"],
                       "good_r": float(r["Good Sentence LS"]), "bad_r": float(r["Bad Sentence LS"])} for r in csv.DictReader(f)]
    sent_path = os.path.join(PKG, FEAT_DIR, "sentences.jsonl")
    d["sentences_sha"] = sha256(sent_path)
    d["sentences"] = [json.loads(x) for x in open(sent_path, encoding="utf-8") if x.strip()]
    d["features"], d["runs"], d["receipts"] = {}, {}, {}
    for m in MODELS:
        for v in VARIANTS:
            tag = f"{m}-{v}"
            d["features"][tag] = [json.loads(x) for x in open(os.path.join(PKG, FEAT_DIR, f"{tag}.jsonl"), encoding="utf-8") if x.strip()]
            d["runs"][tag] = json.load(open(os.path.join(PKG, RUN_DIR, f"{tag}.json"), encoding="utf-8"))
            with gzip.open(os.path.join(PKG, RUN_DIR, "receipts", f"{tag}.json.gz"), "rt", encoding="utf-8") as f:
                d["receipts"][tag] = json.load(f)
    d["endpoint"] = json.load(open(os.path.join(PKG, RUN_DIR, "endpoint.json"), encoding="utf-8"))
    return d


_MODEL_SHA = {}


def model_sha(path):
    # Receipts hold the absolute path of the machine that ran the job. Look first for the same
    # <model>@<revision>/model.safetensors under PRT_MODELS or the batch layout's ../../cache/models/EleutherAI.
    models_dir = os.environ.get("PRT_MODELS") or os.path.join(PKG, "..", "..", "cache", "models", "EleutherAI")
    local = os.path.join(models_dir, *path.replace("\\", "/").split("/")[-2:])
    real = os.path.realpath(local if os.path.exists(local) else path)
    if real not in _MODEL_SHA:
        _MODEL_SHA[real] = sha256(real) if os.path.exists(real) else None
    return _MODEL_SHA[real]


def example_id(sentence_id):
    return ".".join(sentence_id.split(".")[:-2])


def in_dev(ex):
    return int(hashlib.sha256(ex.encode("utf-8")).hexdigest(), 16) % 5 == 0


def design(feats, func):
    p, u, l = feats[:, 0], feats[:, 1], feats[:, 2]
    cols = {"logprob": [p], "slor": [(p - u) / l], "morcela": [p / l, u / l, 1 / l],
            "morcela_beta1": [(p - u) / l, 1 / l], "morcela_gamma0": [p / l, u / l]}[func]
    return np.column_stack([np.ones_like(p)] + cols)


def fit(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def pearson(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def pooled_r_from_stats(s):
    """s rows: count, sum x, sum y, sum xx, sum yy, sum xy (one column per bootstrap draw)."""
    n, sx, sy, sxx, syy, sxy = s
    cov = sxy - sx * sy / n
    return cov / np.sqrt((sxx - sx * sx / n) * (syy - sy * sy / n))


def analyse(feats, y, pair_cluster, n_pairs, seed):
    """feats rows ordered good, bad per pair. Returns OOF decisions and r with this file's own folds."""
    rng = np.random.default_rng(1000 + seed)
    fold_of_pair = np.empty(n_pairs, dtype=int)
    fold_of_pair[rng.permutation(n_pairs)] = np.arange(n_pairs) % 5
    fold = np.repeat(fold_of_pair, 2)
    oof = {f: np.empty(len(y)) for f in FUNCS}
    slopes_positive = True
    for f in FUNCS:
        X = design(feats, f)
        for k in range(5):
            tr, te = fold != k, fold == k
            c = fit(X[tr], y[tr])
            slopes_positive &= bool(c[1] > 0)
            oof[f][te] = X[te] @ c
    human = np.sign(y[0::2] - y[1::2])
    # A predicted tie orders nothing, so it counts as not correct (one cohort pair has identical texts).
    correct = {f: np.sign(oof[f][0::2] - oof[f][1::2]) == human for f in FUNCS}
    return oof, correct, slopes_positive


def cluster_boot(correct_m, correct_s, oof_m, oof_s, y, pair_cluster, seed):
    clusters = np.unique(pair_cluster)
    idx = {c: i for i, c in enumerate(clusters)}
    pc = np.array([idx[c] for c in pair_cluster])
    sc = np.repeat(pc, 2)
    k = len(clusters)
    diff = np.bincount(pc, correct_m.astype(float) - correct_s.astype(float), k)
    npairs = np.bincount(pc, minlength=k).astype(float)

    def stats(x):
        return np.stack([np.bincount(sc, minlength=k).astype(float), np.bincount(sc, x, k), np.bincount(sc, y, k),
                         np.bincount(sc, x * x, k), np.bincount(sc, y * y, k), np.bincount(sc, x * y, k)])
    sm, ss = stats(oof_m), stats(oof_s)
    rng = np.random.default_rng(5000 + seed)
    draws = rng.integers(0, k, size=(BOOT, k))
    counts = np.stack([np.bincount(row, minlength=k) for row in draws]).astype(float)
    acc = (counts @ diff) / (counts @ npairs)
    rg = pooled_r_from_stats(sm @ counts.T) - pooled_r_from_stats(ss @ counts.T)
    return [float(np.quantile(acc, 0.025)), float(np.quantile(acc, 0.975))], [float(np.quantile(rg, 0.025)), float(np.quantile(rg, 0.975))]


def decide(acc_ci, r_ci):
    inside = acc_ci[0] >= -MARGIN and acc_ci[1] <= MARGIN
    if r_ci[0] > 0 and inside:
        return "supported"
    if acc_ci[0] > 0 and not inside:
        return "refuted: better"
    if acc_ci[1] < 0 and not inside:
        return "refuted: worse"
    return "inconclusive"


def label_matches(mine, reported):
    if mine == "refuted: better":
        return reported.startswith("refuted") and "better" in reported
    if mine == "refuted: worse":
        return reported.startswith("refuted") and "worse" in reported
    return reported.startswith(mine)


def validate(d, tags, pins, full=True):
    checks = []
    recomputed = {}

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        return ok

    csv_sha, uni_sha, revs = pins
    check("ratings CSV sha256 equals PROTOCOL.md", d["csv_sha"] == csv_sha, d["csv_sha"])
    pairs = d["pairs"]
    check("CSV has 725 pairs", len(pairs) == 725, str(len(pairs)))
    cohort = [q for q in pairs if not in_dev(example_id(q["good_id"]))]
    dev = [q for q in pairs if in_dev(example_id(q["good_id"]))]
    n_ex = len({example_id(q["good_id"]) for q in cohort})
    n_dev_ex = len({example_id(q["good_id"]) for q in dev})
    check("split by sha256 of example ID mod 5: 601 cohort pairs from 80 examples, 124 slice pairs from 17",
          (len(cohort), n_ex, len(dev), n_dev_ex) == (601, 80, 124, 17), f"{len(cohort)}/{n_ex} cohort, {len(dev)}/{n_dev_ex} slice")
    want_ids = [x for q in cohort for x in (q["good_id"], q["bad_id"])]
    want_text = {q[f"{s}_id"]: q[s] for q in cohort for s in ("good", "bad")}
    sent_ids = [r["id"] for r in d["sentences"]]
    check("sentences.jsonl holds exactly the cohort, good then bad per pair", sent_ids == want_ids,
          f"{len(sent_ids)} rows, {len(set(sent_ids) - set(want_ids))} outside the cohort, {len(set(want_ids) - set(sent_ids))} missing")
    check("sentence texts equal the CSV", all(want_text.get(r["id"]) == r["text"] for r in d["sentences"]))
    no_ties = all(q["good_r"] != q["bad_r"] for q in cohort)
    check("no tied pair in the cohort", no_ties)
    y = np.array([q[f"{s}_r"] for q in cohort for s in ("good", "bad")])
    pair_cluster = [example_id(q["good_id"]) for q in cohort]
    n_pairs = len(cohort)
    ul_by_variant = {}

    for tag in tags:
        rows = d["features"][tag]
        run = d["runs"][tag]
        rec = d["receipts"][tag]
        model, variant = tag.rsplit("-", 1)
        ids = [r["id"] for r in rows]
        if not check(f"{tag}: feature rows match sentences.jsonl and the cohort, in order", ids == sent_ids == want_ids, f"{len(ids)} rows"):
            continue
        feats = np.array([[r["p"], r["u"], r["l"]] for r in rows], dtype=float)
        check(f"{tag}: p and u negative, l a positive integer", bool((feats[:, 0] < 0).all() and (feats[:, 1] < 0).all()
              and (feats[:, 2] >= 1).all() and all(float(r["l"]).is_integer() for r in rows)))
        out = json.loads(rec["stdout"].strip().splitlines()[-1])
        check(f"{tag}: receipt return code 0, not timed out", rec["returncode"] == 0 and not rec["timed_out"])
        check(f"{tag}: sum of l equals the scorer's scored_tokens", int(feats[:, 2].sum()) == out["scored_tokens"],
              f"{int(feats[:, 2].sum())} vs {out['scored_tokens']}")
        check(f"{tag}: scorer reports 1202 sentences and 0 missing unigram tokens",
              out["sentences"] == 1202 and out["missing_unigram_tokens"] == 0)
        ins = rec["input_sha256"] if isinstance(rec["input_sha256"], dict) else ast.literal_eval(rec["input_sha256"])
        sent_hash = [h for p, h in ins.items() if p.endswith("sentences.jsonl")]
        uni_hash = [h for p, h in ins.items() if p.endswith("pile_unigram_logprobs.json")]
        mpath = [p for p in ins if p.endswith("model.safetensors")]
        check(f"{tag}: receipt hashes of sentences.jsonl and unigrams match the files and PROTOCOL.md",
              sent_hash == [d["sentences_sha"]] and uni_hash == [uni_sha])
        ok_model = len(mpath) == 1 and f"{model}@{revs[model]}" in mpath[0]
        if full and ok_model:
            ok_model = model_sha(local_model_path(mpath[0])) == ins[mpath[0]]
        check(f"{tag}: checkpoint at the PROTOCOL.md revision, file sha256 equals the receipt", ok_model,
              ins[mpath[0]] if mpath else "no model in receipt")
        check(f"{tag}: per-run JSON carries the receipt hashes", run.get("model_sha256") == ins)
        ul_by_variant.setdefault(variant, []).append((tag, feats[:, 1:3]))

        p, u, l = feats[:, 0], feats[:, 1], feats[:, 2]
        human = np.sign(y[0::2] - y[1::2])
        acc_lp = int((np.sign(p[0::2] - p[1::2]) == human).sum())
        slor = (p - u) / l
        acc_sl = int((np.sign(slor[0::2] - slor[1::2]) == human).sum())
        same_text = sum(want_text[q["good_id"]] == want_text[q["bad_id"]] for q in cohort)
        dl0 = l[0::2] == l[1::2]
        same_lu = dl0 & (np.abs(u[0::2] - u[1::2]) < 1e-6)
        r_full = {"logprob": abs(pearson(p, y)), "slor": abs(pearson(slor, y))}
        params = {}
        for f in ("morcela", "morcela_beta1", "morcela_gamma0"):
            c = fit(design(feats, f), y)
            if f == "morcela":
                params[f] = {"beta": -c[2] / c[1], "gamma": c[3] / c[1]}
            elif f == "morcela_beta1":
                params[f] = {"beta": 1.0, "gamma": c[2] / c[1]}
            else:
                params[f] = {"beta": -c[2] / c[1], "gamma": 0.0}
        check(f"{tag}: pairs, sentences, clusters and folds", (run["pairs"], run["sentences"], run["clusters"], run["folds"]) == (601, 1202, 80, 5))
        check(f"{tag}: full-cohort r of log prob and SLOR (fold-free)",
              all(abs(r_full[f] - run["r_full_data_fixed"][f]) < 1e-9 for f in r_full),
              json.dumps({f: round(r_full[f], 6) for f in r_full}))
        check(f"{tag}: full-cohort beta and gamma of the 3 MORCELA fits (fold-free)",
              all(abs(params[f][k] - run["params_full_data"][f][k]) < 1e-6 * max(1, abs(params[f][k])) for f in params for k in ("beta", "gamma")),
              json.dumps({f: {k: round(v, 4) for k, v in params[f].items()} for f in params}))

        per_seed = {}
        for seed in SEEDS:
            rep = next(r for r in run["pair_fold_runs"] if r["seed"] == seed)
            oof, correct, slopes_pos = analyse(feats, y, pair_cluster, n_pairs, seed)
            dis = np.sign(oof["morcela"][0::2] - oof["morcela"][1::2]) != np.sign(oof["slor"][0::2] - oof["slor"][1::2])
            disc, disc_lu = int(dis.sum()), int((dis & same_lu).sum())
            n_m = int(correct["morcela"].sum())
            check(f"{tag} seed {seed}: fitted slope positive in all 25 fold fits", slopes_pos)
            check(f"{tag} seed {seed}: log prob and SLOR within-pair counts (fold-free given positive slopes)",
                  round(rep["acc_logprob"] * 601) == acc_lp and round(rep["acc_slor"] * 601) == acc_sl
                  and int(correct["logprob"].sum()) == acc_lp and int(correct["slor"].sum()) == acc_sl,
                  f"log prob {acc_lp}/601, SLOR {acc_sl}/601")
            check(f"{tag} seed {seed}: pairs of equal length and of equal length and unigram mass",
                  rep["pairs_dl0"] == int(dl0.sum()) and rep["pairs_same_l_and_u"] == int(same_lu.sum()) and rep["pairs_kept"] == 601,
                  f"{int(dl0.sum())} and {int(same_lu.sum())} of 601")
            check(f"{tag} seed {seed}: mechanism, 0 discordant among equal length and unigram mass",
                  disc_lu == 0 and rep["discordant_same_l_and_u"] == 0)
            rep_m = round(rep["acc_morcela"] * 601)
            check(f"{tag} seed {seed}: MORCELA within-pair count within {TOL['acc_pairs']} pairs (own folds)",
                  abs(rep_m - n_m) <= TOL["acc_pairs"], f"recomputed {n_m}, reported {rep_m}")
            check(f"{tag} seed {seed}: discordant count within {TOL['acc_pairs']} pairs (own folds)",
                  abs(rep["discordant_pairs"] - disc) <= TOL["acc_pairs"], f"recomputed {disc}, reported {rep['discordant_pairs']}")
            check(f"{tag} seed {seed}: reported identities (difference, shares, r gain)",
                  abs(rep["acc_diff_morcela_minus_slor"] - (rep["acc_morcela"] - rep["acc_slor"])) < 1e-12
                  and abs(rep["discordant_share"] - rep["discordant_pairs"] / 601) < 1e-12
                  and abs(rep["r_gain_morcela_minus_slor"] - (rep["r_pooled_oof"]["morcela"] - rep["r_pooled_oof"]["slor"])) < 1e-12)
            r_oof = {f: pearson(oof[f], y) for f in FUNCS}
            check(f"{tag} seed {seed}: pooled out-of-fold r within {TOL['r']} (own folds)",
                  all(abs(r_oof[f] - rep["r_pooled_oof"][f]) <= TOL["r"] for f in FUNCS),
                  json.dumps({f: round(r_oof[f] - rep["r_pooled_oof"][f], 4) for f in FUNCS}))
            reported_label = decide(rep["acc_diff_ci95"], rep["r_gain_ci95"])
            per_seed[seed] = {"morcela": n_m, "slor": acc_sl, "logprob": acc_lp, "discordant": disc,
                              "acc_diff": (n_m - acc_sl) / 601, "r_gain": r_oof["morcela"] - r_oof["slor"],
                              "label_from_reported_intervals": reported_label}
            if tag == PRIMARY and (full or seed == 0):
                acc_ci, r_ci = cluster_boot(correct["morcela"], correct["slor"], oof["morcela"], oof["slor"], y, pair_cluster, seed)
                per_seed[seed].update({"acc_diff_ci95": acc_ci, "r_gain_ci95": r_ci, "label_from_own_intervals": decide(acc_ci, r_ci)})
                check(f"{tag} seed {seed}: bootstrap interval edges within {TOL['ci_edge']} (own draws)",
                      all(abs(a - b) <= TOL["ci_edge"] for a, b in zip(acc_ci + r_ci, rep["acc_diff_ci95"] + rep["r_gain_ci95"])),
                      json.dumps({"acc": [round(x, 4) for x in acc_ci], "r_gain": [round(x, 4) for x in r_ci]}))
        recomputed[tag] = {"logprob_correct": acc_lp, "slor_correct": acc_sl, "pairs_dl0": int(dl0.sum()),
                           "pairs_same_l_and_u": int(same_lu.sum()), "pairs_with_identical_texts": int(same_text), "r_full_data_fixed": r_full, "params_full_data": params,
                           "by_seed": per_seed}

    for variant, items in ul_by_variant.items():
        if len(items) > 1:
            check(f"{variant}: u and l identical across the {len(items)} model sizes (shared tokenizer)",
                  all(np.array_equal(items[0][1], it[1]) for it in items[1:]))

    ep = d["endpoint"]
    if PRIMARY in recomputed:
        run = d["runs"][PRIMARY]
        rep0 = next(r for r in run["pair_fold_runs"] if r["seed"] == 0)
        mine0 = recomputed[PRIMARY]["by_seed"][0]
        check("endpoint.json copies the 410M BOS seed 0 record",
              ep["model"] == "pythia-410m" and ep["variant"] == "bos" and ep["pairs"] == 601 and ep["margin"] == MARGIN
              and ep["acc_diff"] == rep0["acc_diff_morcela_minus_slor"] and ep["acc_diff_ci95"] == rep0["acc_diff_ci95"]
              and ep["r_gain"] == rep0["r_gain_morcela_minus_slor"] and ep["r_gain_ci95"] == rep0["r_gain_ci95"]
              and ep["discordant_pairs"] == rep0["discordant_pairs"])
        check("endpoint decision follows the PROTOCOL.md rule from the reported intervals",
              label_matches(decide(ep["acc_diff_ci95"], ep["r_gain_ci95"]), ep["decision"]), ep["decision"])
        if "label_from_own_intervals" in mine0:
            check("decision from this file's own folds and bootstrap equals the reported one",
                  label_matches(mine0["label_from_own_intervals"], ep["decision"]), mine0["label_from_own_intervals"])
        by_seed = {int(k): v for k, v in ep["decision_by_seed"].items()}
        check("decision_by_seed follows the rule at every seed and decision_final follows the seed rule",
              all(label_matches(decide(r["acc_diff_ci95"], r["r_gain_ci95"]), by_seed[r["seed"]]) for r in run["pair_fold_runs"])
              and ep["decision_final"] == (ep["decision"] if len(set(by_seed.values())) == 1 else "inconclusive: seed-sensitive"))
        check("discordant floor and bound", ep["discordant_floor"] == FLOOR
              and ep["bound_if_below_floor"] == (ep["discordant_pairs"] / 601 if ep["discordant_pairs"] < FLOOR else None))
        for tag in tags:
            r0 = next(r for r in d["runs"][tag]["pair_fold_runs"] if r["seed"] == 0)
            mc = ep["mechanism_check"].get(tag, {})
            check(f"endpoint mechanism_check for {tag} copies the per-run record",
                  mc == {k: r0[k] for k in ("discordant_same_l_and_u", "discordant_share_dl0", "discordant_share_dl_nonzero")})
        recomputed["primary_endpoint"] = {"model": PRIMARY, "seed": 0, "morcela_correct": mine0["morcela"], "slor_correct": mine0["slor"],
                                          "pairs": 601, "acc_diff": mine0["acc_diff"], "acc_diff_ci95": mine0.get("acc_diff_ci95"),
                                          "r_gain": mine0["r_gain"], "r_gain_ci95": mine0.get("r_gain_ci95"),
                                          "decision": mine0.get("label_from_own_intervals")}
    return all(c["ok"] for c in checks), checks, recomputed


def corruptions(d):
    p = PRIMARY
    out = []

    def swap_rows(x):
        x["features"][p][0], x["features"][p][1] = x["features"][p][1], x["features"][p][0]

    def rotate_p(x):
        ps = [r["p"] for r in x["features"][p]]
        for r, v in zip(x["features"][p], ps[1:] + ps[:1]):
            r["p"] = v

    def raise_bad_p(x):
        rows = x["features"][p]
        gaps = [(rows[2 * i]["p"] - rows[2 * i + 1]["p"], i) for i in range(len(rows) // 2) if rows[2 * i]["p"] > rows[2 * i + 1]["p"]]
        gap, i = min(gaps)
        rows[2 * i + 1]["p"] += gap + 1.0

    def edit_reported_acc(x):
        x["runs"][p]["pair_fold_runs"][0]["acc_slor"] += 1 / 601

    def swap_member(x):
        dev = next(q for q in x["pairs"] if in_dev(example_id(q["good_id"])))
        x["sentences"][0] = {"id": dev["good_id"], "text": dev["good"]}
        x["features"][p][0]["id"] = dev["good_id"]

    def drop_pair(x):
        del x["sentences"][0:2]
        del x["features"][p][0:2]

    def flip_label(x):
        cohort = [q for q in x["pairs"] if not in_dev(example_id(q["good_id"]))]
        q = cohort[0]
        q["good_r"], q["bad_r"] = q["bad_r"], q["good_r"]

    def edit_decision(x):
        x["endpoint"]["decision"] = "supported"

    tests = [("reorder: two feature rows swapped in the 410M BOS file", swap_rows),
             ("reorder: p values shifted by one sentence (scores no longer aligned to IDs)", rotate_p),
             ("score change: one bad sentence's p raised past its good sentence", raise_bad_p),
             ("score change: reported SLOR accuracy raised by 1/601", edit_reported_acc),
             ("membership change: one cohort sentence replaced by a development-slice sentence", swap_member),
             ("membership change: first pair dropped", drop_pair),
             ("label flip: good and bad ratings of one cohort pair swapped (hash kept)", flip_label),
             ("label flip: endpoint decision edited to supported", edit_decision)]
    pins = protocol_pins()
    for name, fn in tests:
        x = copy.deepcopy(d)
        fn(x)
        passed, checks, _ = validate(x, [p], pins, full=False)
        failed = [c["name"] for c in checks if not c["ok"]]
        out.append({"name": name, "rejected": not passed, "failed_checks": failed[:6]})
    return out


def main():
    out_rel = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "results/extension-validation.json"
    d = load()
    pins = protocol_pins()
    tags = [f"{m}-{v}" for m in MODELS for v in VARIANTS]
    passed, checks, recomputed = validate(d, tags, pins)
    ctests = corruptions(d)
    inputs = {os.path.join(FEAT_DIR, f"{t}.jsonl"): sha256(os.path.join(PKG, FEAT_DIR, f"{t}.jsonl")) for t in tags}
    inputs.update({os.path.join(RUN_DIR, f"{t}.json"): sha256(os.path.join(PKG, RUN_DIR, f"{t}.json")) for t in tags})
    inputs.update({os.path.join(RUN_DIR, "receipts", f"{t}.json.gz"): sha256(os.path.join(PKG, RUN_DIR, "receipts", f"{t}.json.gz")) for t in tags})
    for rel in (os.path.join(RUN_DIR, "endpoint.json"), os.path.join(FEAT_DIR, "sentences.jsonl"), CSV_PATH, "PROTOCOL.md"):
        inputs[rel] = sha256(os.path.join(PKG, rel))
    rec = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "inputs": inputs, "passed": passed and all(t["rejected"] for t in ctests),
           "checks_passed": f"{sum(c['ok'] for c in checks)} of {len(checks)}",
           "tolerances": {"fold_dependent_counts_pairs": TOL["acc_pairs"], "fold_dependent_r": TOL["r"],
                          "bootstrap_interval_edge": TOL["ci_edge"], "fold_free": "exact (fits within 1e-6 relative, r within 1e-9)"},
           "checks": checks, "corruption_tests": ctests, "recomputed": recomputed}
    path = os.path.join(PKG, out_rel)
    with open(path, "x", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, default=float)
    print(json.dumps({"passed": rec["passed"], "checks": rec["checks_passed"],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in ctests)} of {len(ctests)}",
                      "primary": recomputed.get("primary_endpoint")}, indent=1, default=float))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
