"""Paths, pinned inputs and helpers shared by the runners. Run from the package folder with PYTHONPATH=../../toolkit."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit"))
sys.path[:0] = [os.path.join(PKG, "src"), TOOLKIT]

from prt import integrity  # noqa: E402

MODELS_ROOT = os.environ.get("PRT_MODELS", os.path.join(PKG, "..", "..", "cache", "models", "EleutherAI"))
PYTHON = os.path.join(PKG, "environment", ".venv", "bin", "python")
DATA_CSV = os.path.join(PKG, "private", "data", "linguistic_inquiry_data.csv")
UNIGRAMS = os.path.join(PKG, "private", "data", "pile_unigram_logprobs.json")
INPUT_SHA256 = {
    DATA_CSV: "67fd46140206ad6ba532c496645a7b56bde0684d37fe696be8a2fd9bf8185130",
    UNIGRAMS: "cbd698ec6bf8619d71c88ff0ce8ec487bc1b7ea32651e659166f54e4416278d4",
}
# Hugging Face revision, and sha256 of model.safetensors where it was downloaded and hashed before the seal.
MODELS = {
    "pythia-14m-deduped": ("7386d9a4ae45aef494a6e704910394def3037fc5", "821667edaab2cb38aac634fd1bbda547ecf451f4ea514f47b5a0080be24154fb"),
    "pythia-70m": ("a39f36b100fe8a5377810d56c3f4789b9c53ac42", "ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15"),
    "pythia-160m": ("50f5173d932e8e61f858120bcb800b97af589f46", None),
    "pythia-410m": ("9879c9b5f8bea9051dcb0e68dff21493d67e9d4f", None),
}
SEEDS = (0, 1, 2, 3, 4)


def model_dir(name):
    return os.path.join(MODELS_ROOT, f"{name}@{MODELS[name][0]}")


def check_inputs(names):
    problems = [f"sha256 mismatch or missing: {p}" for p, d in INPUT_SHA256.items()
                if not os.path.exists(p) or integrity.sha256_file(p) != d]
    for name in names:
        st = os.path.join(model_dir(name), "model.safetensors")
        want = MODELS[name][1]
        if not os.path.exists(st):
            problems.append(f"missing checkpoint: {st}")
        elif want and integrity.sha256_file(st) != want:
            problems.append(f"checkpoint sha256 mismatch: {st}")
    return problems


def write_sentences(path, pairs):
    with integrity.open_new(path) as f:
        for q in pairs:
            for side in ("good", "bad"):
                f.write(json.dumps({"id": q[f"{side}_id"], "text": q[side]}) + "\n")


def read_features(path):
    with open(path, encoding="utf-8") as f:
        return {r["id"]: r for r in (json.loads(line) for line in f if line.strip())}


def score(name, sentences, feats_out, receipt, timeout, extra=()):
    cmd = [PYTHON, os.path.join(PKG, "src", "score.py"), "--model-dir", model_dir(name),
           "--sentences", sentences, "--unigrams", UNIGRAMS, "--out", feats_out, *extra]
    inputs = [sentences, UNIGRAMS, os.path.join(model_dir(name), "model.safetensors")]
    return integrity.run_with_receipt(cmd, receipt, cwd=PKG, timeout=timeout, inputs=inputs)
