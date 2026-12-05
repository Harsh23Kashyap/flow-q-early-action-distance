# Paper selection

Depth: express. Rule for this package: shortlist at most 2 candidates and take the first that passes the feasibility gate (pip code, public data, primary experiment under 30 minutes on a CPU counting its clean rerun). Candidate 1 passed, so candidate 2 was not gated. Checked 2026-12-01.

## Candidate 1: Flow Q-Learning (chosen)

- Venue and year: ICML 2025 (PMLR 267). arXiv 2502.02538v2, 25 May 2025.
- Authors: Seohong Park, Qiyang Li, Sergey Levine. All three list affiliation 1, "University of California, Berkeley" (page 1 of the PDF). Levine is last author, position 3 of 3.
- Open access: https://arxiv.org/abs/2502.02538 (PDF v2, 24 pages)
- Code: https://github.com/seohongpark/fql, commit e8cd16eb490332924dfa2492097219f181765933. License: MIT ("Copyright (c) 2025 FQL Authors"), read from the LICENSE file.
- Data: OGBench datasets, fetched by the pip package `ogbench==1.1.0`. The OGBench repository (https://github.com/seohongpark/ogbench) is MIT licensed per its README badge and LICENSE link. No separate dataset license was found in the README; record this as open before any redistribution.

### Feasibility gate
- Authorship: pass (Levine is an author; Berkeley affiliation on the paper).
- Access: pass (arXiv PDF and source public).
- Artifact: pass. Pure Python and JAX: `ogbench`, `jax`, `flax`, `distrax`, `gymnasium==0.29.1`, all with wheels. `d4rl` is listed in requirements.txt but only imported inside the D4RL branch of `envs/env_utils.py`, so OGBench runs do not need MuJoCo 2.1.0 or a compile step.
- Data: pass (public OGBench state-based datasets; download size not yet measured).
- Compute fit: conditional pass. The paper trains 1,000,000 gradient steps per run with batch 256 and 4x512 MLPs on an A5000 GPU (Table 5, Figure 11). That does not fit. A run of the order of 50,000 to 100,000 steps on one state-based task, FQL against ReBRAC from the same repository, is estimated (not measured) to fit about 15 minutes per run on a laptop CPU. The step rate must be measured in the first minute of the baseline stage; if it is too slow the scale drops further or the package is parked.
- Scale: the claim to test is the policy-extraction gap on one manipulation task, where Table 3 reports large gaps. Example: puzzle-3x3-play-singletask-task4 (default task), FQL 16 ±5 against ReBRAC 2 ±1 over 8 seeds at 1M steps. Whether the gap appears at a tenth of the steps is unknown and is the main risk.
- Not used: wall-clock timing claims (Figure 9 and 11 are GPU timings and are out of scope).

### Substance scores
- Scientific value: 22 of 30. A simple, widely used offline RL method with one main hyperparameter.
- Centrality: 20 of 25. Levine is last author; the work sits in his offline RL line.
- Headroom: 13 of 20. The paper itself names open points (alpha needs per-task tuning, no exploration mechanism, no real-world tests).
- Scale invariance: 7 of 15. The effect is reported at 1M steps; a CPU-scale run may not show it.
- Application and fit: 7 of 10. Pip install, public data, no GPU, no hardware.
- Total: 69 of 100.

## Candidate 2: Reinforcement Learning with Action Chunking

- arXiv 2507.07969, first posted 2025-07-10. Authors on the arXiv record: Qiyang Li, Zhiyuan Zhou, Sergey Levine (position 3 of 3). Affiliations, code license and data were not checked, and the gate was not run: candidate 1 passed first, per the speed rule.

## Chosen paper

Chosen paper: Flow Q-Learning (Park, Li, Levine, ICML 2025, arXiv 2502.02538v2). It won because it was the first candidate to pass the gate: MIT code, pip-only dependencies, public data, and a per-task comparison (FQL against ReBRAC) that can be run at reduced steps on a CPU. The compute-fit pass is conditional on the measured step rate.
