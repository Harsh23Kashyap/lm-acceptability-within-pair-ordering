"""Sealed extension run on the evaluation cohort: 601 pairs, Pythia 14M deduped, 70M, 160M and 410M,
each scored with <|endoftext|> prepended (primary) and BOS-free (secondary).

Refuses to start unless results/freeze.json exists and every sealed file is unchanged, and refuses to
overwrite: results/extension/, private/runs/extension/ and results/extension-run.json must not exist.
Per-sentence numbers stay in private/; results/ holds aggregates, receipts and progress only.
"""
import json
import os
import sys
import time

from common import DATA_CSV, PKG, SEEDS, check_inputs, integrity, read_features, score, write_sentences

import analysis
import linking
from decide import MARGIN, decide

EXT_MODELS = ("pythia-14m-deduped", "pythia-70m", "pythia-160m", "pythia-410m")
PRIMARY_MODEL = "pythia-410m"
# Primary scoring: <|endoftext|> prepended, every token scored (chosen on the development slice, BASELINE_FIDELITY.md).
# Secondary: the BOS-free setting of the paper's Section 3.2 footnote.
VARIANTS = {"bos": ("--bos",), "nobos": ()}
PRIMARY_VARIANT = "bos"


def preflight(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return 2, "REFUSE: no seal at results/freeze.json"
    changed = integrity.check_seal(pkg)
    if changed:
        return 2, f"REFUSE: sealed files changed: {changed}"
    for rel in ("results/extension", "private/runs/extension", "results/extension-run.json"):
        if os.path.exists(os.path.join(pkg, rel)):
            return 3, f"REFUSE: {rel} exists; results are never overwritten"
    return 0, "ok"


def main(pkg=PKG):
    rc, msg = preflight(pkg)
    if rc:
        print(msg)
        return rc
    problems = check_inputs(EXT_MODELS)
    if problems:
        print("REFUSE: input check failed:", problems)
        return 2
    out_dir = os.path.join(pkg, "results", "extension")
    priv = os.path.join(pkg, "private", "runs", "extension")
    os.makedirs(os.path.join(out_dir, "receipts"))
    os.makedirs(priv)
    progress = os.path.join(out_dir, "progress.jsonl")
    _, cohort = linking.split(linking.load_pairs(DATA_CSV))
    sentences = os.path.join(priv, "sentences.jsonl")
    write_sentences(sentences, cohort)
    integrity.append_progress(progress, {"t": time.time(), "event": "cohort", "pairs": len(cohort)})
    outputs = []
    results = {}
    for name in EXT_MODELS:
        for variant, flags in VARIANTS.items():
            tag = f"{name}-{variant}"
            feats_out = os.path.join(priv, f"{tag}.jsonl")
            rec = score(name, sentences, feats_out, os.path.join(out_dir, "receipts", f"{tag}.json.gz"), 3600, flags)
            integrity.append_progress(progress, {"t": time.time(), "event": "scored", "model": name, "variant": variant,
                                                 "returncode": rec["returncode"], "seconds": rec["seconds"]})
            if rec["returncode"] != 0:
                with integrity.open_new(os.path.join(pkg, "results", "extension-run.json")) as f:
                    json.dump({"ran": True, "exit_code": rec["returncode"], "failure_kept": True, "failed": tag,
                               "outputs": [os.path.relpath(p, pkg) for p in outputs]}, f, indent=1)
                print(f"FAILED scoring {tag}; receipt kept")
                return 1
            res = analysis.analyse(cohort, read_features(feats_out), SEEDS)
            res["scoring"] = json.loads(rec["stdout"].strip().splitlines()[-1])
            res["model_sha256"] = rec["input_sha256"]
            path = os.path.join(out_dir, f"{tag}.json")
            with integrity.open_new(path) as f:
                json.dump(res, f, indent=1)
            outputs.append(path)
            results[tag] = res

    primary_runs = results[f"{PRIMARY_MODEL}-{PRIMARY_VARIANT}"]["pair_fold_runs"]
    primary = next(r for r in primary_runs if r["seed"] == 0)
    endpoint = {
        "model": PRIMARY_MODEL, "variant": PRIMARY_VARIANT, "seed_for_interval": 0, "margin": MARGIN,
        "discordant_pairs": primary["discordant_pairs"], "pairs": primary["pairs_kept"],
        "acc_diff": primary["acc_diff_morcela_minus_slor"], "acc_diff_ci95": primary["acc_diff_ci95"],
        "r_gain": primary["r_gain_morcela_minus_slor"], "r_gain_ci95": primary["r_gain_ci95"],
        "decision": decide(primary["acc_diff_ci95"], primary["r_gain_ci95"]),
        "decision_by_seed": {r["seed"]: decide(r["acc_diff_ci95"], r["r_gain_ci95"]) for r in primary_runs},
        "discordant_floor": 10,
        "bound_if_below_floor": (primary["discordant_pairs"] / primary["pairs_kept"]) if primary["discordant_pairs"] < 10 else None,
        "mechanism_check": {m: {"discordant_same_l_and_u": r["pair_fold_runs"][0]["discordant_same_l_and_u"],
                                "discordant_share_dl0": r["pair_fold_runs"][0]["discordant_share_dl0"],
                                "discordant_share_dl_nonzero": r["pair_fold_runs"][0]["discordant_share_dl_nonzero"]}
                            for m, r in results.items()},
    }
    seed_decisions = set(endpoint["decision_by_seed"].values())
    endpoint["decision_final"] = endpoint["decision"] if len(seed_decisions) == 1 else "inconclusive: seed-sensitive"
    path = os.path.join(out_dir, "endpoint.json")
    with integrity.open_new(path) as f:
        json.dump(endpoint, f, indent=1)
    outputs.append(path)
    with integrity.open_new(os.path.join(pkg, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "outputs": [os.path.relpath(p, pkg) for p in outputs]}, f, indent=1)
    print(json.dumps(endpoint, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
