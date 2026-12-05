# Protocol

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02 after the development runs on seed 0 listed in `results/exposure-ledger.md`. No evaluation seed (1 to 5) has been run.

## Question

After 2,000 offline gradient steps on OGBench puzzle-3x3-play-singletask-task4-v0, does FQL's one-step actor (alpha 1000) or ReBRAC's actor (alpha_actor 0.3, alpha_critic 0.01) place its evaluation actions closer to the dataset actions on held-out validation transitions?

## Hypothesis

From IDEAS.md, two directional outcomes and a tie are registered, none preferred:
- H-FQL: FQL is closer, because its distillation weight of 1000 against an unnormalized Q dominates early training (Eq. 9 of the paper).
- H-ReBRAC: ReBRAC is closer, because its actor regresses directly onto the dataset action while its Q term is normalized to unit mean magnitude.
- Tie: the two distances agree within 10 percent in every seed.
The development seed gave ReBRAC 0.1374 against FQL 0.2065 (one seed, not evidence).

## Data

OGBench puzzle-3x3-play-v0 (train sha256 bca9b1775ea5c01af5ac3f9b652709d341bddd17fe4b6368056566ac3c5fbb0f; validation sha256 897a3f491decf46d72ea73425dc9b2c969530eca190708d763e632850b856550), task4 reward relabeling by ogbench 1.1.0, actions clipped to [-1 + 1e-5, 1 - 1e-5] as in the authors' env_utils.py.

## Evaluation cohort

- Unit: one training run (agent, seed). Seeds 1, 2, 3, 4, 5 for each agent; FQL and ReBRAC with the same seed form a pair. Seed 0 is the development slice and is excluded.
- Rows for the action distance: the first 10,000 rows of the validation split, the same rows for every run.
- Cohort size: 5 pairs is the smallest count at which an all-same-sign result has probability 2 in 32 (6.25 percent) under a null where each pair's sign is a fair coin; 3 pairs would give 25 percent. This is the precision floor for the decision rule.

## Methods

- Code: `src/run_offline.py`, importing agents/fql.py and agents/rebrac.py unchanged from https://github.com/seohongpark/fql at e8cd16eb490332924dfa2492097219f181765933. Hyperparameters: Table 5 defaults (lr 3e-4, batch 256, 4x512 MLPs, gamma 0.99, tau 0.005, 10 flow steps) and Table 6 alphas for puzzle-3x3.
- Command per run, through the heavy-job lock:
  `python3 -m prt heavy -- <venv>/bin/python src/run_offline.py --agent {fql,rebrac} --seed {1..5} --steps 2000 --eval-episodes 50 --phase eval --out results/eval/{agent}-s{seed}-2000`
- The runner refuses to start the eval phase if `results/freeze.json` is missing or any sealed file changed, and refuses to write into an existing run directory.
- Mechanism check: the runner records `fql_distill_mse`, the squared distance between FQL's one-step action and its BC flow action for the same noise on the 10,000 validation rows (the Eq. 9 distillation term). On the development seed after 10 steps it was 0.9036 (`results/dev/smoke-fql-s0-10`). The check passes if every FQL evaluation run has `fql_distill_mse` below 0.9036 at 2,000 steps, meaning the distillation term has taken effect. If it fails, the primary decision is still reported but labelled as reached before the distillation term acted.

## Control

ReBRAC from the same repository and commit, same data, steps, seeds, batch size and network sizes, with its Table 6 alphas. It is the strongest Gaussian-policy baseline the paper tunes on this environment.

## Primary endpoint

Per pair, log ratio L = ln(ReBRAC validation action MSE / FQL validation action MSE). Decision (in `scripts/analyze.py`, written before any evaluation run):
- "FQL closer to data" if L > ln 1.25 in all 5 pairs.
- "ReBRAC closer to data" if L < -ln 1.25 in all 5 pairs.
- "tie" if |L| < ln 1.10 in all 5 pairs.
- otherwise "inconclusive". Numerical target: none; the endpoint is directional.

## Analysis plan

- Independent unit: the training seed; no clustering beyond the pairing by seed.
- Minimum detectable effect: a 1.25x ratio in every pair. With 5 pairs the sign-consistency rule has a 6.25 percent two-sided false-direction rate under a coin-flip null. Discordant-pair floor: zero discordant pairs are allowed for a directional decision.
- Equivalence margin for a tie: ratio within 1.10x in every pair.
- Also reported, not used for the decision: mean L across the 5 pairs.
- Inconclusive covers mixed signs, ratios between 1.10x and 1.25x, and any NaN.

## Secondary measures

- Task success on 50 evaluation episodes per run at 2,000 steps, both agents. The paper's Table 3 ordering (FQL 16 ±5 over ReBRAC 2 ±1 at 1,000,000 steps) is not expected to resolve at 2,000 steps: development seed 0 gave 0 of 10 for both.
- Training seconds per run.

## Costs

Measured on the development seed under shared load: FQL 2,000 steps about 304 s, ReBRAC about 148 s, plus about 1 s per evaluation episode. The cohort is 10 runs, about 48 minutes of CPU in total. No GPU, no paid service.

## Rerun tolerance

A clean rerun of any one pair (same seed, same commit, same lockfile) must give the same decision label for that pair. JAX on CPU is not guaranteed bitwise deterministic across thread counts, so validation MSE may differ; a difference above 5 percent of the original value is reported as a rerun discrepancy.

## Failure handling

- A crashed or timed-out run keeps its directory and log; a retry goes into a new directory named with a `-retry1` suffix and is recorded in an AMENDMENT-1.md before it runs.
- If any run's MSE is NaN or infinite, the decision is "inconclusive" and the cause is reported.
- If the heavy-job lock delays the cohort beyond the package budget, the unrun seeds are listed as unrun with their exact commands, and no decision is reported from a partial cohort.

## Validation scope

The decision is about early training (2,000 of the paper's 1,000,000 steps) on one task of one environment. It says nothing about final success or about the paper's Table 3 result. A separately written validator should recompute L from each run's `result.json` and the validation split without importing `src/` or `scripts/`.

## Unrun

- All 10 evaluation runs (seeds 1 to 5, both agents): command in Methods.
- Analysis: `<venv>/bin/python scripts/analyze.py`.
- Mechanism check: read from the FQL evaluation runs' `result.json`; unrun until they run.
- Paper-scale runs (1,000,000 steps, 8 seeds): out of budget, about 44 hours per FQL seed at the measured rate.
