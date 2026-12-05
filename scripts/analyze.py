"""Primary endpoint of PROTOCOL.md from the sealed evaluation runs. Writes results/primary.json once."""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = (1, 2, 3, 4, 5)
STEPS = 2000
FAVOR = math.log(1.25)  # per-seed log ratio beyond this favors one agent
TIE = math.log(1.10)    # every per-seed log ratio inside this is a tie


def run_dir(agent, seed, root=PKG):
    return os.path.join(root, "results", "eval", f"{agent}-s{seed}-{STEPS}")


def load(agent, seed, root=PKG):
    with open(os.path.join(run_dir(agent, seed, root), "result.json")) as f:
        return json.load(f)


def decide(log_ratios):
    """log_ratios are log(ReBRAC distance / FQL distance), one per seed."""
    if any(math.isnan(r) for r in log_ratios):
        return "inconclusive"
    if all(r > FAVOR for r in log_ratios):
        return "FQL closer to data"
    if all(r < -FAVOR for r in log_ratios):
        return "ReBRAC closer to data"
    if all(abs(r) < TIE for r in log_ratios):
        return "tie"
    return "inconclusive"


def main(root=PKG):
    rows = []
    for s in SEEDS:
        f, r = load("fql", s, root), load("rebrac", s, root)
        lr = math.log(r["val_action_mse"] / f["val_action_mse"]) if f["val_action_mse"] > 0 else float("nan")
        rows.append({"seed": s, "fql_mse": f["val_action_mse"], "rebrac_mse": r["val_action_mse"], "log_ratio": lr,
                     "fql_success": f["success"], "rebrac_success": r["success"]})
    lrs = [x["log_ratio"] for x in rows]
    out = {"seeds": list(SEEDS), "rows": rows, "mean_log_ratio": sum(lrs) / len(lrs), "decision": decide(lrs)}
    path = os.path.join(root, "results", "primary.json")
    with open(path, "x") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else PKG)
