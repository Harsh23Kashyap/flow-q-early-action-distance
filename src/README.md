# src

`run_offline.py` trains and evaluates FQL or ReBRAC on OGBench puzzle-3x3-play-singletask-task4-v0 on a CPU, importing the agents from the authors' repository (MIT, commit e8cd16e) without copying them. It writes result.json and progress.jsonl into the `--out` folder.

Run (paths in ROOT, REPO and DATA_DIR are this laptop's; edit them elsewhere):

```
<venv>/bin/python src/run_offline.py --agent fql --seed 1 --steps 2000 --eval-episodes 50 --phase eval --out results/eval/fql-s1-2000
```

Sealed with PROTOCOL.md; do not edit.
