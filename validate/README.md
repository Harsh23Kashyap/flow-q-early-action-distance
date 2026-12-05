# validate

- `validate_primary.py`: an independent recomputation of the primary endpoint from the 10 raw result.json files. Imports nothing from src/ or scripts/. Writes results/primary-validation.json and refuses to overwrite it. Needs the dataset in the shared cache for the sha256 checks. Run `python3 -B validate/validate_primary.py`.
- `compare_rerun.py`: compares results/rerun/ with the sealed runs under the PROTOCOL.md rerun tolerance and writes results/rerun.json (refuses to overwrite). Run `python3 -B validate/compare_rerun.py`.
