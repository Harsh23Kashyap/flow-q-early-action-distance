"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    shown = {v for c in claims.values() for v in c["display_values"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    primary = load("results/primary.json")
    mech = load("results/mechanism-check.json")
    distill = {r["seed"]: r["fql_distill_mse"] for r in mech["rows"]}
    if data["decision"] != primary["decision"]:
        problems.append("decision differs")
    if data["mean_log_ratio"] != primary["mean_log_ratio"]:
        problems.append("mean_log_ratio differs")
    if abs(data["threshold"] + math.log(1.25)) > 1e-12 or data["distill_threshold"] != mech["threshold"]:
        problems.append("threshold differs")
    if [r["seed"] for r in data["rows"]] != [r["seed"] for r in primary["rows"]]:
        problems.append("seed order differs")
    for got, src in zip(data["rows"], primary["rows"]):
        for key in ("fql_mse", "rebrac_mse", "log_ratio", "fql_success", "rebrac_success"):
            if got[key] != src[key]:
                problems.append(f"seed {src['seed']} {key} differs")
        if got["fql_distill_mse"] != distill[src["seed"]]:
            problems.append(f"seed {src['seed']} distill differs")
        for key, text in got["show"].items():
            if text not in shown:
                problems.append(f"seed {src['seed']} shows {text} ({key}), not in claims.json display_values")
        for key in ("fql_result", "rebrac_result"):
            if not os.path.exists(os.path.join(PKG, got[key])):
                problems.append(f"seed {src['seed']} {key} path missing")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
