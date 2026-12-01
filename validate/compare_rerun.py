"""Compare the clean rerun (private/rerun-clean/) with the sealed run, using the PROTOCOL.md Rerun tolerance.

Tolerance from PROTOCOL.md: same endpoint decision, within-pair accuracies identical to 3 decimals, r values
within 0.002, per-sentence p within 0.001 nats. Counts and labels must be equal. Fitted beta and gamma are not
covered by PROTOCOL.md; they are compared at relative 0.001, a rule set in this file.

Run: python3 validate/compare_rerun.py --queued <iso> --started <iso> --finished <iso> [--new <dir>] [--out <path>]
"""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = os.path.join(PKG, "private", "rerun-clean")
TAGS = [f"{m}-{v}" for m in ("pythia-14m-deduped", "pythia-70m", "pythia-160m", "pythia-410m") for v in ("bos", "nobos")]
EXCLUDED = ("seconds", "t", "cmd", "cwd", "stderr", "stdout", "torch_threads")
TOLERANCES = {"accuracy and accuracy-difference fields (acc_*, discordant_share*)": "identical after rounding to 3 decimals",
              "r fields (r_*, r_gain*)": "absolute 0.002", "per-sentence p": "absolute 0.001 nats",
              "per-sentence u and l, counts, labels, hashes": "exact",
              "beta and gamma (not in PROTOCOL.md)": "relative 0.001"}


def rule(path):
    names = [str(x) for x in path]
    if any(n.startswith("r_") for n in names):
        return "r"
    if any(n.startswith("acc") or n.startswith("discordant_share") for n in names):
        return "acc"
    if "params_full_data" in names:
        return "param"
    return "exact"


def compare(a, b, path, diffs, counter):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            diffs.append({"path": "/".join(map(str, path)), "issue": "keys differ", "sealed": sorted(a), "rerun": sorted(b)})
        for k in sorted(set(a) & set(b)):
            if k not in EXCLUDED:
                compare(a[k], b[k], path + [k], diffs, counter)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append({"path": "/".join(map(str, path)), "issue": "length differs", "sealed": len(a), "rerun": len(b)})
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, path + [i], diffs, counter)
        return
    counter[0] += 1
    kind = rule(path)
    if isinstance(a, float) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if kind == "acc":
            ok = round(a, 3) == round(b, 3)
        elif kind == "r":
            ok = abs(a - b) <= 0.002
        elif kind == "param":
            ok = abs(a - b) <= 1e-3 * max(1.0, abs(a))
        else:
            ok = a == b
    else:
        ok = a == b
    if not ok:
        diffs.append({"path": "/".join(map(str, path)), "rule": kind, "sealed": a, "rerun": b})


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def by_name(hashes):
    return {os.path.basename(k) if not k.endswith("model.safetensors") else os.path.basename(os.path.dirname(k)): v
            for k, v in hashes.items()}


def main():
    global NEW
    args = dict(zip(sys.argv[1::2], sys.argv[2::2]))
    NEW = os.path.abspath(args.get("--new", NEW))
    diffs, counter = [], [0]
    compared = []
    for tag in TAGS:
        a = load_json(os.path.join(PKG, "results", "extension", f"{tag}.json"))
        b = load_json(os.path.join(NEW, "results", "extension", f"{tag}.json"))
        for side in (a, b):
            side["model_sha256"] = by_name(side["model_sha256"])
        compare(a, b, [f"results/extension/{tag}.json"], diffs, counter)
        compared.append(f"results/extension/{tag}.json: every field except scoring.seconds; model_sha256 compared by file name")
        with gzip.open(os.path.join(PKG, "results", "extension", "receipts", f"{tag}.json.gz"), "rt", encoding="utf-8") as f:
            ra = json.load(f)
        with gzip.open(os.path.join(NEW, "results", "extension", "receipts", f"{tag}.json.gz"), "rt", encoding="utf-8") as f:
            rb = json.load(f)
        for k in ("returncode", "timed_out"):
            compare(ra[k], rb[k], [f"receipts/{tag}", k], diffs, counter)
        compare(by_name(ra["input_sha256"]), by_name(rb["input_sha256"]), [f"receipts/{tag}", "input_sha256"], diffs, counter)
        fa = [json.loads(x) for x in open(os.path.join(PKG, "private", "runs", "extension", f"{tag}.jsonl"), encoding="utf-8") if x.strip()]
        fb = [json.loads(x) for x in open(os.path.join(NEW, "private", "runs", "extension", f"{tag}.jsonl"), encoding="utf-8") if x.strip()]
        worst = 0.0
        if [r["id"] for r in fa] != [r["id"] for r in fb]:
            diffs.append({"path": f"private/runs/extension/{tag}.jsonl", "issue": "sentence IDs or order differ"})
        for x, y in zip(fa, fb):
            counter[0] += 4
            worst = max(worst, abs(x["p"] - y["p"]))
            if x["u"] != y["u"] or x["l"] != y["l"] or x["first_lp_unscored"] != y["first_lp_unscored"]:
                diffs.append({"path": f"private/runs/extension/{tag}.jsonl/{x['id']}", "issue": "u, l or flag differ"})
        if worst > 0.001:
            diffs.append({"path": f"private/runs/extension/{tag}.jsonl", "issue": f"largest p difference {worst} nats"})
        compared.append(f"private/runs/extension/{tag}.jsonl: p, u, l, first_lp_unscored for 1202 sentences (largest p difference {worst} nats)")
    compare(load_json(os.path.join(PKG, "results", "extension", "endpoint.json")),
            load_json(os.path.join(NEW, "results", "extension", "endpoint.json")), ["results/extension/endpoint.json"], diffs, counter)
    compared.append("results/extension/endpoint.json: every field")
    compare(load_json(os.path.join(PKG, "private", "logs", "extension-run.runner-written.json")),
            load_json(os.path.join(NEW, "results", "extension-run.json")), ["extension-run.json (runner-written)"], diffs, counter)
    compared.append("runner-written extension-run.json: ran, exit_code, outputs")
    sa = open(os.path.join(PKG, "private", "runs", "extension", "sentences.jsonl"), "rb").read()
    sb = open(os.path.join(NEW, "private", "runs", "extension", "sentences.jsonl"), "rb").read()
    if sa != sb:
        diffs.append({"path": "private/runs/extension/sentences.jsonl", "issue": "bytes differ"})
    compared.append("private/runs/extension/sentences.jsonl: byte-identical")
    ep = load_json(os.path.join(NEW, "results", "extension", "endpoint.json"))
    rec = {
        "label": "clean rerun",
        "environment": ("same locked environment (environment/uv.lock, environment/.venv reused through a symlink, no new build); "
                        "sealed files copied byte-identical into a new root private/rerun-clean/ (seal check passed there); "
                        "no __pycache__ copied, PYTHONDONTWRITEBYTECODE=1 and an empty PYTHONPYCACHEPREFIX so no cached bytecode was read or written; "
                        "HF_HOME set to an empty directory with HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1; env -i kept only PATH and HOME plus these variables; "
                        "same checkpoints in the shared cache at the PROTOCOL.md revisions"),
        "commands": [
            "mkdir private/rerun-clean and copy PROTOCOL.md, environment/{pyproject.toml,uv.lock}, scripts/{common,run_extension}.py, src/{analysis,decide,linking,score}.py, tests/*.py, results/freeze.json, private/data/* into it; ln -s environment/.venv private/rerun-clean/environment/.venv",
            "cd ../../toolkit && /usr/bin/env -i PATH=/opt/homebrew/bin:/usr/bin:/bin HOME=~ PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<pkg>/private/rerun-clean/pycache-prefix HF_HOME=<pkg>/private/rerun-clean/hf-home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PRT_TOOLKIT=../../toolkit PRT_MODELS=../../cache/models/EleutherAI python3 -m prt heavy -- <pkg>/private/rerun-clean/environment/.venv/bin/python <pkg>/private/rerun-clean/scripts/run_extension.py",
            "python3 validate/compare_rerun.py --started <iso> --finished <iso>",
        ],
        "methods_rerun": "all 8 scoring runs (4 sizes x 2 scoring settings) and every linking function and control: log prob, SLOR, MORCELA, MORCELA beta = 1, MORCELA gamma = 0, at 5 seeds",
        "output_directory": "private/rerun-clean/results/extension/ and private/rerun-clean/private/runs/extension/",
        "queued": args.get("--queued"), "started": args.get("--started"), "finished": args.get("--finished"),
        "compared": compared,
        "values_compared": counter[0],
        "excluded_fields": ["seconds (receipt, scorer stdout, progress)", "progress.jsonl timestamps", "receipt cmd, cwd and stderr (paths and warnings)",
                            "absolute paths inside input_sha256 (hashes compared by file name)"],
        "tolerances": TOLERANCES,
        "rerun_decision": ep.get("decision_final"),
        "matched": not diffs,
        "differences": diffs,
    }
    path = os.path.join(PKG, args.get("--out", "results/rerun.json"))
    with open(path, "x", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "values_compared": counter[0], "differences": len(diffs), "decision": rec["rerun_decision"]}))
    return 0 if rec["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
