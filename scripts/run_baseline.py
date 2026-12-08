"""Development-slice baseline: unfolded treewidth of SWIP vs twin network (paper Fig. 5 ordering)."""
import json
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

SETTINGS = [(20, 5), (40, 5), (60, 5), (40, 1), (40, 10)]
SEEDS = range(5)


def main(out=os.path.join(PKG, "results", "baseline-dev.json")):
    rows = []
    for n, k in SETTINGS:
        for seed in SEEDS:
            b = sb.build(n, k, seed)
            q = sb.draw_query(b, random.Random(seed), want_descendant=False)
            t = time.time()
            ws, wt = sb.widths(b, q[0], q[1])
            rows.append({"n": n, "k": k, "seed": seed, "intervened": q[2], "evidence": q[3],
                         "swip_width": ws, "tn_width": wt, "seconds": round(time.time() - t, 3)})
    per = []
    for n, k in SETTINGS:
        sel = [r for r in rows if r["n"] == n and r["k"] == k]
        per.append({"n": n, "k": k, "count": len(sel),
                    "mean_swip": sum(r["swip_width"] for r in sel) / len(sel),
                    "mean_tn": sum(r["tn_width"] for r in sel) / len(sel)})
    unique = {(r["n"], r["k"], r["seed"]): r for r in rows}
    summary = {"instances": len(unique),
               "swip_le_tn": sum(r["swip_width"] <= r["tn_width"] for r in unique.values()),
               "swip_lt_tn": sum(r["swip_width"] < r["tn_width"] for r in unique.values()),
               "settings_mean_ordered": sum(p["mean_swip"] < p["mean_tn"] for p in per)}
    with integrity.open_new(out, "x") as f:
        json.dump({"label": "actual local execution", "slice": "development", "rows": rows,
                   "per_setting": per, "summary": summary}, f, indent=1)
    print(json.dumps({"per_setting": per, "summary": summary}, indent=1))


if __name__ == "__main__":
    main()
