# validate

validate_extension.py: a separate checker that imports no producer module. It re-derives every (v', v) pair and its stratum, recomputes counts, rates and Wilson intervals from results/extension/rows.json, checks the seal hashes and runs 6 corruption tests. It writes results/extension-validation.json. It does not recompute probabilities.
