# scripts

- `analyze.py`: reads the 10 results/eval/*/result.json files and writes results/primary.json (the registered decision) once. Run `<venv>/bin/python scripts/analyze.py`. Sealed.
- `run_eval_cohort.py`: runs the 10 sealed evaluation runs through `prt heavy`, one gzip receipt each, up to 4 at once. Paths are this laptop's. Run `python3 scripts/run_eval_cohort.py`.
