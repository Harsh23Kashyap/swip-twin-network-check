import os
import random
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import swipbench as sb  # noqa: E402


def test_dag_shape():
    b = sb.build(12, 3, 7)
    assert b.dag.number_of_nodes() == 12 + 3 + 1
    assert all(b.dag.has_edge(x, b.goal) for x in range(12, 15))
    assert sum(1 for _ in b.dag.predecessors(0)) == 0


def test_swip_removes_intervened_rules():
    b = sb.build(8, 2, 1)
    rules, _, _ = sb.swip_program(b, {"r(3)": False}, {})
    assert all(h != "r(3)" for h, _ in rules)
    assert all(a != "r(3)" for _, body in rules for a, _ in body)


def test_twin_shares_exogenous_facts():
    b = sb.build(8, 2, 1)
    rules, ev, qmap = sb.twin_program(b, {"r(3)": False}, {"r(5)": False})
    heads = {h for h, _ in rules}
    assert "r_e(3)" in heads and "r_i(3)" not in heads
    assert list(ev) == ["r_e(5)"]
    assert qmap["r(5)"] == "r_i(5)"


def test_no_intervention_no_evidence_methods_agree():
    b = sb.build(8, 2, 2)
    ps, pt = sb.probabilities(b, {}, {})
    assert ps == pytest.approx(pt, abs=1e-12)


def test_non_descendant_evidence_agrees():
    b = sb.build(10, 2, 3)
    q = sb.draw_query(b, random.Random(5), want_descendant=False)
    ps, pt = sb.probabilities(b, q[0], q[1])
    assert ps == pytest.approx(pt, abs=1e-9)


def test_swip_width_not_above_twin():
    for seed in range(3):
        b = sb.build(20, 3, seed)
        q = sb.draw_query(b, random.Random(seed), want_descendant=False)
        ws, wt = sb.widths(b, q[0], q[1])
        assert ws <= wt


def test_runner_refuses_without_seal(tmp_path):
    import run_extension
    with pytest.raises(SystemExit):
        run_extension.require_seal(str(tmp_path))


def test_runner_refuses_overwrite(tmp_path):
    import run_extension
    out = tmp_path / "x.json"
    out.write_text("{}")
    with pytest.raises(FileExistsError):
        run_extension.write_new(str(out), {"a": 1})
