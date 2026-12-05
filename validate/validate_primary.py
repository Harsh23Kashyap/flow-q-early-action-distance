"""Independent validator for the sealed primary endpoint of PROTOCOL.md.

Reads only raw run outputs (results/eval/*/result.json, meta.json, receipts), the sealed hashes in
results/freeze.json and the dataset files. Recomputes L = ln(ReBRAC MSE / FQL MSE) per seed pair and the
decision rule from PROTOCOL.md "Primary endpoint", then compares with results/primary.json and
results/mechanism-check.json. Does not import src/ or scripts/.

Usage: python3 -B validate/validate_primary.py   (writes results/primary-validation.json, refuses to overwrite)
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "fql", "ogbench-data")
SEEDS = [1, 2, 3, 4, 5]
AGENTS = ["fql", "rebrac"]
COMMIT = "e8cd16eb490332924dfa2492097219f181765933"
ENV = "puzzle-3x3-play-singletask-task4-v0"
TRAIN_SHA = "bca9b1775ea5c01af5ac3f9b652709d341bddd17fe4b6368056566ac3c5fbb0f"
VAL_SHA = "897a3f491decf46d72ea73425dc9b2c969530eca190708d763e632850b856550"
THRESHOLD = 0.9036  # PROTOCOL.md Mechanism check
TOL = 1e-12


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_json(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def load_runs():
    runs = {}
    for a in AGENTS:
        for s in SEEDS:
            d = f"results/eval/{a}-s{s}-2000"
            receipt = os.path.join(PKG, "results/eval/receipts", f"{a}-s{s}-2000.json.gz")
            with gzip.open(receipt) as f:
                rc = json.load(f)
            runs[(a, s)] = {"dir": d, "result": load_json(d + "/result.json"), "meta": load_json(d + "/meta.json"),
                            "returncode": rc.get("returncode"), "timed_out": rc.get("timed_out")}
    return runs


def decide(ls):
    """PROTOCOL.md Primary endpoint, written from the protocol text."""
    if any(not math.isfinite(x) for x in ls):
        return "inconclusive"
    if all(x > math.log(1.25) for x in ls):
        return "FQL closer to data"
    if all(x < -math.log(1.25) for x in ls):
        return "ReBRAC closer to data"
    if all(abs(x) < math.log(1.10) for x in ls):
        return "tie"
    return "inconclusive"


def check(runs, primary, mech):
    """Return a list of (name, ok, detail). Pure: no file access, so corruption tests reuse it."""
    out = []
    add = lambda n, ok, d="": out.append((n, bool(ok), d))

    # identities and membership
    keys = sorted(runs)
    add("run membership is 5 seeds x 2 agents, seed 0 excluded",
        keys == sorted((a, s) for a in AGENTS for s in SEEDS), str(keys))
    for (a, s), r in runs.items():
        m, res = r["meta"], r["result"]
        ok = (m.get("agent") == a and m.get("seed") == s and m.get("steps") == 2000 and m.get("phase") == "eval"
              and m.get("env") == ENV and m.get("repo_commit") == COMMIT and m.get("eval_episodes") == 50
              and res.get("step") == 2000 and res.get("episodes") == 50)
        add(f"identity {a}-s{s}", ok, f"meta agent={m.get('agent')} seed={m.get('seed')} step={res.get('step')}")
        cfg = m.get("config", {})
        if a == "fql":
            ok = cfg.get("alpha") == 1000.0 and cfg.get("flow_steps") == 10
        else:
            ok = cfg.get("alpha_actor") == 0.3 and cfg.get("alpha_critic") == 0.01
        ok = ok and cfg.get("batch_size") == 256 and cfg.get("lr") == 0.0003
        add(f"hyperparameters {a}-s{s} match PROTOCOL.md Methods", ok)
        add(f"exit 0 {a}-s{s}", r["returncode"] == 0 and r["timed_out"] is False)

    # recompute primary endpoint from raw result.json
    ls, rows = [], []
    for s in SEEDS:
        f = runs.get(("fql", s), {}).get("result", {}).get("val_action_mse", float("nan"))
        b = runs.get(("rebrac", s), {}).get("result", {}).get("val_action_mse", float("nan"))
        L = math.log(b / f) if f > 0 and b > 0 else float("nan")
        ls.append(L)
        rows.append({"seed": s, "fql_mse": f, "rebrac_mse": b, "log_ratio": L})
    decision = decide(ls)
    mean_l = sum(ls) / len(ls)

    prow = primary.get("rows", [])
    add("primary.json seeds list is [1..5]", primary.get("seeds") == SEEDS, str(primary.get("seeds")))
    add("primary.json row count 5", len(prow) == 5, str(len(prow)))
    add("primary.json row order by seed", [r.get("seed") for r in prow] == SEEDS)
    for mine, theirs in zip(rows, prow):
        ok = (theirs.get("seed") == mine["seed"] and abs(theirs.get("fql_mse", 0) - mine["fql_mse"]) <= TOL
              and abs(theirs.get("rebrac_mse", 0) - mine["rebrac_mse"]) <= TOL
              and abs(theirs.get("log_ratio", 0) - mine["log_ratio"]) <= 1e-9)
        add(f"seed {mine['seed']} MSEs and L match raw outputs", ok, f"L={mine['log_ratio']:.6f}")
        s = mine["seed"]
        ok = (theirs.get("fql_success") == runs[("fql", s)]["result"].get("success")
              and theirs.get("rebrac_success") == runs[("rebrac", s)]["result"].get("success"))
        add(f"seed {s} success fractions match raw outputs", ok)
    add("mean L matches", abs(primary.get("mean_log_ratio", 0) - mean_l) <= 1e-9, f"{mean_l:.6f}")
    add("decision label matches recomputation", primary.get("decision") == decision, decision)

    # secondary counts: successes out of 50 episodes, per run
    succ = {f"{a}-s{s}": round(runs[(a, s)]["result"]["success"] * 50) for (a, s) in keys}
    add("success counts are whole episodes of 50",
        all(abs(runs[k]["result"]["success"] * 50 - round(runs[k]["result"]["success"] * 50)) < 1e-9 for k in keys))

    # mechanism check
    mrows = mech.get("rows", [])
    add("mechanism threshold equals PROTOCOL.md 0.9036", mech.get("threshold") == THRESHOLD)
    add("mechanism rows are FQL seeds 1..5", [r.get("seed") for r in mrows] == SEEDS)
    for r in mrows:
        raw = runs.get(("fql", r.get("seed")), {}).get("result", {}).get("fql_distill_mse")
        ok = raw is not None and abs(r.get("fql_distill_mse", -1) - raw) <= TOL \
            and r.get("below_threshold") == (raw < THRESHOLD)
        add(f"mechanism seed {r.get('seed')} matches raw", ok)
    mech_pass = all(runs[("fql", s)]["result"]["fql_distill_mse"] < THRESHOLD for s in SEEDS)
    return out, {"primary_endpoint": decision, "log_ratios": ls, "mean_log_ratio": mean_l,
                 "mechanism_check_passed": mech_pass, "success_counts_of_50": succ,
                 "runs": len(keys), "pairs": len(SEEDS)}


def file_checks():
    out = []
    freeze = load_json("results/freeze.json")
    changed = [p for p, h in freeze["files"].items() if sha(os.path.join(PKG, p)) != h]
    out.append(("sealed files unchanged since freeze", not changed, f"{len(changed)} of {len(freeze['files'])} changed"))
    t = sha(os.path.join(DATA, "puzzle-3x3-play-v0.npz"))
    v = sha(os.path.join(DATA, "puzzle-3x3-play-v0-val.npz"))
    out.append(("train split sha256 matches PROTOCOL.md Data", t == TRAIN_SHA, t))
    out.append(("validation split sha256 matches PROTOCOL.md Data", v == VAL_SHA, v))
    out.append(("train and validation splits are distinct files", t != v, ""))
    return out


def corruption_tests(runs, primary, mech):
    def rejected(r, p, m):
        try:
            checks, _ = check(r, p, m)
        except (KeyError, TypeError, ValueError):
            return True
        return not all(ok for _, ok, _ in checks)

    tests = []
    p = copy.deepcopy(primary); p["rows"][0], p["rows"][1] = p["rows"][1], p["rows"][0]
    tests.append(("reorder: swap primary rows for seeds 1 and 2", rejected(runs, p, mech)))
    r = copy.deepcopy(runs); r[("fql", 1)], r[("rebrac", 1)] = r[("rebrac", 1)], r[("fql", 1)]
    tests.append(("reorder: swap FQL and ReBRAC outputs of seed 1", rejected(r, primary, mech)))
    r = copy.deepcopy(runs); r[("rebrac", 3)]["result"]["val_action_mse"] *= 1.01
    tests.append(("score change: ReBRAC seed 3 MSE +1 percent", rejected(r, primary, mech)))
    p = copy.deepcopy(primary); p["mean_log_ratio"] += 0.01
    tests.append(("score change: mean L +0.01", rejected(runs, p, mech)))
    r = copy.deepcopy(runs); r.pop(("fql", 5)); r.pop(("rebrac", 5))
    tests.append(("membership change: drop pair seed 5", rejected(r, primary, mech)))
    r = copy.deepcopy(runs); r[("fql", 0)] = copy.deepcopy(r[("fql", 1)]); r[("fql", 0)]["meta"]["seed"] = 0
    tests.append(("membership change: add development seed 0", rejected(r, primary, mech)))
    p = copy.deepcopy(primary); p["decision"] = "FQL closer to data"
    tests.append(("label flip: decision to FQL closer", rejected(runs, p, mech)))
    r = copy.deepcopy(runs); r[("fql", 2)]["meta"]["agent"] = "rebrac"
    tests.append(("label flip: agent label of fql-s2", rejected(r, primary, mech)))
    m = copy.deepcopy(mech); m["rows"][4]["below_threshold"] = False
    tests.append(("label flip: mechanism row seed 5", rejected(runs, primary, m)))
    r = copy.deepcopy(runs); r[("rebrac", 4)]["result"]["val_action_mse"] = float("nan")
    tests.append(("score change: NaN MSE forces inconclusive", rejected(r, primary, mech)))
    return tests


def main():
    out_path = os.path.join(PKG, "results", "primary-validation.json")
    runs, primary, mech = load_runs(), load_json("results/primary.json"), load_json("results/mechanism-check.json")
    checks, recomputed = check(runs, primary, mech)
    checks += file_checks()
    tests = corruption_tests(runs, primary, mech)
    inputs = {f"{r['dir']}/{n}": sha(os.path.join(PKG, r["dir"], n)) for r in runs.values() for n in ("result.json", "meta.json")}
    for rel in ("results/primary.json", "results/mechanism-check.json", "results/freeze.json", "PROTOCOL.md"):
        inputs[rel] = sha(os.path.join(PKG, rel))
    rec = {"validator": "validate/validate_primary.py", "label": "separately implemented local validation",
           "inputs": inputs, "passed": all(ok for _, ok, _ in checks) and all(t for _, t in tests),
           "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
           "corruption_tests": [{"name": n, "rejected": t} for n, t in tests],
           "recomputed": recomputed,
           "not_checked": ["validation MSE itself is not recomputed from model parameters: the runs saved no "
                           "checkpoints, so it is taken from each result.json"]}
    with open(out_path, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "checks": f"{sum(c['ok'] for c in rec['checks'])} of {len(checks)}",
                      "corruptions_rejected": f"{sum(t for _, t in tests)} of {len(tests)}",
                      "decision": recomputed["primary_endpoint"]}))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
