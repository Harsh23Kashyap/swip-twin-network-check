"""Clean rerun of the sealed extension in a new directory, then compare with the sealed run.

The sealed files are copied byte for byte into results/rerun-1/tree, the sealed runner runs
there with the locked venv, bytecode writing off and user site off, and its rows are compared
with results/extension/rows.json by the PROTOCOL.md rerun rule (flags and counts exact,
probabilities to 1e-9, timings excluded). Writes results/rerun.json once.
"""
import json
import os
import shutil
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
OUT_DIR = os.path.join(PKG, "results", "rerun-1")
TREE = os.path.join(OUT_DIR, "tree")
TOL = 1e-9
EXACT = ["seed", "descendant", "intervened", "evidence", "excluded", "disagree", "mechanism_match"]
CLOSE = ["p_swip", "p_tn", "p_tn_cf_evidence"]


def main():
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        sealed = list(json.load(f)["files"])
    os.makedirs(OUT_DIR, exist_ok=False)
    for rel in sealed + ["results/freeze.json"]:
        dst = os.path.join(TREE, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(PKG, rel), dst)
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": TOOLKIT, "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONNOUSERSITE": "1", "PYTHONHASHSEED": "0", "HOME": OUT_DIR}
    cmd = [PY, "-B", "-W", "ignore", os.path.join(TREE, "scripts", "run_extension.py")]
    proc = subprocess.run(cmd, cwd=TREE, env=env, capture_output=True, text=True, timeout=900)
    with open(os.path.join(OUT_DIR, "run.log"), "x") as f:
        f.write(f"exit {proc.returncode}\n--- stdout\n{proc.stdout}\n--- stderr\n{proc.stderr[-5000:]}\n")
    differences = []
    if proc.returncode != 0:
        differences.append(f"rerun exited {proc.returncode}")
    else:
        with open(os.path.join(PKG, "results", "extension", "rows.json")) as f:
            old = json.load(f)
        with open(os.path.join(TREE, "results", "extension", "rows.json")) as f:
            new = json.load(f)
        if len(old) != len(new):
            differences.append(f"row count {len(old)} vs {len(new)}")
        for i, (a, b) in enumerate(zip(old, new)):
            for k in EXACT:
                if a.get(k) != b.get(k):
                    differences.append(f"row {i} {k}: {a.get(k)!r} vs {b.get(k)!r}")
            for k in CLOSE:
                if (k in a) != (k in b) or (k in a and abs(a[k] - b[k]) > TOL):
                    differences.append(f"row {i} {k}: {a.get(k)!r} vs {b.get(k)!r}")
        with open(os.path.join(PKG, "results", "extension-results.json")) as f:
            s_old = json.load(f)["summary"]
        with open(os.path.join(TREE, "results", "extension-results.json")) as f:
            s_new = json.load(f)["summary"]
        for name in s_old:
            for k in ("evaluated", "excluded", "disagree", "mechanism_match"):
                if s_old[name][k] != s_new[name][k]:
                    differences.append(f"summary {name}.{k}: {s_old[name][k]} vs {s_new[name][k]}")
            for k in ("rate",):
                if abs(s_old[name][k] - s_new[name][k]) > TOL:
                    differences.append(f"summary {name}.{k}")
            if any(abs(x - y) > TOL for x, y in zip(s_old[name]["wilson95"], s_new[name]["wilson95"])):
                differences.append(f"summary {name}.wilson95")
    record = {"label": "clean rerun",
              "environment": "same locked venv (environment/uv.lock, Python 3.12.13), no rebuild; python -B, "
                             "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, HOME set to the rerun directory, "
                             "sealed files copied into results/rerun-1/tree",
              "commands": [" ".join(cmd)], "exit_code": proc.returncode,
              "methods_rerun": ["SWIP", "twin network (reference)", "twin network with counterfactual evidence (mechanism check)",
                                "non-descendant stratum (internal control)"],
              "compared": [f"rows[*].{k}" for k in EXACT + CLOSE] +
                          ["summary.*.evaluated", "summary.*.excluded", "summary.*.disagree", "summary.*.mechanism_match",
                           "summary.*.rate", "summary.*.wilson95"],
              "excluded_fields": ["rows[*].seconds"], "tolerances": {"probabilities": TOL, "flags and counts": "exact"},
              "rows_compared": 96, "matched": not differences, "differences": differences[:200]}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": record["matched"], "n_differences": len(differences), "exit": proc.returncode}))


if __name__ == "__main__":
    sys.exit(main())
