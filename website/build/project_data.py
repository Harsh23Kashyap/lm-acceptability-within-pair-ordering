"""Write public/data.json from validated results only. Fails if a validation did not pass, an input hash changed,
or a projected value is not one of its claim's display_values."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
EXT = os.path.join(PKG, "results", "extension")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def check_validations():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    not_shipped = []
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            path = os.path.join(PKG, rel)
            # Per-sentence features stay in private/ and are left out of a public copy; everything else must be present.
            if rel.startswith("private/") and not os.path.exists(path):
                not_shipped.append(rel)
                continue
            assert sha256(path) == digest, f"{rel} changed after {name}"
    return not_shipped


def f3(x):
    return f"{x:.3f}"


def projection():
    claims = load("claims.json")["claims"]
    by_id = {c["id"]: c for c in claims}

    def backed(cid, *values):
        shown = by_id[cid]["display_values"]
        for v in values:
            assert v.lstrip("+-") in shown, f"{v} is not a display value of {cid}"
        return cid

    endpoint = load("results/extension/endpoint.json")
    bos = load("results/extension/pythia-410m-bos.json")
    run = bos["pair_fold_runs"][0]
    pairs = bos["pairs"]
    nobos = load("results/extension/pythia-410m-nobos.json")["pair_fold_runs"][0]
    small = load("results/extension/pythia-14m-deduped-nobos.json")
    slice_ = load("results/baseline-a1/summary.json")["models"]["pythia-14m-deduped"]["r_sentence_folds"]
    val = load("results/extension-validation.json")
    rerun = load("results/rerun.json")

    correct = {fn: round(run[f"acc_{fn}"] * pairs) for fn in ("morcela", "slor", "logprob")}
    disc = endpoint["discordant_pairs"]
    to_morcela = (disc + correct["morcela"] - correct["slor"]) // 2
    lo, hi = endpoint["acc_diff_ci95"]
    unequal = round(run["discordant_share_dl_nonzero"] * (pairs - run["pairs_dl0"]))
    seeds_bos = list(endpoint["decision_by_seed"].values())
    seeds_nobos = [s["label_from_reported_intervals"] for s in val["recomputed"]["pythia-410m-nobos"]["by_seed"].values()]
    assert len(set(seeds_bos)) == 1 and len(set(seeds_nobos)) == 1
    nlo, nhi = nobos["acc_diff_ci95"]
    sf = bos["r_sentence_folds"]
    m14 = small["params_full_data"]["morcela"]
    # Reported values: Table 2 of the paper as copied in BASELINE_FIDELITY.md, Reported.
    reported = {"r": "0.375", "beta": "0.892", "gamma": "8.211"}

    cases = [
        {"id": "410m-bos", "title": "Pythia 410M, end-of-text token prepended",
         "role": "Primary setting, sealed before the cohort was scored", "sample": f"{pairs} evaluation pairs",
         "verdict": {"text": seeds_bos[0], "mark": "*", "seeds": f"{len(seeds_bos)} of {len(seeds_bos)} seeds", "claim": backed("C5", str(len(seeds_bos)))},
         "interval": {"diff": round(endpoint["acc_diff"], 3), "lo": round(lo, 3), "hi": round(hi, 3), "claim": backed("C2", f3(endpoint["acc_diff"]), f3(lo), f3(hi))},
         "measures": [
             {"label": "MORCELA, pairs ordered", "value": f"{correct['morcela']} of {pairs} ({f3(run['acc_morcela'])})", "claim": backed("C1", str(correct["morcela"]), str(pairs), f3(run["acc_morcela"]))},
             {"label": "SLOR, pairs ordered", "value": f"{correct['slor']} of {pairs} ({f3(run['acc_slor'])})", "claim": backed("C1", str(correct["slor"]), f3(run["acc_slor"]))},
             {"label": "Raw log probability, pairs ordered", "value": f"{correct['logprob']} of {pairs}", "claim": backed("C7", str(correct["logprob"]), str(pairs))},
             {"label": "Difference, MORCELA minus SLOR", "value": f"+{f3(endpoint['acc_diff'])} (95% interval {f3(lo)} to {f3(hi)})", "claim": "C2"},
             {"label": "Discordant pairs that went to MORCELA", "value": f"{to_morcela} of {disc}", "claim": backed("C2", str(to_morcela), str(disc))},
             {"label": "Discordant pairs with sentences of unequal length", "value": f"{unequal} of {disc}", "claim": backed("C9", str(unequal), str(disc))},
             {"label": "Pooled r gain over SLOR", "value": f"{f3(endpoint['r_gain'])} (95% interval {f3(endpoint['r_gain_ci95'][0])} to {f3(endpoint['r_gain_ci95'][1])})", "claim": backed("C3", f3(endpoint["r_gain"]), f3(endpoint["r_gain_ci95"][0]), f3(endpoint["r_gain_ci95"][1]))},
             {"label": "Mean r, paper's protocol: log probability, SLOR, MORCELA", "value": f"{f3(sf['logprob']['mean'])}, {f3(sf['slor']['mean'])}, {f3(sf['morcela']['mean'])}", "claim": backed("C13", f3(sf["logprob"]["mean"]), f3(sf["slor"]["mean"]), f3(sf["morcela"]["mean"]))},
             {"label": "Interval half-width", "value": f"{f3((hi - lo) / 2)}, inside the 0.02 precision floor", "claim": backed("C6", f3((hi - lo) / 2), "0.02")},
         ],
         "claims": ["C1", "C2", "C3", "C5", "C6", "C7", "C9", "C13"],
         # The refuted verdict is always read beside the BOS-free result and the note on how the primary setting was chosen.
         "beside": [{"heading": "Read beside it: Pythia 410M, BOS-free scoring", "claim": "C10"},
                    {"heading": "Read beside it: Pythia 14M, 124-pair development slice, where the primary setting was chosen", "claim": backed("C12", "124")}]},
        {"id": "410m-nobos", "title": "Pythia 410M, BOS-free scoring",
         "role": "The paper's footnote setting, scored beside the primary on the same cohort", "sample": f"{pairs} evaluation pairs",
         "verdict": {"text": seeds_nobos[0], "mark": "", "seeds": f"{len(seeds_nobos)} of {len(seeds_nobos)} seeds", "claim": backed("C10", str(len(seeds_nobos)))},
         "interval": {"diff": round(nobos["acc_diff_morcela_minus_slor"], 3), "lo": round(nlo, 3), "hi": round(nhi, 3), "claim": backed("C10", f3(nobos["acc_diff_morcela_minus_slor"]), f3(nlo), f3(nhi))},
         "measures": [
             {"label": "Difference, MORCELA minus SLOR", "value": f"+{f3(nobos['acc_diff_morcela_minus_slor'])} (95% interval {f3(nlo)} to {f3(nhi)})", "claim": "C10"},
         ],
         "claims": ["C10"], "beside": []},
        {"id": "14m-nobos", "title": "Pythia 14M, BOS-free scoring, against the paper's Table 2",
         "role": "Reproduction check on the full cohort, the paper's sentence folds", "sample": f"{pairs} evaluation pairs",
         "verdict": None, "interval": None,
         "measures": [
             {"label": "MORCELA r, ours and reported", "value": f"{f3(small['r_sentence_folds']['morcela']['mean'])} and {reported['r']}", "claim": backed("C11", f3(small["r_sentence_folds"]["morcela"]["mean"]), reported["r"])},
             {"label": "beta, ours and reported", "value": f"{f3(m14['beta'])} and {reported['beta']}", "claim": backed("C11", f3(m14["beta"]), reported["beta"])},
             {"label": "gamma, ours and reported", "value": f"{m14['gamma']:.2f} and {reported['gamma']}", "claim": backed("C11", f"{m14['gamma']:.2f}", reported["gamma"])},
         ],
         "claims": ["C11"], "beside": []},
        {"id": "14m-slice", "title": "Pythia 14M, BOS-free scoring, development slice",
         "role": "Where the primary setting was chosen, before the seal", "sample": "124 development pairs",
         "verdict": None, "interval": None,
         "measures": [
             {"label": "Mean r, MORCELA and SLOR", "value": f"{f3(slice_['morcela']['mean'])} and {f3(slice_['slor']['mean'])}", "claim": backed("C12", f3(slice_["morcela"]["mean"]), f3(slice_["slor"]["mean"]), "124")},
         ],
         "claims": ["C12"], "beside": []},
    ]
    checks = {"validator_checks": val["checks_passed"], "corruptions_rejected": sum(t["rejected"] for t in val["corruption_tests"]),
              "corruptions": len(val["corruption_tests"]), "rerun_values": rerun["values_compared"], "rerun_differences": len(rerun["differences"])}
    backed("C14", checks["validator_checks"].split(" of ")[0], str(checks["corruptions"]))
    backed("C15", f"{checks['rerun_values']:,}", str(checks["rerun_differences"]))
    margin = {"value": endpoint["margin"], "claim": backed("C4", f"{endpoint['margin']:.2f}")}
    return claims, cases, checks, margin


def main():
    not_shipped = check_validations()
    claims, cases, checks, margin = projection()
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in claims],
            "cases": cases, "checks": checks, "margin": margin}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    if not_shipped:
        print(f"note: {len(not_shipped)} private validation inputs are not in this copy and were not rehashed")
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
