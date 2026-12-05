# Data and licenses

## Our code
- src/, scripts/, tests/, validate/, website/ (except build tools): MIT, see LICENSE.

## Code we run but do not ship
- FQL agents, https://github.com/seohongpark/fql at commit e8cd16eb490332924dfa2492097219f181765933, MIT. src/run_offline.py imports the FQL and ReBRAC agents from a local clone; no file of it is copied here.
- OGBench, pip package ogbench 1.1.0, https://github.com/seohongpark/ogbench, MIT (README). Environment code.

## Data
- puzzle-3x3-play-v0 (train) and puzzle-3x3-play-v0-val (validation), downloaded from https://rail.eecs.berkeley.edu/datasets/ogbench/.
  - Train: sha256 bca9b1775ea5c01af5ac3f9b652709d341bddd17fe4b6368056566ac3c5fbb0f, 242,005,214 bytes.
  - Validation: sha256 897a3f491decf46d72ea73425dc9b2c969530eca190708d763e632850b856550, 24,201,474 bytes.
  - License: OGBench is MIT; no separate dataset license was found in the OGBench README. The files are not included in this package (over 100 MB); environment/README.md gives the download commands.

## Paper
- Flow Q-Learning, Seohong Park, Qiyang Li, Sergey Levine, ICML 2025, https://arxiv.org/abs/2502.02538 (v2). The PDF is not redistributed; the arXiv license was not recorded.

## Outputs
- results/: produced by this package's runs (labels in README.md), MIT with the code.
