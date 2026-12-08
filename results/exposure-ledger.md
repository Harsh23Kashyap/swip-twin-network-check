# Exposure ledger

What was looked at before the seal, so the sealed cohort stays unseen.

| Date | What | Seeds | Settings | Purpose |
|---|---|---|---|---|
| 2026-12-05 | Smoke test, widths and probabilities | 0 to 4 (widths), 3 (probabilities) | n 10 to 60 | code check |
| 2026-12-05 | Width baseline, results/baseline-dev.json | 0 to 4 | n 20, 40, 60 at k 5; k 1, 10 at n 40 | Fig. 5 ordering |
| 2026-12-05 | Discriminating-power check, results/dev-power.json | 100 to 119 | n 10, k 2 | disagreement rate per stratum |
| 2026-12-05 | Unit tests | 1, 2, 3, 5, 7 and 0 to 2 | n 8 to 20 | correctness |

Sealed evaluation cohort: seeds 1000 to 1047 at n 10, k 2. No seed in that range was run before the seal.
