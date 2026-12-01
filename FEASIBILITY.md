# Feasibility

Checked on 2026-12-01 on this laptop (macOS, Darwin 25.6.0, Apple silicon, CPU only, 14 cores, 48 GB; 29 GB disk free at the start).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.11.15 for the environment. The toolkit runs on the system Python 3.14.6.
- Locked in environment/uv.lock (62 packages): torch 2.15.0, transformers 5.24.1, tokenizers 0.23.3, safetensors 0.8.0, huggingface-hub 2.5.0, numpy 2.4.6, pytest 9.2.0. No npm and no release binaries.

## Install commands actually used

```
cd environment
UV_CACHE_DIR=<workspace>/cache/uv uv lock --python 3.11
UV_CACHE_DIR=<workspace>/cache/uv UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen --python 3.11
```

The lock resolved in 1.4 seconds and the sync took 4.9 seconds, because every wheel was already in the shared uv cache. The sync was first queued through `prt heavy`. All 4 heavy slots were held by long jobs from other work, and it waited about 10 minutes without starting (environment/uv-sync-queued-attempt.log is empty). It was stopped and run directly instead. That was a judgment call: it links cached wheels and compiles nothing. Both baseline runs went through `prt heavy`.

Model files were fetched with curl from the pinned revision URLs (environment/README.md, step 3) into the shared cache at cache/models/EleutherAI/<name>@<revision>.

## Pinned inputs

| Input | Revision or source | sha256 |
|---|---|---|
| linguistic_inquiry_data.csv | morcela commit 1897ab59c3c26c7e4de6d6614517d7d4cff2926f, data/ | 67fd46140206ad6ba532c496645a7b56bde0684d37fe696be8a2fd9bf8185130 |
| pile_unigram_logprobs.json | same commit, data/ | cbd698ec6bf8619d71c88ff0ce8ec487bc1b7ea32651e659166f54e4416278d4 |
| pythia-14m-deduped model.safetensors | 7386d9a4ae45aef494a6e704910394def3037fc5 | 821667edaab2cb38aac634fd1bbda547ecf451f4ea514f47b5a0080be24154fb |
| pythia-14m-deduped tokenizer.json | same | 3cf430678137c8491ca82fb7092ee49e44ad38857fffe1e4a4a5ed860139a5b8 |
| pythia-70m model.safetensors | a39f36b100fe8a5377810d56c3f4789b9c53ac42 | ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15 |
| pythia-70m tokenizer.json | same | c24618a1b3e6a38167beff1c72cffd126c3a66254347304b50547d12c5f25624 |
| pythia-160m | 50f5173d932e8e61f858120bcb800b97af589f46 | not downloaded; recorded in the run receipt |
| pythia-410m | 9879c9b5f8bea9051dcb0e68dff21493d67e9d4f | not downloaded; recorded in the run receipt |

The two data files have no license and sit in private/data/. The revisions come from the Hugging Face API (`/api/models/EleutherAI/<name>/revision/main`) on 2026-12-01.

## Preflight results

- Tests: `environment/.venv/bin/python -m pytest -q tests` passed 13 of 13 (linking math, slice rule, decision rule, and runner guards for a missing seal, a changed sealed file and existing results).
- Unigram coverage: 0 of 2,242 scored tokens (BOS-free) and 0 of 2,490 (BOS prepended) were missing from the Pile table on the development slice.
- Timing: scoring 248 sentences took 7 to 16 seconds per model at 14M and 70M, model load included.
- The development-slice baseline ran in 2 attempts, both kept (BASELINE_FIDELITY.md).
- Not checked: speed and memory at 160M and 410M, which were not downloaded within the time box.
