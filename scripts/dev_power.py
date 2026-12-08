"""Discriminating-power check on development seeds (100 to 119), disjoint from the sealed cohort."""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import swipbench as sb  # noqa: E402
from prt import integrity  # noqa: E402

TOL = 1e-9


def main(out=os.path.join(PKG, "results", "dev-power.json")):
    rows = []
    for seed in range(100, 120):
        b = sb.build(10, 2, seed)
        rng = random.Random(seed)
        for stratum in (True, False):
            q = sb.draw_query(b, rng, stratum)
            if q is None:
                rows.append({"seed": seed, "descendant": stratum, "skipped": "no pair"})
                continue
            try:
                ps, pt = sb.probabilities(b, q[0], q[1])
            except Exception as exc:
                rows.append({"seed": seed, "descendant": stratum, "skipped": type(exc).__name__})
                continue
            rows.append({"seed": seed, "descendant": stratum, "intervened": q[2], "evidence": q[3],
                         "p_swip": ps, "p_tn": pt, "disagree": abs(ps - pt) > TOL})
    summ = {}
    for stratum in (True, False):
        sel = [r for r in rows if r["descendant"] == stratum and "disagree" in r]
        summ["descendant" if stratum else "non_descendant"] = {
            "evaluated": len(sel), "disagree": sum(r["disagree"] for r in sel),
            "skipped": sum(1 for r in rows if r["descendant"] == stratum and "skipped" in r)}
    with integrity.open_new(out, "x") as f:
        json.dump({"label": "actual local execution", "slice": "development", "rows": rows, "summary": summ}, f, indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
