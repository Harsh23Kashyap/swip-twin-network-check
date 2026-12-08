"""Independent validator for the sealed extension run.

Reads only raw outputs (results/extension/rows.json, progress.jsonl, extension-results.json,
freeze.json) and PROTOCOL.md rules. Does not import the producer code; the DAG and the pair
draws are rebuilt here from the PROTOCOL.md data description with networkx directly.
Run with the locked environment: environment/.venv/bin/python -B validate/validate_extension.py
"""
import copy
import hashlib
import json
import math
import os
import random
import sys

import networkx as nx

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROWS = "results/extension/rows.json"
PROGRESS = "results/extension/progress.jsonl"
SUMMARY = "results/extension-results.json"
FREEZE = "results/freeze.json"
OUT = "results/extension-validation.json"
SEEDS = list(range(1000, 1048))
N_TREE = 10
TOL = 1e-9
FLOOR = 36
Z = 1.959964


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def wilson(k, n):
    p = k / n
    denom = 1 + Z ** 2 / n
    centre = (p + Z ** 2 / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z ** 2 / (4 * n ** 2)) / denom
    return [max(0.0, centre - half), min(1.0, centre + half)]


def expected_pairs(seed):
    """Rebuild the tree (random labelled tree rooted at 0) and redo the stratified draws."""
    tree = nx.bfs_tree(nx.random_labeled_tree(N_TREE, seed=seed), 0)
    rng = random.Random(seed)
    nodes = [v for v in range(N_TREE) if v != 0]
    out = {}
    for want in (True, False):
        pair = None
        for _ in range(500):
            vi, ve = rng.sample(nodes, 2)
            if (ve in nx.descendants(tree, vi)) == want:
                pair = (vi, ve)
                break
        out[want] = pair
    return out


PAIRS = {s: expected_pairs(s) for s in SEEDS}


def recompute(rows):
    res = {}
    for want, name in ((True, "descendant"), (False, "non_descendant")):
        sel = [r for r in rows if r["descendant"] is want]
        ev = [r for r in sel if "excluded" not in r]
        k = sum(1 for r in ev if abs(r["p_swip"] - r["p_tn"]) > TOL)
        mech = sum(1 for r in ev if abs(r["p_swip"] - r["p_tn_cf_evidence"]) <= TOL)
        diffs = [abs(r["p_swip"] - r["p_tn"]) for r in ev]
        res[name] = {"evaluated": len(ev), "excluded": len(sel) - len(ev), "disagree": k,
                     "rate": k / len(ev) if ev else None, "wilson95": wilson(k, len(ev)) if ev else None,
                     "mechanism_match": mech, "mean_abs_diff": sum(diffs) / len(diffs) if diffs else None,
                     "max_abs_diff": max(diffs) if diffs else None}
    return res


def check_rows(rows, progress_rows, reported):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("96 rows, 2 per seed", len(rows) == 2 * len(SEEDS), f"{len(rows)} rows")
    order = [(s, d) for s in SEEDS for d in (True, False)]
    add("row order is seed then stratum (descendant first)",
        [(r.get("seed"), r.get("descendant")) for r in rows] == order)
    add("rows.json equals progress.jsonl row for row", rows == progress_rows,
        f"{len(progress_rows)} progress rows")
    bad_pairs = []
    for r in rows:
        exp = PAIRS.get(r.get("seed"), {}).get(r.get("descendant"))
        got = (r.get("intervened"), r.get("evidence")) if "intervened" in r else None
        if exp != got:
            bad_pairs.append(r.get("seed"))
    add("every (v', v) pair re-derived from the generator and in its stratum", not bad_pairs,
        f"mismatched seeds: {bad_pairs}")
    bad_flags, bad_range, bad_excl = [], [], []
    for r in rows:
        if "excluded" in r:
            if any(k in r for k in ("p_swip", "p_tn", "disagree")):
                bad_excl.append(r["seed"])
            continue
        ps, pt, pm = r["p_swip"], r["p_tn"], r["p_tn_cf_evidence"]
        if r["disagree"] != (abs(ps - pt) > TOL) or r["mechanism_match"] != (abs(ps - pm) <= TOL):
            bad_flags.append(r["seed"])
        if not all(0.0 <= p <= 1.0 for p in (ps, pt, pm)):
            bad_range.append(r["seed"])
    add("disagree and mechanism_match flags follow the 1e-9 rule", not bad_flags, f"bad seeds: {bad_flags}")
    add("probabilities in [0, 1]", not bad_range, f"bad seeds: {bad_range}")
    add("excluded rows carry no answer", not bad_excl, f"bad seeds: {bad_excl}")
    rec = recompute(rows)
    for name in ("descendant", "non_descendant"):
        rep = reported["summary"][name]
        for key in ("evaluated", "excluded", "disagree", "mechanism_match"):
            add(f"{name} {key} matches report", rec[name][key] == rep[key], f"recomputed {rec[name][key]}, reported {rep[key]}")
        same_rate = rec[name]["rate"] is not None and abs(rec[name]["rate"] - rep["rate"]) < 1e-12
        add(f"{name} rate matches report", same_rate, f"recomputed {rec[name]['rate']}")
        same_ci = rec[name]["wilson95"] is not None and all(abs(a - b) < 1e-9 for a, b in zip(rec[name]["wilson95"], rep["wilson95"]))
        add(f"{name} Wilson 95% matches report", same_ci, f"recomputed {rec[name]['wilson95']}")
        add(f"{name} evaluated plus excluded is 48", rec[name]["evaluated"] + rec[name]["excluded"] == len(SEEDS))
        add(f"{name} at or above the {FLOOR}-query floor", rec[name]["evaluated"] >= FLOOR)
    return checks, rec


def main():
    rows = load(ROWS)
    with open(os.path.join(PKG, PROGRESS)) as f:
        progress_rows = [json.loads(line) for line in f if line.strip()]
    reported = load(SUMMARY)
    freeze = load(FREEZE)
    checks, rec = check_rows(rows, progress_rows, reported)
    seal_bad = [p for p, h in freeze["files"].items() if sha(p) != h]
    checks.append({"name": "seal hashes match freeze.json", "ok": not seal_bad,
                   "detail": f"{len(freeze['files']) - len(seal_bad)} of {len(freeze['files'])} match"})
    checks.append({"name": "cohort in report is seeds 1000 to 1047, n = 10, k = 2",
                   "ok": reported["cohort"] == {"n": 10, "k": 2, "seeds": [1000, 1047]}})

    def rejected(mutate):
        rows2 = copy.deepcopy(rows)
        mutate(rows2)
        c, _ = check_rows(rows2, progress_rows, reported)
        return not all(x["ok"] for x in c)

    first_eval = next(i for i, r in enumerate(rows) if "excluded" not in r and r["descendant"])
    agree_desc = next(i for i, r in enumerate(rows) if "excluded" not in r and r["descendant"] and not r["disagree"])
    nd = next(i for i, r in enumerate(rows) if "excluded" not in r and not r["descendant"])

    def reorder(r):
        r[0], r[2] = r[2], r[0]

    def score_change(r):
        r[agree_desc]["p_tn"] = r[agree_desc]["p_tn"] + 1e-6

    def membership_drop(r):
        del r[first_eval]

    def membership_swap(r):
        r[first_eval]["seed"] = 999

    def label_flip(r):
        r[nd]["descendant"] = True

    def flag_flip(r):
        r[agree_desc]["disagree"] = True

    tests = [("swap two rows", reorder), ("change one TN probability by 1e-6", score_change),
             ("drop one evaluated query", membership_drop), ("replace a cohort seed", membership_swap),
             ("flip one stratum label", label_flip), ("flip one disagree flag", flag_flip)]
    corruption = [{"name": n, "rejected": rejected(m)} for n, m in tests]
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corruption)
    d = rec["descendant"]
    record = {"validator": "validate/validate_extension.py",
              "inputs": {p: sha(p) for p in (ROWS, PROGRESS, SUMMARY, FREEZE, "PROTOCOL.md")},
              "passed": passed, "checks": checks, "corruption_tests": corruption,
              "recomputed": {"primary_endpoint": d["rate"], "primary_wilson95": d["wilson95"],
                             "descendant": d, "non_descendant": rec["non_descendant"],
                             "h1_targets_met": d["wilson95"][0] > 0 and rec["non_descendant"]["disagree"] == 0},
              "not_checked": "probabilities are not recomputed here (that needs inference); the clean rerun covers them"}
    if "--dry-run" not in sys.argv:
        with open(os.path.join(PKG, OUT), "x") as f:
            json.dump(record, f, indent=1)
            f.write("\n")
    print(json.dumps({"passed": passed, "failed_checks": [c for c in checks if not c["ok"]],
                      "corruption": corruption, "primary": d["rate"], "wilson": d["wilson95"]}, indent=1))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
