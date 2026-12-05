"""Runs the 10 sealed evaluation runs of PROTOCOL.md, each through the heavy-job lock with one gzip receipt.

Up to four runs share the machine at once (the heavy lock's slot count). Appends one line per finished run
to results/eval/cohort-progress.jsonl.
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = "../.."
PKG = os.path.join(ROOT, "projects", "study-103")
PY = os.path.join(ROOT, "cache", "fql", "venv-study103", "bin", "python")
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

EVAL = os.path.join(PKG, "results", "eval")
RECEIPTS = os.path.join(EVAL, "receipts")


def one(agent, seed):
    name = f"{agent}-s{seed}-2000"
    cmd = ["python3", "-m", "prt", "heavy", "--", PY, os.path.join(PKG, "src", "run_offline.py"),
           "--agent", agent, "--seed", str(seed), "--steps", "2000", "--eval-episodes", "50",
           "--phase", "eval", "--out", os.path.join(EVAL, name)]
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    rec = integrity.run_with_receipt(cmd, os.path.join(RECEIPTS, f"{name}.json.gz"),
                                     cwd=os.path.join(ROOT, "toolkit"), timeout=7200)
    integrity.append_progress(os.path.join(EVAL, "cohort-progress.jsonl"),
                              {"run": name, "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                               "returncode": rec["returncode"], "timed_out": rec["timed_out"],
                               "seconds": rec["seconds"]})
    return name, rec["returncode"]


def main():
    os.makedirs(RECEIPTS, exist_ok=True)
    jobs = [(a, s) for s in (1, 2, 3, 4, 5) for a in ("fql", "rebrac")]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda j: one(*j), jobs))
    print(json.dumps(results))
    return 0 if all(rc == 0 for _, rc in results) else 1


if __name__ == "__main__":
    sys.exit(main())
