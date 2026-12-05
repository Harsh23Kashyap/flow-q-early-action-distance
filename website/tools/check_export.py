"""Check a pair-record export against the site's data.json and the saved results.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when the provenance block, the claim ids and every exported value match; exit 1 otherwise.
"""
import hashlib
import json
import math
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def main(path):
    exp = json.load(open(path))
    data_path = os.path.join(SITE, "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(SITE, "public", "data.json")
    data = json.load(open(data_path))
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    primary = {r["seed"]: r for r in json.load(open(os.path.join(PKG, "results", "primary.json")))["rows"]}
    validated = json.load(open(os.path.join(PKG, "results", "primary-validation.json")))["inputs"]
    problems = []
    if exp.get("schema") != 1 or exp.get("package_version") != data["package_version"]:
        problems.append("schema or package_version differs")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claims:
        problems.append("claim ids missing or not in claims.json")
    if exp.get("decision") != data["decision"] or exp.get("threshold") != data["threshold"]:
        problems.append("decision or threshold differs")
    pairs = exp.get("pairs") or []
    if not 1 <= len(pairs) <= 2 or len({p.get("seed") for p in pairs}) != len(pairs):
        problems.append("expected one or two distinct pairs")
    for p in pairs:
        src = primary.get(p.get("seed"))
        if not src:
            problems.append(f"seed {p.get('seed')} not in results/primary.json")
            continue
        for key in ("fql_mse", "rebrac_mse", "log_ratio"):
            if p.get(key) != src[key]:
                problems.append(f"seed {src['seed']} {key} differs from results/primary.json")
        if abs(math.log(p["rebrac_mse"] / p["fql_mse"]) - p["log_ratio"]) > 1e-9:
            problems.append(f"seed {src['seed']} log_ratio does not recompute from the two MSE values")
        for key in ("fql_result", "rebrac_result"):
            rel = p.get(key, "")
            full = os.path.join(PKG, rel)
            if rel not in validated or not os.path.exists(full) or hashlib.sha256(open(full, "rb").read()).hexdigest() != validated[rel]:
                problems.append(f"seed {src['seed']} {key} is not the validated file")
    for msg in problems:
        print("FAIL", msg)
    print("export check", "FAIL" if problems else "PASS", f"({len(pairs)} pairs)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
