# Substance

## What an expert learns

On the paper's reachability benchmark at 10 tree nodes, SWIP matches the factual-evidence twin network in 44 of 44 queries when the evidence is not downstream of the intervention, but differs in 38 of 48 when it is, and in every case it equals a twin network that reads the evidence in the intervened world.

## Strongest objection

The paper may intend Algorithm 4 for queries where the evidence is not a descendant of the intervened atom, or Theorem 4.3's assumptions may exclude this case; we read 10 of 25 pages and did not settle that. If so, the result marks the scope of the method rather than a gap in it. A second objection: the generator and both transformations are our reimplementation, not the upstream code, so a reader has to trust that our SWIP follows Algorithm 3. The control (0 of 44 disagreements) and the mechanism check (48 of 48 matches) argue for that, but neither replaces running the upstream solver on Linux.

## Auditor verdict

Accept. Audited 2026-12-06. All 14 claims trace to their evidence files, and the counts, rates, Wilson intervals and baseline widths recompute from results/extension/rows.json and results/baseline-dev.json. The result is narrow but real: one size (10 tree nodes), one evidence and one intervention atom, a reimplementation rather than the upstream solver. The objection above stays open and is stated on the site (C13, C14) and in the email. One wording note: C5's 0.036 s is the mean over all 48 attempted non-descendant queries; over the 44 evaluated it is 0.0385 s.
