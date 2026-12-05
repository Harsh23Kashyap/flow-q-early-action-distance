# Ideas

## Candidates

1. Early-training action distance: after a short run, compare how far each agent's evaluation action sits from the dataset action on held-out validation transitions (squared L2), FQL against ReBRAC, same task, same steps, paired by seed. Cost: minutes per run on this CPU.
2. Early-training success curve: evaluate both agents every few thousand steps to find when the Table 3 ordering first appears. Cost: the measured step rate puts even 20,000 FQL steps near 53 minutes per seed under the current machine load, so this is listed but not chosen.
3. alpha sensitivity at small scale: rerun FQL at alpha 100, 1000 and 10000 for a few thousand steps to see whether the action distance tracks alpha as Eq. 9 implies. Cost: three runs per seed.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the FQL paper itself (arXiv 2502.02538v2): Figure 7 sweeps alpha at full scale and Figure 5 compares extraction schemes at full scale. Neither measures the distance of the actor's actions to the dataset actions, and neither reports early training. This is not a novelty claim; it is a scale-reduced diagnostic.

## Chosen hypothesis

Candidate 1. Mechanism: FQL's actor is pulled toward a sample of a flow policy fitted to the data (Eq. 9, alpha = 1000 on puzzle-3x3), while ReBRAC's deterministic actor is pulled toward the dataset action with weight 0.3 against a normalized Q. If the larger effective weight dominates early on, FQL's validation action distance after 2,000 steps is lower than ReBRAC's in every evaluation seed. If ReBRAC's direct regression onto the dataset action dominates, ReBRAC's distance is lower in every seed. Mixed signs, or a gap inside the equivalence margin, is a tie or inconclusive. The three outcomes are told apart by the paired per-seed sign and the ratio rule in PROTOCOL.md.
