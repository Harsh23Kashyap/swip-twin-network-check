"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    rows = json.load(open(os.path.join(PKG, "results", "extension", "rows.json")))
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    if data["rows_sha256"] != hashlib.sha256(open(os.path.join(PKG, "results", "extension", "rows.json"), "rb").read()).hexdigest():
        problems.append("rows_sha256 differs from results/extension/rows.json")
    if len(data["cases"]) != len(rows):
        problems.append("case count differs from rows.json")
    for case, row in zip(data["cases"], rows):
        for key, value in case.items():
            want = row[key].split(":")[0] if key == "excluded" else row[key]
            if want != value:
                problems.append(f"seed {row['seed']} {key}: {value} != {want}")
    sys.path.insert(0, os.path.join(PKG, "src"))
    from swipbench import make_dag
    for seed, s in data["structures"].items():
        dag, root, goal = make_dag(data["tree_nodes"], data["extra_nodes"], int(seed))
        if sorted([list(e) for e in dag.edges]) != s["edges"] or root != s["root"] or goal != s["goal"]:
            problems.append(f"structure for seed {seed} differs from the generator")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
