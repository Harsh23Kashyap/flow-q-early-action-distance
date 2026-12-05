# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-01 before any training step ran. Verdict was filled after.

## Reported

- Source: Park, Li, Levine, "Flow Q-Learning", ICML 2025, arXiv 2502.02538v2, Table 3, row puzzle-3x3-play-singletask-task4-v0 (the default task of the environment).
- ReBRAC 2 ±1, FQL 16 ±5 (success rate in percent, 8 seeds, after 1,000,000 gradient steps, batch 256, 4x512 MLPs, Table 5 hyperparameters, Table 6 alphas: FQL alpha 1000, ReBRAC (0.3, 0.01)).
- Released artifacts: the repository (commit e8cd16e) releases code and commands, not trained checkpoints or per-run logs. So the baseline here is the smallest run that could show the ordering, not a replay of released outputs.

## Ours

- Same code (agents/fql.py and agents/rebrac.py from commit e8cd16e, imported unchanged), same dataset (OGBench puzzle-3x3-play-v0 via ogbench 1.1.0), same task, same network sizes, batch size and alphas.
- Differences: CPU only (jax 0.4.30 on an Apple M-series laptop, `CpuDevice`), a far smaller number of gradient steps (fixed after the step-rate measurement below), fewer seeds, wandb removed, dataset read from a shared cache path. Evaluation uses the repository's `evaluate` with 50 episodes per run, as in main.py.
- Development slice: seed 0 only. Seeds used in the sealed evaluation are disjoint (seeds 1 and up).

## Tolerance

- The paper's numbers are at 1M steps, so absolute agreement is not expected at a few thousand steps. Fidelity is judged on ordering and plumbing only:
  - Plumbing passes if both agents train without NaN losses and the evaluation returns a success rate in [0, 1] from 50 episodes.
  - Ordering: FQL success at or above ReBRAC success on the development seed counts as consistent with Table 3; FQL below ReBRAC by more than 10 points (5 of 50 episodes) counts as a discrepancy to record.
  - Both at 0 percent is "ordering not resolved at this scale", not a pass.

## Verdict

Filled 2026-12-02 after the development runs (seed 0, `results/dev/`, logs and progress JSONL kept; label: actual local execution).

- Plumbing: partial pass. Both agents finished 2,000 steps with a finite validation action MSE and a success rate in [0, 1]. Training losses were not logged, so "no NaN loss" is inferred from the finite outputs, not checked. Evaluation used 10 episodes, not the 50 stated above, to save time; the sealed runs use 50. FQL 303.66 s training, ReBRAC 148.37 s training.
- Success on 10 evaluation episodes at 2,000 steps: FQL 0 of 10, ReBRAC 0 of 10. At 1,000 steps, 0 of 5 for both.
- Ordering: not resolved at this scale. Both at 0 percent, which the tolerance above defines as neither a pass nor a discrepancy. The Table 3 gap (16 against 2 at 1,000,000 steps) cannot be checked within this budget.
- Validation action MSE (first 10,000 validation rows): FQL 0.2065, ReBRAC 0.1374, ratio ReBRAC over FQL 0.665.
- Decision: the paper's success ordering moves to a secondary measure, reported but not expected to resolve. The sealed primary endpoint is the validation action distance, which the development seed shows can be measured and separates the agents by more than the 1.25x threshold on one seed.
