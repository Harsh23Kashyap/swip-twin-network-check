# Ideas

## Candidates

1. Exact-answer agreement of SWIP and TN, stratified by whether the evidence atom is a descendant of the intervened atom. Cheap (exact inference, seconds per query), and tests the point where Algorithm 4 departs from factual-world conditioning.
2. Width gap as a function of the number of interventions (1 to 5) at fixed size: Theorem 4.2 says the gap is strict for sparse interventions; measure how it shrinks as interventions grow. Cheap, but confirms a proved statement.
3. Exact treewidth (small graphs, exact solver) instead of a heuristic upper bound, to check that the Fig. 5 gap is not an artefact of the decomposer. Needs an exact treewidth tool; not pinned here.
4. Positive interventions (do r(v) true), which the benchmark never uses; the fixed(X) fact path in the code is then exercised.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Kiesel et al. 2023, the twin-network solver the upstream code forks, which defines the reference answer used in candidate 1. The paper under study states correctness (Theorem 4.3) without a numeric comparison, so candidate 1 adds a measurement, not a new method.

## Chosen hypothesis

Candidate 1. Mechanism: SWIP reads the evidence atom in the intervened world. If the evidence atom is not a descendant of the intervened atom, its value is the same in both worlds under shared exogenous facts, so P_SWIP equals P_TN. If it is a descendant, the intervention can change it, so P_SWIP equals the TN answer with evidence moved to the counterfactual copy and generally differs from P_TN.

Distinguishable outcomes: (H1) disagreement only in the descendant stratum, with a rate whose interval excludes 0; (H0) no disagreement in either stratum; (bug) any disagreement in the non-descendant stratum. Mechanism check: in the descendant stratum, P_SWIP equals the TN answer with evidence placed on the counterfactual copy, to 1e-9.
