"""Check a case exported from the site against the bundled data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Accepts the export only if its data_sha256 matches the data, every claim id exists, and the case values equal the
saved row for that seed and stratum. Exit 0 on accept, 1 on reject."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASE_KEYS = ("seed", "descendant", "intervened", "evidence", "p_swip", "p_tn", "p_tn_cf_evidence", "disagree", "mechanism_match")


def find_data(arg):
    if arg:
        return arg
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return path
    raise SystemExit("no data.json found")


def check(export, data):
    problems = []
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the bundled data")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= ids:
        problems.append("claim_ids missing or unknown")
    case = export.get("case") or {}
    row = next((r for r in data["cases"] if r["seed"] == case.get("seed") and r["descendant"] == case.get("descendant")), None)
    if row is None:
        problems.append("no saved row for this seed and stratum")
    elif "excluded" in row:
        problems.append("this row was excluded from the run")
    else:
        for key in CASE_KEYS:
            if case.get(key) != row.get(key):
                problems.append(f"case {key} differs from the saved row")
        diff = case.get("abs_difference")
        if diff is None or abs(diff - abs(row["p_swip"] - row["p_tn"])) > 1e-12:
            problems.append("abs_difference does not equal |p_swip - p_tn|")
    return problems


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    export = json.load(open(sys.argv[1]))
    data = json.load(open(find_data(sys.argv[2] if len(sys.argv) > 2 else None)))
    problems = check(export, data)
    for p in problems:
        print("REJECT", p)
    if not problems:
        print(f"ACCEPT case seed {export['case']['seed']} ({'descendant' if export['case']['descendant'] else 'non-descendant'} stratum)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
