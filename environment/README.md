# Environment

Requires uv and Python 3.12 (uv downloads it if missing).

```
cd environment
uv sync --python 3.12 --frozen
.venv/bin/python -m pytest ../tests -q
```

All pins are in pyproject.toml and uv.lock. No compiled solvers outside the PySDD wheel are needed; the upstream aspmc path is not used.
