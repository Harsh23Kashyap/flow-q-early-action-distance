# Environment setup

Tested on macOS 26.7.3, Apple M4 Pro, CPU only, on 2026-12-01.

1. Install uv (0.11.31 used) and CPython 3.11.
2. Get the authors' code at the pinned commit (MIT license):

   ```
   git clone https://github.com/seohongpark/fql <cache>/fql/repo
   git -C <cache>/fql/repo checkout e8cd16eb490332924dfa2492097219f181765933
   ```
3. Create the environment from the lockfile in this folder:

   ```
   cd environment
   UV_PROJECT_ENVIRONMENT=<cache>/fql/venv uv sync -p 3.11 --frozen
   ```
4. Download the dataset (the runner reads it from `<cache>/fql/ogbench-data`):

   ```
   curl -L -o puzzle-3x3-play-v0.npz https://rail.eecs.berkeley.edu/datasets/ogbench/puzzle-3x3-play-v0.npz
   curl -L -o puzzle-3x3-play-v0-val.npz https://rail.eecs.berkeley.edu/datasets/ogbench/puzzle-3x3-play-v0-val.npz
   ```
   Expected sha256: train `bca9b1775ea5c01af5ac3f9b652709d341bddd17fe4b6368056566ac3c5fbb0f` (242,005,214 bytes), validation `897a3f491decf46d72ea73425dc9b2c969530eca190708d763e632850b856550` (24,201,474 bytes).
5. The paths in `src/run_offline.py` (ROOT, REPO, DATA_DIR) point at this laptop's layout; edit them on another machine.

D4RL, MuJoCo 2.1.0, gym 0.23 and wandb from the upstream requirements.txt are not installed: they are needed only for the D4RL branch and for logging.
