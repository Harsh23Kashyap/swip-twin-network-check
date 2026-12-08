# Claims

Every sentence and number that will appear on the site or in the email, with its evidence label and evidence pointers. The machine-readable copy is claims.json.

## C1

When the evidence node is a descendant of the intervened node, SWIP and the twin network differ in 38 of 48 queries (rate 0.79, Wilson 95% interval 0.66 to 0.88).

- Label: actual local execution
- Evidence: results/extension-results.json#/summary/descendant, results/extension-validation.json#/recomputed/descendant, results/rerun.json
- Display values: 38, 48, 0.79, 95, 0.66, 0.88

## C2

When the evidence node is not a descendant, they agree in 44 of 44 evaluated queries (Wilson 95% interval 0 to 0.08); 4 of 48 programs were excluded because the evidence had probability 0.

- Label: actual local execution
- Evidence: results/extension-results.json#/summary/non_descendant, results/extension/rows.json
- Display values: 44, 95, 0, 0.08, 4, 48

## C3

In 48 of 48 descendant and 44 of 44 non-descendant queries, SWIP equals a twin network with the evidence on the counterfactual copy.

- Label: actual local execution
- Evidence: results/extension-results.json#/summary/descendant/mechanism_match, results/extension-results.json#/summary/non_descendant/mechanism_match
- Display values: 48, 44

## C4

Mean |P_SWIP minus P_TN| is 0.0177 in the descendant stratum (largest 0.1746) and 0 in the non-descendant stratum.

- Label: actual local execution
- Evidence: results/extension-validation.json#/recomputed/descendant/mean_abs_diff, results/extension-validation.json#/recomputed/descendant/max_abs_diff, results/extension-validation.json#/recomputed/non_descendant/mean_abs_diff
- Display values: 0.0177, 0.1746, 0

## C5

Mean time per query was 0.033 s (descendant) and 0.036 s (non-descendant).

- Label: actual local execution
- Evidence: results/extension/rows.json
- Display values: 0.033, 0.036

## C6

Both strata are above the registered precision floor of 36 evaluated queries.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 36

## C7

The protocol was sealed before seeds 1000 to 1047 ran, and 6 of 6 sealed file hashes matched at run time.

- Label: locally frozen
- Evidence: results/freeze.json, results/extension-validation.json#/checks
- Display values: 1000, 1047, 6

## C8

A separate validator passed 25 of 25 checks and rejected 6 of 6 corrupted inputs; it does not recompute the probabilities.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 25, 6

## C9

A clean rerun in the same locked environment reproduced 96 of 96 rows, flags exactly and probabilities to 1e-9; it was not a fresh environment build.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 96, 1e-9

## C10

On the Fig. 5 development slice, SWIP width was at most the twin-network width in 25 of 25 instances, strictly lower in 15 of 25, and lower on average in 5 of 5 settings; our widths of 4 to 9 use a different measure from the paper, so only the ordering compares.

- Label: actual local execution
- Evidence: results/baseline-dev.json, BASELINE_FIDELITY.md
- Display values: 5, 25, 15, 4, 9

## C11

The benchmark was rebuilt at 10 tree nodes and 2 extra nodes, with one negative intervention and one negative evidence atom per query; the paper goes to 200 nodes and up to 5 of each.

- Label: actual local execution
- Evidence: PROTOCOL.md, src/swipbench.py
- Display values: 10, 2, 200, 5

## C12

The upstream inference stack does not run on macOS arm64 because the aspmc 1.1.1 wheel ships flow-cutter and sharpSAT-td as Linux x86-64 binaries only.

- Label: actual local execution
- Evidence: FEASIBILITY.md, SELECTION.md
- Display values: 1.1.1, 64, 86

## C13

This is a difference in setup: the paper's Algorithm 4 reads the evidence in the intervened world, while our reference, the twin network of Kiesel et al. 2023, reads it in the factual world.

- Label: actual local execution
- Evidence: GAP.md, results/extension-results.json#/summary
- Display values: 4, 2023

## C14

Unrun: the paper's absolute widths, the Fig. 6 timings, larger programs, several evidence and intervention terms, positive interventions, and a fresh environment build.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 5, 6
