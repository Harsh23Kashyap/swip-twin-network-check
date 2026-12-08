"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed.

Run with the package environment (environment/.venv), because the tree drawn for each case is rebuilt with the same
generator the run used (src/swipbench.make_dag)."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ROW_KEYS = ("seed", "descendant", "intervened", "evidence", "p_swip", "p_tn", "p_tn_cf_evidence", "disagree", "mechanism_match", "excluded")
SAVED_EXAMPLE_SEED = 1001


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def structures(seeds, n, k):
    sys.path.insert(0, os.path.join(PKG, "src"))
    from swipbench import make_dag
    out = {}
    for seed in seeds:
        dag, root, goal = make_dag(n, k, seed)
        out[str(seed)] = {"root": root, "goal": goal, "edges": sorted([list(e) for e in dag.edges])}
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    rows = json.load(open(os.path.join(PKG, "results", "extension", "rows.json")))
    cases = [{k: r[k] for k in ROW_KEYS if k in r} for r in rows]
    for c in cases:
        if "excluded" in c:
            c["excluded"] = c["excluded"].split(":")[0]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "cases": cases,
        "rows_sha256": sha256(os.path.join(PKG, "results", "extension", "rows.json")),
        "tolerance": 1e-9,
        "tree_nodes": 10,
        "extra_nodes": 2,
        "saved_example_seed": SAVED_EXAMPLE_SEED,
        "structures": structures(sorted({r["seed"] for r in rows}), 10, 2),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
