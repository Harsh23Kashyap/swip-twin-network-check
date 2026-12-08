# scripts

- run_baseline.py, dev_power.py: development runs before the seal (Fig. 5 ordering, discriminating-power check).
- run_extension.py: the sealed cohort run (seeds 1000 to 1047, two strata).
- launch_extension.py: wraps the sealed runner and writes results/extension-run.json and a receipt.
- rerun_clean.py: copies the sealed files into results/rerun-1/tree, reruns them and compares to the first run (results/rerun.json).
