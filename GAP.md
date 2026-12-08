# Gap: SWIP counterfactuals in ProbLog (arXiv 2603.20505v1)

## Demonstrated

- The paper replaces the twin network (TN) of Kiesel et al. 2023 with a single world intervention program (SWIP): rules for intervened atoms are deleted, body occurrences are replaced by a fixed(X) atom, and evidence and query are evaluated in that one program (Algorithms 3 and 4).
- Theorems 4.1 and 4.2: SWIP size and treewidth are never larger than TN's. Theorem 4.3: correctness under unique supported models and a faithful SCM encoding.
- Evidence: synthetic reachability programs from random DAGs (Section 5, Fig. 4), up to 5 negative evidence atoms and up to 5 negative interventions, query on the goal node. Fig. 5 shows lower unfolded treewidth for SWIP at tree sizes 20 to 200 and folded treewidth 1 to 25. Fig. 6 shows lower mean compilation time; the text reports about 65% of the baseline runtime. Hardware: Xeon cluster, ProbLog 2.2, sharpSAT-td, 1800 s limit.
- The paper reports no table of exact query probabilities comparing SWIP with TN on the benchmark.

## Reproducible here

- The width ordering of Fig. 5 on a reimplemented generator and transformations, at tree sizes 20 to 60 and k in {1, 5, 10}: done on a development slice (BASELINE_FIDELITY.md, 25 of 25 instances ordered).
- Exact probabilities from both programs with pip problog 2.2.6 and PySDD 1.0.7 on small DAGs (n = 10, k = 2), in under a second per query.
- Not reproducible here: the paper's absolute widths (aspmc's Linux-only flow-cutter) and the Fig. 6 timings (cluster hardware, sharpSAT-td).

## Weakness

Algorithm 4 adds the evidence to the intervened program, and the upstream code does the same (single_query in counterfactuals/swip_counterfactualprogram.py: obs(name) is linked to the post-intervention atom). A counterfactual query P(phi under do(X) | e) conditions e on the factual world. When an evidence atom is a descendant of an intervened atom, its factual and post-intervention values can differ, so the two programs can return different numbers. When the evidence atom is not a descendant, both values coincide under shared noise and the answers should match. The paper's benchmark samples evidence and intervention nodes at random, and its correctness evidence is the proof, not a numeric comparison, so this case is untested in the reported experiments. Development check (results/dev-power.json, seeds 100 to 119, n = 10, k = 2): 13 of 20 descendant queries disagree and 0 of 18 evaluated non-descendant queries do. This is a development slice, not the sealed result.

## Prior work

- Kiesel et al. 2023 (twin-network counterfactuals in ProbLog; the upstream repository is a fork of that solver) evaluate evidence in the factual copy, which is the reference answer here.
- Richardson and Robins 2013 (single world intervention graphs) is the framework the paper adapts (cited in its Section 1). We did not read it at quick depth, so we make no claim about which evidence placements it covers.
- No later work checked (quick depth, no search).

## Outcomes

- Useful: the non-descendant stratum agrees in every evaluated instance, and the descendant stratum disagrees in a rate whose 95% interval excludes 0. That locates the boundary of Algorithm 4's correctness on the paper's own benchmark.
- Tie: both strata agree in every instance (disagreement upper bound below the precision floor). Then SWIP matches TN on this benchmark and the concern does not bite at this scale.
- Failure of our setup: any disagreement in the non-descendant stratum, which would point to a bug in our transformations, not in the paper.
