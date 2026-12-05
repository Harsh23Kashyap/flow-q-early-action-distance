"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def pairs():
    primary = load("results/primary.json")
    distill = {r["seed"]: r["fql_distill_mse"] for r in load("results/mechanism-check.json")["rows"]}
    rows = []
    for r in primary["rows"]:
        seed = r["seed"]
        rows.append({
            "seed": seed,
            "fql_mse": r["fql_mse"], "rebrac_mse": r["rebrac_mse"], "log_ratio": r["log_ratio"],
            "fql_distill_mse": distill[seed], "fql_success": r["fql_success"], "rebrac_success": r["rebrac_success"],
            "fql_result": f"results/eval/fql-s{seed}-2000/result.json", "rebrac_result": f"results/eval/rebrac-s{seed}-2000/result.json",
            "show": {"fql_mse": f"{r['fql_mse']:.3f}", "rebrac_mse": f"{r['rebrac_mse']:.3f}", "ratio": f"{r['fql_mse'] / r['rebrac_mse']:.2f}",
                     "log_ratio": f"{r['log_ratio']:.3f}", "fql_distill_mse": f"{distill[seed]:.4f}"},
        })
    return primary, rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True, "rerun did not match"
    claims = load("claims.json")["claims"]
    primary, rows = pairs()
    mech = load("results/mechanism-check.json")
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "decision": primary["decision"], "mean_log_ratio": primary["mean_log_ratio"],
        "threshold": -math.log(1.25), "distill_threshold": mech["threshold"], "episodes": 50, "steps": 2000,
        "rows": rows,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
