"""Compares the clean rerun in results/rerun/ with the sealed evaluation runs, by PROTOCOL.md "Rerun tolerance".

Rule: the rerun pair must give the same decision label as the original pair (L below -ln 1.25, above ln 1.25,
or within ln 1.10); validation MSE differing by more than 5 percent of the original is a discrepancy.
Usage: python3 -B validate/compare_rerun.py   (writes results/rerun.json, refuses to overwrite)
"""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 1
CMD = ("cd toolkit && PYTHONDONTWRITEBYTECODE=1 JAX_ENABLE_COMPILATION_CACHE=false python3 -B -m prt heavy -- "
       "env PYTHONDONTWRITEBYTECODE=1 JAX_ENABLE_COMPILATION_CACHE=false <venv>/bin/python -B src/run_offline.py "
       "--agent {a} --seed 1 --steps 2000 --eval-episodes 50 --phase eval --out results/rerun/{a}-s1-2000")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def pair_label(L):
    if not math.isfinite(L):
        return "inconclusive"
    if L > math.log(1.25):
        return "FQL closer to data"
    if L < -math.log(1.25):
        return "ReBRAC closer to data"
    if abs(L) < math.log(1.10):
        return "tie"
    return "inconclusive"


def main():
    orig = {a: load(f"results/eval/{a}-s{SEED}-2000/result.json") for a in ("fql", "rebrac")}
    new = {a: load(f"results/rerun/{a}-s{SEED}-2000/result.json") for a in ("fql", "rebrac")}
    meta = {a: load(f"results/rerun/{a}-s{SEED}-2000/meta.json") for a in ("fql", "rebrac")}
    diffs, rel = [], {}
    for a in ("fql", "rebrac"):
        o, n = orig[a]["val_action_mse"], new[a]["val_action_mse"]
        rel[a] = abs(n - o) / o
        if rel[a] > 0.05:
            diffs.append({"field": f"{a}-s1.val_action_mse", "original": o, "rerun": n, "relative": rel[a]})
        for k in ("success", "episodes", "step"):
            if orig[a][k] != new[a][k]:
                diffs.append({"field": f"{a}-s1.{k}", "original": orig[a][k], "rerun": new[a][k]})
        if meta[a].get("seed") != SEED or meta[a].get("agent") != a or meta[a].get("phase") != "eval":
            diffs.append({"field": f"{a}-s1.meta identity", "rerun": [meta[a].get("agent"), meta[a].get("seed")]})
    o_mech, n_mech = orig["fql"]["fql_distill_mse"], new["fql"]["fql_distill_mse"]
    if not n_mech < 0.9036:
        diffs.append({"field": "fql-s1.fql_distill_mse below 0.9036", "original": o_mech, "rerun": n_mech})
    Lo = math.log(orig["rebrac"]["val_action_mse"] / orig["fql"]["val_action_mse"])
    Ln = math.log(new["rebrac"]["val_action_mse"] / new["fql"]["val_action_mse"])
    if pair_label(Lo) != pair_label(Ln):
        diffs.append({"field": "pair seed 1 decision label", "original": pair_label(Lo), "rerun": pair_label(Ln)})
    rec = {"label": "clean rerun",
           "environment": "same locked venv (environment/uv.lock), no new build; PYTHONDONTWRITEBYTECODE=1, "
                          "python -B, JAX_ENABLE_COMPILATION_CACHE=false; new directory results/rerun/",
           "scope": "pair seed 1 (FQL method and ReBRAC control) of the 5 sealed pairs, as PROTOCOL.md "
                    "Rerun tolerance specifies one pair; seeds 2 to 5 not rerun (time box)",
           "commands": [CMD.format(a=a) for a in ("fql", "rebrac")],
           "compared": ["fql-s1.val_action_mse", "rebrac-s1.val_action_mse", "fql-s1.success", "rebrac-s1.success",
                        "episodes", "step", "meta agent/seed/phase", "fql-s1.fql_distill_mse below 0.9036",
                        "pair seed 1 decision label"],
           "excluded_fields": ["total_seconds", "progress.jsonl timings"],
           "tolerances": {"val_action_mse": "relative difference at most 0.05 of original",
                          "decision label": "exact", "success, episodes, step": "exact"},
           "values": {"original": {"L": Lo, "fql_mse": orig["fql"]["val_action_mse"],
                                   "rebrac_mse": orig["rebrac"]["val_action_mse"], "fql_distill_mse": o_mech},
                      "rerun": {"L": Ln, "fql_mse": new["fql"]["val_action_mse"],
                                "rebrac_mse": new["rebrac"]["val_action_mse"], "fql_distill_mse": n_mech},
                      "relative_mse_difference": rel},
           "matched": not diffs, "differences": diffs}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "L_original": Lo, "L_rerun": Ln, "relative": rel}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
