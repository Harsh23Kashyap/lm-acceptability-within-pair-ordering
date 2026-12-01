# tests

13 unit tests, sealed with the code.

- `test_linking.py` (7 tests): MORCELA recovers beta and gamma on synthetic data, the SLOR fit matches SLOR's fixed correlation, pairs of equal length and unigram mass get the same decision from MORCELA and SLOR, folds keep both sentences of a pair together, the slice rule is deterministic and splits by example, the cluster-bootstrap interval contains the mean, and the decision rule's outcomes are distinct. No model or data file is needed.
- `test_runner_guards.py` (6 tests): the extension runner refuses to start without a seal, after a sealed file changed, over existing results or an existing run record, and starts on an intact seal and a fresh tree. It works on throwaway package copies.

Run from the package folder:

```
environment/.venv/bin/python -m pytest -q tests
```

Expected: `13 passed` (last run 2026-12-01, 0.64 s).
