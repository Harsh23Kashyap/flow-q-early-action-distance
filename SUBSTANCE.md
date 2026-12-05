# Substance

## What an expert learns

At 2,000 steps on puzzle-3x3 task 4 with the paper's tuned alphas, FQL's one-step actor sits 1.41 to 1.50 times farther from the dataset actions than ReBRAC's actor in 5 of 5 seed pairs, even though FQL's distillation term has already dropped below 0.03.

## Strongest objection

The distance to dataset actions after 2,000 of 1,000,000 steps may say little about the method: both agents scored 0 of 50 episodes in all 10 runs, the alphas were tuned for the full run, and a larger early distance for FQL could come from its Q term dominating early (alpha 1000 against an unnormalized Q) rather than from anything that persists to the end of training.

## Auditor verdict

Accept. All 13 claims trace to saved results (results/primary.json, results/mechanism-check.json, results/primary-validation.json, results/rerun.json) or to PROTOCOL.md, FEASIBILITY.md and SOURCES.md, and the numbers match the files after rounding. The finding is narrow: early-training action distance on one task with 5 seeds, and 0 of 50 success in all 10 runs. The site and FINDINGS.md say so and do not claim anything about the paper's 1,000,000-step result. The objection above stands as a limit. It is not a defect.
