# Exposure ledger

Every look at task data or outcomes before the seal. Seed 0 is the development slice; evaluation seeds 1 to 5 were not run before the seal.

| When (2026-12-01/02) | Run | Seed | Steps | What was seen |
|---|---|---|---|---|
| before seal | probe-fql-s0 | 0 | 1,000 | step rate, success on 5 episodes |
| before seal | probe-rebrac-s0 | 0 | 1,000 | step rate, success on 5 episodes |
| before seal | dev-rebrac-s0-2k | 0 | 2,000 | success on 10 episodes, validation action MSE |
| before seal | dev-fql-s0-2k | 0 | 2,000 | success on 10 episodes, validation action MSE |
| before seal | smoke-fql-s0-10 | 0 | 10 | runner smoke test after adding fql_distill_mse; success on 1 episode, both MSEs |

The validation split rows used for the endpoint (first 10,000 rows of puzzle-3x3-play-v0-val) were seen on seed 0 only, through the two dev runs. They are the same rows used in the sealed runs; the evaluation unit is the training seed, not the rows.
