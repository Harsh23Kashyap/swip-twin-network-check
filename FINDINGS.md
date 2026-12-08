# Findings: SWIP and the twin network when evidence sits below the intervention

Paper: Habib, Belle, He, "Efficient Counterfactual Reasoning in ProbLog via Single World Intervention Programs", arXiv 2603.20505v1. Code read: https://github.com/EVIEHub/swip at commit 8d4b799 (MIT).

## Primary result

On the paper's Section 5 reachability benchmark, rebuilt at a small size (10 tree nodes, 2 extra nodes, one goal node), we asked for P(r(goal) under do(r(v') = false) | r(v) = false) with exact inference. When the evidence node v is a descendant of the intervened node v', the SWIP answer differs from the twin-network answer (difference above 1e-9) in 38 of 48 queries. That is a rate of 0.79, Wilson 95% interval 0.66 to 0.88. Label: actual local execution, with separately implemented local validation and a clean rerun.

## Control beside it

When v is not a descendant of v', SWIP and the twin network agree in 44 of 44 evaluated queries (0 disagreements, Wilson 95% interval 0 to 0.08). 4 of 48 programs in this stratum were excluded because the evidence had probability 0 (InconsistentEvidenceError), as the protocol registered in advance. Both strata are above the precision floor of 36 evaluated queries, so the result is not inconclusive under the protocol.

## Mechanism

In 48 of 48 descendant queries and 44 of 44 non-descendant queries, the SWIP answer equals a twin network that places the evidence on the counterfactual copy instead of the factual copy (to 1e-9). So the gap comes from where the evidence is read: Algorithm 4, and single_query in the upstream code, attach the evidence to the post-intervention atom. A counterfactual query conditions the evidence in the factual world. Only descendants of v' can take different values in the two worlds, which is why the control stratum shows no gap.

Size of the gap: mean |P_SWIP minus P_TN| is 0.0177 in the descendant stratum (largest 0.1746) and 0 in the non-descendant stratum. Mean time per query was 0.033 s (descendant) and 0.036 s (non-descendant).

## How this relates to the paper

We read this as a difference in setup. The paper's correctness result (Theorem 4.3) is stated under its own assumptions, and its experiments report treewidth and compile time, not query probabilities. We read 10 of 25 pages at quick depth and did not check whether the theorem's assumptions rule out evidence on a descendant of the intervened atom. Our reference is the twin network of Kiesel et al. 2023 with evidence in the factual copy. Under that reference, the two methods match exactly when the evidence is not downstream of the intervention, and they differ often when it is.

## Baseline

Before the extension we checked the Fig. 5 width ordering on a development slice (tree sizes 20 to 60, 1 to 10 extra nodes). SWIP width was at most the twin-network width in 25 of 25 instances, strictly lower in 15 of 25, and the mean was lower in 5 of 5 settings. Our widths (4 to 9) use a different measure from the paper (min-fill-in on the primal graph of the ground rules, not aspmc's CNF with flow-cutter), so only the ordering is comparable.

## Checks

- Protocol sealed before the cohort ran (seeds 1000 to 1047); 6 of 6 sealed file hashes matched at run time. No amendment.
- A separate validator that imports no producer code passed 25 of 25 checks and rejected 6 of 6 corrupted inputs. It recomputes counts, rates and intervals and re-derives every (v', v) pair and its stratum. It does not recompute the probabilities.
- A clean rerun in the same locked environment reproduced 96 of 96 rows (flags exact, probabilities to 1e-9). It was not a fresh environment build.

## What failed

- The upstream inference stack does not run on macOS arm64: the aspmc 1.1.1 wheel ships flow-cutter and sharpSAT-td as Linux x86-64 binaries only. We reimplemented the generator, SWIP (Algorithm 3) and the twin network on an explicit ground program and used pip problog 2.2.6 with PySDD 1.0.7 instead.
- Nothing failed in the extension run itself (exit 0, 96 of 96 rows).

## Limits

- One benchmark at one small size (10 tree nodes, 2 extra nodes), one negative intervention and one negative evidence atom per query. The paper's benchmark goes to 200 nodes and up to 5 of each.
- The number of extra nodes feeding each other node (2) is our choice; the paper does not state it.
- The generator and both transformations are our reimplementation from the paper's text and the upstream code, not the upstream code run as is.
- The disagreement rate depends on how often a descendant evidence atom changes value, so 0.79 is specific to this generator and size.

## Unrun

- The paper's absolute widths and the Fig. 6 timings (aspmc flow-cutter and sharpSAT-td are Linux only; the paper used a Xeon cluster).
- Larger programs, several evidence and intervention terms, and positive interventions.
- A fresh environment build from environment/uv.lock for the rerun.
