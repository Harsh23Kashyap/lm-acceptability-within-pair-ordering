# Environment setup on a fresh machine

Tested on macOS 26 (Darwin 25.6.0), Apple silicon, CPU only. Nothing compiles from source and no API key is needed.

1. Install uv (0.11.31 was used) and Python 3.11 (3.11.15 was used).
2. From this folder (environment/), build the locked environment:

```
uv sync --frozen --python 3.11
```

This creates environment/.venv from uv.lock: torch 2.15.0, transformers 5.24.1, tokenizers 0.23.3, numpy 2.4.6 and pytest 9.2.0, 62 packages in all.

3. Fetch the 4 Pythia checkpoints at the pinned revisions into a models folder. The runners look in ../../cache/models/EleutherAI beside the package, or in the folder named by PRT_MODELS. Each model goes in a folder called <name>@<revision>:

```
for pair in pythia-14m-deduped@7386d9a4ae45aef494a6e704910394def3037fc5 pythia-70m@a39f36b100fe8a5377810d56c3f4789b9c53ac42 pythia-160m@50f5173d932e8e61f858120bcb800b97af589f46 pythia-410m@9879c9b5f8bea9051dcb0e68dff21493d67e9d4f; do
  name=${pair%@*}; rev=${pair#*@}; mkdir -p "$PRT_MODELS/$pair"
  for f in config.json tokenizer.json tokenizer_config.json special_tokens_map.json model.safetensors; do
    curl -sfL -o "$PRT_MODELS/$pair/$f" "https://huggingface.co/EleutherAI/$name/resolve/$rev/$f"
  done
done
```

4. Put the two data files from https://github.com/lindiatjuatja/morcela (commit 1897ab59c3c26c7e4de6d6614517d7d4cff2926f, folder data/) into private/data/. They carry no license, so they are not redistributed with this package. scripts/common.py checks their sha256.
5. Run the tests from the package folder:

```
environment/.venv/bin/python -m pytest -q tests
```

The runners import the toolkit from ../../toolkit, or from the folder named by PRT_TOOLKIT.
