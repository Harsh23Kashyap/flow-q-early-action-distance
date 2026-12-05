# Gap

## Demonstrated

- Flow Q-Learning (Park, Li, Levine, ICML 2025, arXiv 2502.02538v2) trains three networks: a critic, a behavior-cloning flow policy trained only with flow matching, and a one-step policy trained to maximize Q while staying close to the flow policy's output (Eq. 9, distillation weight alpha). The ODE is solved with 10 Euler steps and is never backpropagated through.
- On 50 state-based OGBench single-task environments (10 environments x 5 tasks), 8 seeds each, after 1,000,000 gradient steps on a GPU, FQL has the highest mean success among the extraction schemes in Figure 5 (FQL 44, IFQL 30, FBRAC 29, FAWAC 16, labels read from the text layer).
- Per task (Table 3), puzzle-3x3 task4: ReBRAC 2 ±1, FQL 16 ±5. Assumptions: alpha tuned per environment on the default task (Table 6), one fixed evaluation step (no best-checkpoint selection).

## Reproducible here

- Code (MIT, commit e8cd16e), data (OGBench puzzle-3x3-play-v0, 242,005,214 bytes plus a 24,201,474-byte validation split) and the CPU install all work on this laptop.
- Measured on 2026-12-01, seed 0, puzzle-3x3 task4, sharing the CPU with three other training jobs: FQL 1,000 steps in 158.3 s (about 6.3 steps per second, first-call JIT compile included), ReBRAC 1,000 steps in 84.1 s (about 11.9 steps per second). At that rate one 1,000,000-step FQL run takes about 44 hours, and 8 seeds of two agents is out of reach.
- So the Table 3 success numbers are not reproducible here. What is reproducible is the code path, the dataset and short runs of a few thousand steps.

## Weakness

- The paper reports results only at 1,000,000 steps with 8 seeds; it does not say how early the FQL over ReBRAC ordering appears, so a reduced-compute user cannot tell whether a short run is informative.
- alpha needs per-environment tuning (Section 5.2, Figure 7), and the two agents' regularizers are not on the same scale: FQL weights a squared distance to a flow policy's sample by alpha = 1000 against an unnormalized Q, while ReBRAC weights a squared distance to the dataset action by 0.3 against a Q normalized by its batch mean magnitude. How close each actor stays to the data early in training is not reported.

## Prior work

- Not searched (quick depth). Within the paper, Section 4.1 and Figure 5 already compare FQL with other flow-policy extraction schemes (FAWAC, FBRAC, IFQL) at full scale, and Figure 7 sweeps alpha. Neither reports early-training behavior.

## Outcomes

- Useful: a short CPU run that reports, with stated scale limits, whether the two actors differ in how far their actions sit from the dataset actions after a few thousand steps, and whether task success is already nonzero.
- Tie: the action-distance difference falls inside the equivalence margin fixed in PROTOCOL.md.
- Failure: runs crash, losses go NaN, or seed-to-seed spread is too wide for the sealed cohort to give a sign-consistent answer. Any of these is reported as is.
