# validate

Checks written separately from the producer code. Neither file imports a module from `src/` or `scripts/`.

- `validate_extension.py`: recomputes counts, fits, correlations and the primary endpoint from the per-sentence features in `private/runs/extension/`, the ratings file in `private/data/` and `PROTOCOL.md`, with its own folds and bootstrap. It also plants 8 corruptions and expects each to be rejected. Last result: `results/extension-validation.json`, 434 of 434 checks passed, 8 of 8 corruptions rejected.

```
environment/.venv/bin/python validate/validate_extension.py --out "$(mktemp -d)/extension-validation.json"
```

- `compare_rerun.py`: compares a clean rerun in `private/rerun-clean/` (or the folder given by `--new`) with the sealed run under the Rerun tolerance of `PROTOCOL.md`. Last result: `results/rerun.json`, 40,000 values compared, 0 differences.

```
python3 validate/compare_rerun.py --queued <iso time> --started <iso time> --finished <iso time> --out "$(mktemp -d)/rerun.json"
```

Both need the private files, so they do not run from the public release.
