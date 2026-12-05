# Findings

## Primary result

After 2,000 offline gradient steps on OGBench puzzle-3x3-play-singletask-task4-v0, ReBRAC's actor placed its actions closer to the dataset actions than FQL's one-step actor in 5 of 5 seed pairs. The registered decision is "ReBRAC closer to data".

- Endpoint: L = ln(ReBRAC validation action MSE / FQL validation action MSE) on the same 10,000 validation rows for every run.
- L per pair, seeds 1 to 5: -0.402, -0.366, -0.390, -0.358, -0.340. All 5 are below the registered threshold of -ln 1.25 = -0.223. Mean L is -0.372 (reported, not used for the decision).
- FQL (the method) validation action MSE: 0.195 to 0.209 across 5 runs.
- ReBRAC (the control) validation action MSE: 0.136 to 0.148 across 5 runs.
- In ratio terms, FQL's action MSE was 1.41 to 1.50 times ReBRAC's in each pair.

With 5 pairs, an all-same-sign result has a 2 in 32 (6.25 percent) chance under a null where each pair's sign is a fair coin. That is the precision floor set in PROTOCOL.md, and the result meets it with 0 discordant pairs.

## Mechanism check

FQL's distillation term (Eq. 9 of the paper, the squared distance between the one-step action and the flow action for the same noise) was 0.0144 to 0.0262 in 5 of 5 FQL runs, all below the registered threshold of 0.9036 (the 10-step development value). So the decision was reached after the distillation term had taken effect.

## Secondary measure

Task success was 0 of 50 evaluation episodes in each of the 10 runs (5 FQL, 5 ReBRAC). The paper's Table 3 ordering on this task (FQL 16 ±5 over ReBRAC 2 ±1 at 1,000,000 steps) does not resolve at 2,000 steps, as PROTOCOL.md expected. This study gives no evidence for or against that ordering.

## Checks on the result

- A separately written validator (validate/validate_primary.py, which imports nothing from src/ or scripts/) recomputed L from the 10 raw result.json files and got the same decision and mean L (-0.3715). 58 of 58 checks passed, and 10 of 10 planted corruptions were rejected.
- A clean rerun of pair seed 1, in the same locked environment with bytecode and the JAX compilation cache off, matched bitwise: validation MSE relative difference 0.0 for both agents, L -0.4024 in both runs.

## What failed or did not go to plan

- The first design used task success as the endpoint. The development seed gave 0 of 10 for both agents at 2,000 steps, so the primary endpoint was changed to action MSE before the protocol was sealed and before any evaluation seed ran.
- No run crashed: 10 of 10 evaluation runs exited 0, with no retries and no amendments.

## Limits

- 2,000 of the paper's 1,000,000 steps, one task, one environment, 5 seeds. The result is about early training only.
- Distance to dataset actions is not task performance. A policy closer to the data can still be worse at the task, and the paper's argument for FQL is about final success, not about this distance.
- FQL's alpha (1000) and ReBRAC's alphas (0.3 actor, 0.01 critic) are the paper's Table 6 values for puzzle-3x3, tuned for 1,000,000 steps, not for 2,000.
- Up to 4 runs shared the CPU at once, so training times (FQL 337 to 473 s, ReBRAC 228 to 254 s) are not comparable to each other or to single-run timings.
- The validator recomputed L from the saved MSE values. It did not recompute the MSE itself, because no model checkpoints were saved.
- The rerun was not done through a gzip receipt.

## Unrun

- Clean reruns of pairs 2 to 5: the seed 1 commands in results/rerun.json with --seed changed.
- Paper-scale runs (1,000,000 steps, 8 seeds): about 44 hours per FQL seed at the measured CPU rate of about 6.3 steps per second; out of budget.
- Any other task, environment or step count.
