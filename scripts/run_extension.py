"""Sealed extension runner: SWIP vs twin-network exact answers, stratified by evidence placement.

Refuses to start if the seal in results/freeze.json is broken and never overwrites a result.
"""
import json
import math
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import swipbench as sb  # noqa: E402
from prt import integrity  # noqa: E402

N_TREE, K_EXTRA = 10, 2
SEEDS = range(1000, 1048)
TOL = 1e-9


def require_seal(pkg=PKG):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("no seal: results/freeze.json missing")
    problems = integrity.check_seal(pkg)
    if problems:
        raise SystemExit("seal broken: " + "; ".join(problems))


def write_new(path, obj):
    with integrity.open_new(path, "x") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def wilson(k, n, z=1.959964):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, c - h), min(1.0, c + h)]


def main():
    require_seal()
    run_dir = os.path.join(PKG, "results", "extension")
    os.makedirs(run_dir, exist_ok=False)
    progress = os.path.join(run_dir, "progress.jsonl")
    rows = []
    for seed in SEEDS:
        b = sb.build(N_TREE, K_EXTRA, seed)
        rng = random.Random(seed)
        for stratum in (True, False):
            q = sb.draw_query(b, rng, stratum)
            row = {"seed": seed, "descendant": stratum}
            if q is None:
                row["excluded"] = "no pair in stratum"
            else:
                row.update({"intervened": q[2], "evidence": q[3]})
                t = time.time()
                try:
                    ps, pt, pm = sb.probabilities(b, q[0], q[1], mechanism=True)
                    row.update({"p_swip": ps, "p_tn": pt, "p_tn_cf_evidence": pm,
                                "disagree": abs(ps - pt) > TOL, "mechanism_match": abs(ps - pm) <= TOL})
                except Exception as exc:
                    row["excluded"] = f"{type(exc).__name__}: {exc}"[:300]
                row["seconds"] = round(time.time() - t, 3)
            rows.append(row)
            integrity.append_progress(progress, row)
    summary = {}
    for stratum, name in ((True, "descendant"), (False, "non_descendant")):
        sel = [r for r in rows if r["descendant"] == stratum and "disagree" in r]
        k = sum(r["disagree"] for r in sel)
        summary[name] = {"evaluated": len(sel), "excluded": sum(1 for r in rows if r["descendant"] == stratum and "excluded" in r),
                         "disagree": k, "rate": k / len(sel) if sel else None, "wilson95": wilson(k, len(sel)),
                         "mechanism_match": sum(r["mechanism_match"] for r in sel)}
    write_new(os.path.join(run_dir, "rows.json"), rows)
    write_new(os.path.join(PKG, "results", "extension-results.json"),
              {"label": "actual local execution", "cohort": {"n": N_TREE, "k": K_EXTRA, "seeds": [SEEDS.start, SEEDS.stop - 1]},
               "summary": summary})
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
