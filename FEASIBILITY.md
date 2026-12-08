# Feasibility

Checked 2026-12-05 on an Apple arm64 laptop, CPU only.

- Python 3.12.13 (uv-managed), uv 0.11.31.
- Install used: `cd environment && uv lock --python 3.12 && uv sync --python 3.12`. Lockfile: environment/uv.lock; pins in environment/pyproject.toml: problog 2.2.6, PySDD 1.0.7, networkx 3.4.2, numpy 2.2.6, pytest 8.3.5.
- Upstream code: https://github.com/EVIEHub/swip at 8d4b799b6ef9db3272fc0cf3b0d0875cccaae92b (MIT), read only, kept in private/upstream. Not run: its aspmc 1.1.1 dependency bundles Linux x86-64 binaries only.
- Paper: arXiv 2603.20505v1, PDF sha256 3e32b3322c11fa201103faf8874b4c195490c9c3c2715ac77ac11f9dcb575957.
- Preflight: a 3-line ProbLog program with evidence evaluated through the sdd backend returned 0.3, the hand-computed value. Width baseline over 25 instances finished in under a second of compute per instance. Exact inference at n = 10, k = 2 took 0.01 to 0.1 s per query in the smoke test.
- Data: generated; no download.
