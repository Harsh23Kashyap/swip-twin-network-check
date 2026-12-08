# SWIP and the twin network when evidence sits below the intervention

A small study of one paper: Habib, Belle, He, "Efficient Counterfactual Reasoning in ProbLog via Single World Intervention Programs", arXiv 2603.20505v1, with code at https://github.com/EVIEHub/swip (commit 8d4b799, MIT).

## Question

SWIP answers a counterfactual query in ProbLog with one world instead of the two copies of a twin network. Does it give the same probability as a twin network that conditions the evidence in the factual world, and does that depend on whether the evidence node is a descendant of the intervened node?

## Finding

On the paper's Section 5 reachability benchmark, rebuilt at 10 tree nodes and 2 extra nodes, with exact inference:

- Descendant evidence: SWIP and the twin network differ in 38 of 48 queries (rate 0.79, Wilson 95% interval 0.66 to 0.88).
- Control, evidence not a descendant: they agree in 44 of 44 evaluated queries (Wilson 95% interval 0 to 0.08); 4 of 48 programs were excluded because the evidence had probability 0.
- Mechanism: in 48 of 48 descendant and 44 of 44 non-descendant queries, SWIP equals a twin network that reads the evidence on the counterfactual copy.
- Size: mean |P_SWIP minus P_TN| is 0.0177 in the descendant stratum (largest 0.1746) and 0 in the control.

We read this as a difference in setup (where the evidence is read), not as an error in the paper. We read 10 of 25 pages and did not settle whether the assumptions of Theorem 4.3 exclude descendant evidence.

## What was reproduced, extended and built

- Reproduced: the Fig. 5 width ordering on a development slice (tree sizes 20 to 60, 1 to 10 extra nodes). SWIP width was at most the twin-network width in 25 of 25 instances and lower on average in 5 of 5 settings. Our widths (4 to 9) use a different measure from the paper, so only the ordering compares.
- Extended and measured: the agreement test above, on 96 sealed seeds (1000 to 1047, two strata).
- Application: `website/` lets a reader pick a stratum and seed, draw the evidence as the twin network or SWIP reads it, compare the three probabilities and download a checked export.

## Install and run

```
cd environment
uv sync --python 3.12 --frozen
.venv/bin/python -m pytest ../tests -q
cd ..
environment/.venv/bin/python -W ignore scripts/run_extension.py
environment/.venv/bin/python validate/validate_extension.py
environment/.venv/bin/python -B scripts/rerun_clean.py
```

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

## Evidence labels

- actual local execution: the extension, the baseline slice and the timings.
- locally frozen: PROTOCOL.md and the code it names, sealed in results/freeze.json before the cohort ran.
- separately implemented local validation: validate/validate_extension.py, 25 of 25 checks and 6 of 6 corruption tests rejected; it does not recompute probabilities.
- clean rerun: 96 of 96 rows reproduced in the same locked environment; not a fresh environment build.
- locally QA checked: the site, 40 of 40 QA checks.
- unrun: the paper's absolute widths, the Fig. 6 timings, larger programs, several evidence and intervention terms, positive interventions.

## Limits

- One benchmark at one small size, one negative intervention and one negative evidence atom per query; the paper goes to 200 nodes and up to 5 of each.
- The generator and both transformations are our reimplementation from the paper and the upstream code, not the upstream code run as is. The upstream inference stack (aspmc 1.1.1) ships Linux x86-64 solver binaries only and did not run on macOS arm64.
- The 0.79 rate is specific to this generator and size.

## Licenses and credits

Our code is MIT (LICENSE). The SWIP mechanism follows https://github.com/EVIEHub/swip (MIT); no upstream file is copied. Dependencies and their licenses are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

This study was prepared with AI assistance and checked by running every result locally. It is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
