# Early action distance in Flow Q-Learning: a 2,000-step CPU check

[Open the interactive study](https://harsh23kashyap.github.io/flow-q-early-action-distance/)

An independent study of Flow Q-Learning (Seohong Park, Qiyang Li, Sergey Levine, ICML 2025, https://arxiv.org/abs/2502.02538). It trains FQL and its baseline ReBRAC offline on one OGBench task for 2,000 steps on a CPU and measures which actor stays closer to the dataset actions.

## Question
After 2,000 offline gradient steps on OGBench puzzle-3x3-play-singletask-task4-v0, does FQL's one-step actor or ReBRAC's actor place its actions closer to the dataset actions? Both directions and a tie were registered in PROTOCOL.md before any evaluation seed ran.

## Finding
- ReBRAC was closer in 5 of 5 seed pairs. The registered decision is "ReBRAC closer to data".
- Endpoint L = ln(ReBRAC validation action MSE / FQL validation action MSE): -0.402, -0.366, -0.390, -0.358, -0.340 for seeds 1 to 5, all below the threshold -ln 1.25 = -0.223.
- FQL (the method): validation action MSE 0.195 to 0.209 across 5 runs. ReBRAC (the control): 0.136 to 0.148 across 5 runs.
- Mechanism check: FQL's distillation term was 0.0144 to 0.0262 in 5 of 5 FQL runs, below the registered 0.9036.
- Task success was 0 of 50 episodes in each of the 10 runs, so the paper's 1,000,000-step success ordering (FQL 16 ±5 over ReBRAC 2 ±1) is neither confirmed nor contradicted.

## What was reproduced, extended and built
- Reproduced: the authors' FQL and ReBRAC agents (MIT, commit e8cd16e) run unmodified on the paper's task with the paper's Table 6 hyperparameters.
- Extended and measured: a new early-training endpoint (action distance) at 2,000 of the paper's 1,000,000 steps, 5 seeds.
- Built: a static site with a pair inspector (pick a seed pair, read its evidence, compare two pairs, export a record) and a paired MSE chart.

## Run it
1. Environment: follow environment/README.md (uv, Python 3.11, lockfile, authors' code at the pinned commit, dataset download with sha256). Edit ROOT, REPO and DATA_DIR in src/run_offline.py for your machine.
2. Tests: `<venv>/bin/python -m pytest tests` (8 tests).
3. Evaluation runs: the command in PROTOCOL.md Methods, 10 runs, about 48 minutes of CPU here with up to 4 at once.
4. Analysis: `<venv>/bin/python scripts/analyze.py`.
5. Validator: `python3 -B validate/validate_primary.py` (refuses to overwrite results/primary-validation.json; move it aside first).
6. Rerun: the two commands in results/rerun.json, then `python3 -B validate/compare_rerun.py`.
7. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).

## Evidence labels
- Evaluation runs and results/primary.json: actual local execution.
- PROTOCOL.md and the code it names: locally frozen.
- results/primary-validation.json: separately implemented local validation.
- results/rerun.json (pair seed 1): clean rerun.
- Site: locally QA checked (39 of 39 checks). Hosting: awaiting deployment.
- Paper-scale runs and reruns of pairs 2 to 5: unrun.

## Limits
- 2,000 of 1,000,000 steps, one task, one environment, 5 seeds: early training only.
- Action distance is not task performance; the paper's case for FQL is about final success.
- Hyperparameters are the paper's values tuned for 1,000,000 steps.
- Up to 4 runs shared the CPU, so training times are not comparable.
- The validator recomputes L from saved MSE values, not the MSE itself (no checkpoints were saved).

## Licenses and credits
Our code is MIT (LICENSE). Third-party code and data: THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Built by Harsh Kashyap.
An independent study of Flow Q-Learning (Park, Li and Levine); not affiliated with or endorsed by its authors.
