# Protocol: does SWIP return the twin-network answer when evidence is downstream of the intervention?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-05 before any seed in the evaluation cohort was run. The seal (results/freeze.json) covers this file, the runner, the source module, the tests and the lockfile.

## Question

On the paper's reachability benchmark (arXiv 2603.20505v1, Section 5), does the SWIP answer to P(r(goal) under do(r(v') = false) | r(v) = false) equal the twin-network (TN) answer, and does any disagreement depend on whether v is a descendant of v'?

## Hypothesis

H1: SWIP and TN agree (to 1e-9) in every non-descendant instance and disagree in a share of descendant instances whose Wilson 95% interval excludes 0. Mechanism: SWIP (Algorithm 4 and the upstream single_query) reads the evidence atom in the intervened world, and only descendants of v' can change value between the worlds.

## Data

Generated programs from src/swipbench.py: random labelled tree of 10 nodes rooted at 0, 2 extra nodes each fed by 2 random tree nodes, one goal node fed by both extras; Section 5 schema (trap probability 0.1, uniform annotated disjunction over children) with every probabilistic choice a named exogenous fact. No external data.

## Evaluation cohort

Seeds 1000 to 1047 (48 programs). Per seed, one query in each stratum: a pair (v', v) of distinct non-root tree nodes drawn from random.Random(seed), resampled up to 500 times until v is (descendant stratum) or is not (non-descendant stratum) a descendant of v'. That gives up to 48 queries per stratum. A program with no valid pair in a stratum, or whose evidence has probability 0 so the answer is undefined, is excluded and counted. Development seeds 0 to 4 and 100 to 119 were used before the seal (results/exposure-ledger.md) and are not in the cohort.

## Methods

Exact inference with problog 2.2.6 (sdd backend, PySDD 1.0.7) on three programs per query: SWIP (Algorithm 3: rules for r(v') removed, its body occurrences fixed to false; evidence and query in that program), TN (factual copy with evidence, counterfactual copy intervened and queried, shared exogenous facts), and TN with the evidence placed on the counterfactual copy (mechanism check). Runner: scripts/run_extension.py.

## Control

The TN answer is the reference: it is the method of Kiesel et al. 2023 that the paper compares against, and it conditions the evidence in the factual world as the counterfactual query requires. The non-descendant stratum is the internal control: there the hypothesis predicts zero disagreement, so any disagreement there indicates an error in our transformations.

## Primary endpoint

Disagreement rate in the descendant stratum: share of evaluated descendant queries with |P_SWIP minus P_TN| above 1e-9, with its Wilson 95% interval. Numerical target for H1: interval lower bound above 0, together with 0 disagreements in the non-descendant stratum.

## Analysis plan

- Independent unit: one query. Each program contributes one query per stratum; strata are analysed separately, so no clustering within a stratum.
- Precision floor: Wilson 95% half-width at most 0.16 at the worst case rate 0.5, which needs at least 36 evaluated queries per stratum. The development check excluded 2 of 20 non-descendant queries (inconsistent evidence), so 48 seeds are registered to keep about 43 evaluated. If fewer than 36 are evaluated in a stratum, the result for that stratum is reported as underpowered.
- Discriminating power (development seeds 100 to 119, results/dev-power.json, run before the seal): descendant stratum 13 of 20 disagree (Wilson 95% 0.43 to 0.82), non-descendant stratum 0 of 18 evaluated (2 excluded for inconsistent evidence); largest absolute difference 0.186. At a true rate near 0.65, 36 or more queries give a Wilson lower bound far above 0, and even a rate of 0.15 gives an expected 5 to 7 disagreements, enough to exclude 0. The design can tell H1 from H0 at this cohort size, so it was kept; only the seed count was raised from 40 to 48 for the exclusions.
- Tie (H0): 0 of N disagreements in the descendant stratum; the Wilson upper bound (about 0.08 at N = 43) is then the largest rate consistent with the data.
- Bug: 1 or more disagreements in the non-descendant stratum. Then the primary result is not interpreted; we report it and look for the cause in an amendment.
- Inconclusive: fewer than 36 evaluated queries in either stratum.
- No random seeds beyond the listed program seeds; inference is exact and deterministic.

## Secondary measures

- Mechanism check: count of descendant queries where P_SWIP equals the TN answer with evidence on the counterfactual copy (to 1e-9); H1 predicts all of them.
- Mean and maximum absolute difference |P_SWIP minus P_TN| in each stratum.
- Seconds per query.

## Costs

Development timing: 0.01 to 0.1 s per query at this size. 96 queries times 3 programs: expected under 1 minute of CPU. Run through `prt heavy`.

## Rerun tolerance

Exact inference: a clean rerun in a fresh environment from uv.lock must reproduce every disagree and mechanism_match flag, every count, and every probability to 1e-9. Timings are excluded.

## Failure handling

The runner refuses to start on a broken seal and never overwrites results/extension or results/extension-results.json. A crash or an exception is kept in the row (excluded with its message) and in progress.jsonl; a failed run directory is kept, and any correction is AMENDMENT-1.md with a new run directory.

## Validation scope

A separate validator, written later by a different agent, recomputes both counts and intervals from results/extension/rows.json and re-derives the stratum of each (v', v) pair from the generator, without importing scripts/run_extension.py. It covers this benchmark at n = 10, k = 2 with one negative intervention and one negative evidence atom only.

## Unrun

- The extension itself (this protocol). Command: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -W ignore ./scripts/run_extension.py`
- Larger programs, multiple evidence and intervention terms, positive interventions.
- The paper's absolute widths (aspmc flow-cutter, Linux only) and the Fig. 6 timings.
