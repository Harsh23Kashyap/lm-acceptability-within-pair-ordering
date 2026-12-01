"""Score sentences with one Pythia checkpoint, BOS-free as in the Section 3.2 footnote of arXiv 2411.02528v3.

No BOS token is added. The first token is not scored: p and u sum over tokens 2..n, and l = n - 1.
Later tokens still condition on the first token. With --bos (a diagnostic, not the paper's stated setting),
<|endoftext|> is prepended and all n sentence tokens are scored. Writes one JSON line per sentence (ID and numbers
only, never the sentence text) and prints a one-line JSON summary.
"""
import argparse
import json
import time

import torch
from tokenizers import Tokenizer
from transformers import AutoModelForCausalLM


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", required=True)
    ap.add_argument("--sentences", required=True, help="JSONL rows with id and text")
    ap.add_argument("--unigrams", required=True, help="JSON map from decoded token string to log probability")
    ap.add_argument("--out", required=True)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--bos", action="store_true",
                    help="diagnostic variant: prepend <|endoftext|> (id 0) and score every sentence token, l = n")
    a = ap.parse_args()

    torch.manual_seed(0)
    torch.set_num_threads(a.threads)
    started = time.time()
    tok = Tokenizer.from_file(f"{a.model_dir}/tokenizer.json")
    model = AutoModelForCausalLM.from_pretrained(a.model_dir, dtype=torch.float32)
    model.eval()
    with open(a.unigrams, encoding="utf-8") as f:
        uni = json.load(f)
    floor = min(uni.values())
    with open(a.sentences, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]

    missing = scored = 0
    with open(a.out, "x", encoding="utf-8") as out, torch.no_grad():
        for r in rows:
            ids = tok.encode(r["text"], add_special_tokens=False).ids
            if a.bos:
                ids = [0] + ids
            logp = torch.log_softmax(model(torch.tensor([ids])).logits[0].float(), dim=-1)
            target = torch.tensor(ids[1:])
            token_lp = logp[:-1].gather(1, target[:, None])[:, 0]
            u = 0.0
            for t in ids[1:]:
                s = tok.decode([t], skip_special_tokens=False)
                if s in uni:
                    u += uni[s]
                else:
                    u += floor
                    missing += 1
            scored += len(ids) - 1
            out.write(json.dumps({"id": r["id"], "p": float(token_lp.sum()), "u": u, "l": len(ids) - 1,
                                  "first_lp_unscored": not a.bos}) + "\n")
    print(json.dumps({"sentences": len(rows), "scored_tokens": scored, "missing_unigram_tokens": missing,
                      "unigram_floor": floor, "seconds": round(time.time() - started, 2),
                      "torch": torch.__version__}))


if __name__ == "__main__":
    main()
