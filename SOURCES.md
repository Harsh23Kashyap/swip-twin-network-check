# Sources

All checked 2026-12-05.

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Paper: Habib, Belle, He, "Efficient Counterfactual Reasoning in ProbLog via Single World Intervention Programs" | https://arxiv.org/abs/2603.20505v1 | arXiv v1, PDF sha256 3e32b3322c11fa201103faf8874b4c195490c9c3c2715ac77ac11f9dcb575957 | arXiv non-exclusive distribution (not reused verbatim) | Method, experiment design, reported results |
| Paper LaTeX source bundle | https://arxiv.org/e-print/2603.20505v1 | v1 | as above | Reading the text and figure files (Fig. 5, Fig. 6) |
| SWIP code | https://github.com/EVIEHub/swip | 8d4b799b6ef9db3272fc0cf3b0d0875cccaae92b | MIT, Copyright 2023 Rafael Kiesel | SWIFT transformation and query path |
| aspmc wheel | https://pypi.org/project/aspmc/1.1.1/ | 1.1.1, sha256 da87548d20c95ad8be01385e4abd944c9b64143d1a7a4e63e6c626f277b11dba | per bundled component LICENSE files | Checked bundled binaries (Linux x86-64 only); not installed |
| PySDD | https://pypi.org/project/PySDD/ | 1.0.7 | Apache 2.0 | Planned SDD compiler for exact inference |
| ProbLog | https://pypi.org/project/problog/ | 2.3.0 on PyPI (paper used 2.2) | license not read yet | Planned inference engine |
| Kiesel et al. 2023, "What if? in Probabilistic Logic Programming" (title quoted from the bib entry) (cited as the twin-network baseline and benchmark design) | cited in the paper's references | not downloaded | not read | Origin of the benchmark and baseline; to be read in the next stage |
| Candidate: DeepSWIP | https://arxiv.org/abs/2606.20526v2 | v2 | not applicable | Gate check only; code URL https://github.com/saibib/deep_SWIP returned 404 |
| Candidate: Used Car Salesbots | https://arxiv.org/abs/2605.31445v2 | v2 | not applicable | Gate check only |
| University profile | https://www.research.ed.ac.uk/en/persons/vaishak-belle | page as of check date | not applicable | Title, affiliation |
| Personal papers list | https://www.vaishakbelle.org/papers/ | page as of check date | not applicable | Venue of candidates |

## Added at stages 4 to 8

- problog 2.2.6 (PyPI, Apache 2.0): exact inference, sdd backend. Pinned in environment/uv.lock.
- networkx 3.4.2 (PyPI, BSD 3-Clause): random labelled trees and the min-fill-in treewidth heuristic.
- Kiesel, Rückschloß, Weitkämper 2023, "What if in Probabilistic Logic Programming", cited by the paper as the twin-network method; used as the reference answer. Not read beyond the paper's description and the upstream code.
