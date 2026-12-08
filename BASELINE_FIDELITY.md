# Baseline fidelity: unfolded treewidth, SWIP vs twin network

Written 2026-12-05 before the baseline ran. Results appended under Verdict after the run.

## Reported

Paper arXiv 2603.20505v1, Section 5.1, Fig. 5 (file tree_widths.png in the arXiv source). Left panel: unfolded treewidth against tree size 20 to 200; the SWIP curve sits below the twin network (TN) curve at every plotted size (read from the figure: about 54 vs 65 at size 20). Right panel: against folded treewidth 1 to 25; SWIP below TN at every point (about 11 vs 15 at folded treewidth 1, about 51 vs 60 at 10). Theorem 4.2 states SWIP treewidth is never larger than TN treewidth. The authors release no width logs or outputs, so this baseline is a fresh run, not a released-output replay.

## Ours

- Generator written from the Section 5 text and Fig. 4: random labelled tree of n nodes rooted at 0 (networkx 3.4.2), k extra nodes each fed by 2 random tree nodes (the paper does not state this count; 2 is our choice), one goal node fed by all k extras. Section 5 schema with every probabilistic choice written as a named exogenous fact, so the two copies of the twin network share noise.
- SWIP (Algorithm 3) and TN reimplemented on the ground program in src/swipbench.py; upstream code (MIT) was read, not copied.
- Width measure: networkx treewidth_min_fill_in on the primal graph of the ground rules relevant to the query and evidence. The paper used aspmc's CNF encoding and flow-cutter with a 1 s timeout. Absolute widths are therefore not comparable; only the ordering is.
- Development slice: seeds 0 to 4, sizes n in {20, 40, 60} at k = 5, and k in {1, 5, 10} at n = 40, one negative intervention and one negative evidence atom on tree nodes. 25 instances (n = 40, k = 5 is shared). The paper's size range to 200 and up to 5 evidence and 5 intervention terms are not run here.
- Compilation and inference timings (Fig. 6) are out of scope.

## Tolerance

Stated before running. Pass if (a) SWIP width is at most TN width in 25 of 25 instances (Theorem 4.2), and (b) the mean SWIP width is strictly below the mean TN width in each of the 5 settings, so the Fig. 5 ordering holds per point. Absolute values are not compared. Any instance with SWIP width above TN width is a failure of fidelity and is reported, not dropped.

## Verdict

Within tolerance. Run 2026-12-05, actual local execution, results/baseline-dev.json (log results/baseline-dev.log), development slice only.

- (a) SWIP width at most TN width in 25 of 25 instances; strictly smaller in 15 of 25, equal in 10 of 25.
- (b) Mean width, SWIP vs TN, per setting: n 20 k 5: 5.6 vs 6.4; n 40 k 5: 5.4 vs 6.4; n 60 k 5: 5.0 vs 5.6; n 40 k 1: 4.0 vs 4.6; n 40 k 10: 7.2 vs 7.8 (5 instances each). Ordered in 5 of 5 settings.
- Limit: our widths are 4 to 9, far below the paper's 11 to 234, because the measure is the primal graph of the ground rules and not aspmc's CNF with cycle unfolding. The gap here is under 1 width unit on average, smaller than the paper's. This confirms the direction of Theorem 4.2 on this generator, not the size of the Fig. 5 gap.
