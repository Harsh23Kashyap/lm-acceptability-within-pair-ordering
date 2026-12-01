# scripts

Runners, run from the package folder with the locked environment.

- `common.py`: paths, the sha256 checks on the two data files and the checkpoints, the pinned model revisions and the scoring call. Models are read from `../../cache/models/EleutherAI` or the folder named by `PRT_MODELS`; the toolkit from `../../toolkit` or `PRT_TOOLKIT`.
- `run_baseline.py`: the baseline on the 124-pair development slice with Pythia 14M deduped and 70M. Writes `results/baseline-<label>/` and refuses to reuse a label, so a failed attempt is kept.
- `run_extension.py`: the sealed run on the 601-pair evaluation cohort, 4 model sizes under 2 scoring settings. It refuses to start if a sealed file changed or if `results/extension/` or `results/extension-run.json` already exists.

Run the extension (about 11 minutes of scoring on this laptop's CPU, 656 s measured) through the shared heavy-job queue:

```
cd ../../toolkit && python3 -m prt heavy -- "$OLDPWD/environment/.venv/bin/python" "$OLDPWD/scripts/run_extension.py"
```

`common.py` and `run_extension.py` are sealed; `run_baseline.py` ran before the seal and is not part of it.
