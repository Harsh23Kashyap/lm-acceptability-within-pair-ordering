"""Baseline on the development slice only: Pythia 14M (deduped) and 70M, then the paper's linking functions.

Writes results/baseline-<label>/ and private/runs/baseline-dev-<label>/ (label a1 unless given) and refuses
to start if either exists, so a failed attempt is kept and a retry gets a new label.
A second argument --bos runs the diagnostic scoring variant (see src/score.py).
Per-sentence numbers stay in private/; results/ holds aggregates and gzip receipts only.
"""
import json
import os
import sys
import time

from common import PKG, SEEDS, check_inputs, integrity, read_features, score, write_sentences, DATA_CSV

import analysis
import linking

BASELINE_MODELS = ("pythia-14m-deduped", "pythia-70m")


def main(label="a1", *flags):
    extra = tuple(f for f in flags if f == "--bos")
    out_dir = os.path.join(PKG, "results", f"baseline-{label}")
    priv = os.path.join(PKG, "private", "runs", f"baseline-dev-{label}")
    for d in (out_dir, priv):
        if os.path.exists(d):
            print(f"REFUSE: {d} exists; results are never overwritten. Start a new run directory instead.")
            return 3
    problems = check_inputs(BASELINE_MODELS)
    if problems:
        print("REFUSE: input check failed:", problems)
        return 2
    os.makedirs(os.path.join(out_dir, "receipts"))
    os.makedirs(priv)
    progress = os.path.join(out_dir, "progress.jsonl")
    dev, cohort = linking.split(linking.load_pairs(DATA_CSV))
    sentences = os.path.join(priv, "sentences.jsonl")
    write_sentences(sentences, dev)
    integrity.append_progress(progress, {"t": time.time(), "event": "slice", "dev_pairs": len(dev), "cohort_pairs": len(cohort)})
    summary = {"slice": "development", "score_flags": list(extra), "dev_pairs": len(dev), "cohort_pairs_untouched": len(cohort), "models": {}}
    for name in BASELINE_MODELS:
        feats_out = os.path.join(priv, f"{name}.jsonl")
        rec = score(name, sentences, feats_out, os.path.join(out_dir, "receipts", f"{name}.json.gz"), timeout=1800, extra=extra)
        integrity.append_progress(progress, {"t": time.time(), "event": "scored", "model": name,
                                             "returncode": rec["returncode"], "seconds": rec["seconds"]})
        if rec["returncode"] != 0:
            print(f"FAILED scoring {name}; receipt kept. stderr tail:\n{rec['stderr'][-1500:]}")
            return 1
        res = analysis.analyse(dev, read_features(feats_out), SEEDS)
        res["scoring"] = json.loads(rec["stdout"].strip().splitlines()[-1])
        summary["models"][name] = res
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    integrity.append_progress(progress, {"t": time.time(), "event": "done"})
    print(json.dumps({m: {"r": {k: round(v["mean"], 3) for k, v in r["r_sentence_folds"].items()},
                          "params": r["params_full_data"]["morcela"]} for m, r in summary["models"].items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
