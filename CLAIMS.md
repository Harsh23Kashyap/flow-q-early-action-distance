# Claims

Each claim's exact text, evidence label, evidence pointers and display values are in claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | ReBRAC's actor was closer to the dataset actions than FQL's in 5 of 5 seed pairs at 2,000 steps on puzzle-3x3 task 4. | actual local execution | results/primary.json |
| C2 | L per pair -0.402, -0.366, -0.390, -0.358, -0.340, all below -0.223; mean -0.372. | actual local execution | results/primary.json, PROTOCOL.md |
| C3 | FQL MSE 0.195 to 0.209 (5 runs); ReBRAC control 0.136 to 0.148 (5 runs). | actual local execution | results/primary.json |
| C4 | FQL MSE was 1.41 to 1.50 times ReBRAC's in each pair. | actual local execution | results/primary.json |
| C5 | All-same-sign chance with 5 pairs is 2 in 32 (6.25 percent); 0 discordant pairs. | registered protocol | PROTOCOL.md |
| C6 | FQL distillation term 0.0144 to 0.0262 in 5 of 5 runs, below 0.9036. | actual local execution | results/mechanism-check.json |
| C7 | Success 0 of 50 episodes in each of 10 runs. | actual local execution | results/primary.json |
| C8 | Paper reports FQL 16 ±5 over ReBRAC 2 ±1 at 1,000,000 steps; not tested here. | paper-reported | SOURCES.md |
| C9 | Validator: same decision, mean L -0.3715; 58 of 58 checks; 10 of 10 corruptions rejected. | separately implemented local validation | results/primary-validation.json |
| C10 | Rerun of pair seed 1 matched bitwise (relative difference 0.0, L -0.4024). | clean rerun | results/rerun.json |
| C11 | Scope 2,000 of 1,000,000 steps, one task, 5 seeds; paper scale about 44 h per FQL seed at about 6.3 steps/s. | actual local execution | FEASIBILITY.md, PROTOCOL.md |
| C12 | Per-pair MSE: FQL 0.204, 0.205, 0.209, 0.195, 0.208; ReBRAC 0.136, 0.142, 0.141, 0.136, 0.148 (seeds 1 to 5); ratios 1.50, 1.44, 1.48, 1.43, 1.41. | actual local execution | results/primary.json |
| C13 | FQL distillation term per run: 0.0149, 0.0163, 0.0144, 0.0186, 0.0262 (seeds 1 to 5). | actual local execution | results/mechanism-check.json |
