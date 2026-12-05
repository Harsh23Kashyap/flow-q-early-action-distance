# Feasibility

Checked 2026-12-01.

## Tools and versions

- Machine: Apple M4 Pro, 14 cores, macOS 26.7.3, CPU only. The CPU was shared with three other training jobs during every measurement below.
- uv 0.11.31, CPython 3.11.15.
- Pinned in `environment/pyproject.toml`, resolved in `environment/uv.lock` (sha256 c820a433f7d5b10dfa5336decec0d0744c2aad2997d7014af79d7e39b73440df, 67 packages): ogbench 1.1.0, jax 0.4.30, jaxlib 0.4.30, flax 0.8.5, distrax 0.1.5, ml_collections 0.1.1, gymnasium 0.29.1, numpy 1.26.4, scipy 1.13.1, tqdm 4.67.1, absl-py 2.1.0, pytest 8.3.4.

## Install commands used

```
cd environment
UV_PROJECT_ENVIRONMENT=<cache>/fql/venv-study103 uv lock -p 3.11
UV_PROJECT_ENVIRONMENT=<cache>/fql/venv-study103 uv sync -p 3.11
```
Lock took 11.7 s, sync 1 min 41 s.

## Pinned inputs

- Code: https://github.com/seohongpark/fql at e8cd16eb490332924dfa2492097219f181765933 (MIT), cloned to the shared cache, imported unchanged.
- Data: OGBench puzzle-3x3-play-v0 from https://rail.eecs.berkeley.edu/datasets/ogbench/, train sha256 bca9b1775ea5c01af5ac3f9b652709d341bddd17fe4b6368056566ac3c5fbb0f, validation sha256 897a3f491decf46d72ea73425dc9b2c969530eca190708d763e632850b856550. Kept in the shared cache, not in the package.

## Preflight

- `import jax, flax, numpy, ogbench, distrax` prints jax 0.4.30, flax 0.8.5, numpy 1.26.4, devices `[CpuDevice(id=0)]`.
- Step-rate probe, seed 0, puzzle-3x3-play-singletask-task4-v0, 1,000 steps, 5 evaluation episodes (logs in `results/dev/`):
  - FQL: 158.29 s training (about 6.3 steps per second, JIT compile included), 5.17 s evaluation, success 0 of 5.
  - ReBRAC: 84.14 s training (about 11.9 steps per second), 5.01 s evaluation, success 0 of 5.

## Verdict

- Paper scale (1,000,000 steps x 8 seeds x 2 agents) does not fit: one FQL seed alone extrapolates to about 44 hours at the measured rate.
- A 2,000-step run fits: about 5.3 minutes for FQL and 2.8 minutes for ReBRAC per seed at the measured rate, so 5 evaluation seeds of both agents is about 40 minutes of CPU. The success endpoint is not expected to resolve at that scale (see BASELINE_FIDELITY.md), so the sealed design uses a validation action-distance endpoint.
