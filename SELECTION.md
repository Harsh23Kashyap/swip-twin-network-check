# Paper selection: Vaishak Belle (University of Edinburgh)

Checked 2026-12-05. Speed-first rule: up to 2 candidates, take the first that passes the feasibility gate; if neither passes, up to 2 more. Three candidates were examined; the third passed.

Gate: CPU-only Apple laptop (arm64 macOS), free tools, pip or npm code, public data, primary experiment plus its clean rerun under about 30 minutes, at a scale where the effect still shows.

## Candidate 1: DeepSWIP: Quotient-WMC Counterfactuals for Neural Probabilistic Logic Programs

- Venue and year: NeSy 2026 (per the personal papers page); arXiv 2606.20526v2
- Authors: Saimun Habib, Vaishak Belle, Fengxiang He. Belle is second author. Affiliation not re-read from the PDF (gate failed before that step).
- Open access: https://arxiv.org/abs/2606.20526
- Code: the abstract names https://github.com/saibib/deep_SWIP. Checked 2026-12-05: HTTP 404, and no such repository is listed among the account's public repositories. License: cannot be read.
- Data: MPI3D and a SUMO traffic experiment.
- Gate: FAIL on artifact (code not public). Not scored.

## Candidate 2: Used Car Salesbots? Honesty and Credulity of LLMs as Bargaining Agents under Partial Information

- Venue and year: Findings of EACL 2027 (per the personal papers page); arXiv 2605.31445v2
- Authors: Antonio Valerio Miceli-Barone, Vaishak Belle, Shay B. Cohen. Belle is second author.
- Open access: https://arxiv.org/abs/2605.31445
- Gate: FAIL on compute fit. The primary results are LLM bargaining dialogues across many scenarios plus fine-tuning an 8B model; hundreds of local LLM generations do not fit the 30 minute budget on a CPU. Code and license not checked further. Not scored.

## Candidate 3: Efficient Counterfactual Reasoning in ProbLog via Single World Intervention Programs

- Venue and year: arXiv 2603.20505v1 (20 March 2026), Cambridge TLP template; the personal papers page lists the workshop version at the ICML 2026 Workshop "Philosophy Meets Machine Learning".
- Authors and affiliations (from the paper): Saimun Habib (University of Edinburgh; The MITRE Corporation), Vaishak Belle (University of Edinburgh), Fengxiang He (University of Edinburgh). Belle is second author, with an Edinburgh affiliation in the author block.
- Open access: https://arxiv.org/abs/2603.20505
- Code: https://github.com/EVIEHub/swip at commit 8d4b799b6ef9db3272fc0cf3b0d0875cccaae92b (named in the abstract). LICENCE file read: MIT, "Copyright © 2023 Rafael Kiesel" (the repository is a fork of Kiesel's counterfactual solver); setup.py also declares MIT.
- Dependencies: aspmc 1.1.1 (pip wheel, py3-none-any) and PySDD 1.0.7 (Apache 2.0, macOS arm64 wheels exist). The aspmc wheel bundles its tree decomposer (flow_cutter_pace17) and knowledge compilers (sharpSAT-td, d4) as Linux x86-64 ELF binaries only; checked with `file` on the extracted wheel.
- Data: synthetic reachability programs generated from random DAGs (paper Section 5, Fig. 4), following Kiesel et al. 2023. No dataset download; no data license needed. The generator script is not in the repository and must be written from the paper's description.
- Gate:
  - Authorship: PASS
  - Access: PASS (arXiv)
  - Artifact: PASS with a port. Upstream code is MIT and the transformation (Algorithm 3, SWIFT) is about 45 lines (single_query, lines 1041 to 1114) in counterfactuals/swip_counterfactualprogram.py; the upstream inference path cannot run natively on macOS arm64 because the bundled flow-cutter and sharpSAT-td are Linux binaries, and building them is a compile-from-source step to avoid. Plan: keep the MIT transformation logic with its notice, run inference through the pip `problog` package with PySDD (the paper used ProbLog 2.2), and compute unfolded treewidth with a networkx heuristic decomposer. That makes the treewidth numbers a separately implemented measurement, not the paper's decomposer.
  - Data: PASS (synthetic, generator described in Section 5)
  - Compute fit: PASS at reduced scale. The paper's primary structural result (Fig. 5, unfolded treewidth of SWIP vs Twin Network programs) is a count on the program graph, not a timing study. At tree sizes 20 to 60 and folded treewidth 1 to 10, the paper's curves already separate (about 54 vs 65 at size 20; about 11 vs 15 at folded treewidth 1, read from the figure). Estimated well under 15 minutes per run on a laptop CPU. The timing result (Fig. 6, 1800 s per-query limit on a Xeon cluster) is out of scope.
  - Scale: the gap grows with size (Fig. 5 left shows the largest gap above size 130); the small scale shows a smaller, still visible gap.
- Substance scores:
  - Scientific value 30: 20. Counterfactual inference in ProbLog with a single-world transformation; correctness is proved, and the measurable claim is structural.
  - Centrality 25: 22. Probabilistic logic programming, weighted model counting and causality are core to Belle's work; he is a co-author.
  - Headroom 20: 15. The evidence step (Algorithm 4) conditions in the single intervened world; whether that matches the twin-network answer when evidence sits on descendants of the intervened atom is a checkable question. The paper reports no exact-probability agreement table between the two methods.
  - Scale invariance 15: 9. The treewidth gap at small sizes is smaller than at large sizes.
  - Application and fit 10: 8. pip code, synthetic data, CPU only.
  - Total: 74 of 100.

## Chosen paper

Chosen paper: Efficient Counterfactual Reasoning in ProbLog via Single World Intervention Programs (Habib, Belle, He; arXiv 2603.20505v1). It is the first of three examined candidates to pass the gate: candidate 1 has no public code and candidate 2 needs LLM generation at a scale that does not fit. Its passing depends on the port described above; a fourth candidate was not examined.
