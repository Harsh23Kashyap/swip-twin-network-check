"""Reachability benchmark from arXiv 2603.20505v1 Section 5, with the SWIP (Algorithm 3/4)
and twin-network transformations reimplemented on an explicit ground program.

Every probabilistic choice is a named exogenous fact, so the factual and counterfactual
copies of the twin network share noise exactly, and both methods see the same distribution.
"""
import random
from dataclasses import dataclass, field

import networkx as nx

TRAP_P = 0.1


@dataclass
class Bench:
    n: int
    k: int
    seed: int
    dag: nx.DiGraph
    root: int
    goal: int
    facts: list = field(default_factory=list)   # (prob, atom) independent facts
    ads: list = field(default_factory=list)     # [(prob, atom), ...] annotated disjunction facts
    rules: list = field(default_factory=list)   # (head, [(atom, positive)])


def make_dag(n, k, seed, parents_per_extra=2):
    rng = random.Random(seed)
    tree = nx.random_labeled_tree(n, seed=seed)
    dag = nx.bfs_tree(tree, 0)
    tree_nodes = list(range(n))
    extras = list(range(n, n + k))
    goal = n + k
    for x in extras:
        for parent in rng.sample(tree_nodes, min(parents_per_extra, n)):
            dag.add_edge(parent, x)
        dag.add_edge(x, goal)
    return dag, 0, goal


def build(n, k, seed):
    dag, root, goal = make_dag(n, k, seed)
    b = Bench(n=n, k=k, seed=seed, dag=dag, root=root, goal=goal)
    b.rules.append((f"r({root})", []))
    for x in sorted(dag.nodes):
        children = sorted(dag.successors(x))
        if not children:
            continue
        d = len(children)
        b.ads.append([(1.0 / d, f"ch({x},{c})") for c in children])
        for c in children:
            b.rules.append((f"p({x},{c})", [(f"r({x})", True), (f"trap({x})", False), (f"ch({x},{c})", True)]))
            b.facts.append((TRAP_P, f"u({x},{c})"))
            b.rules.append((f"trap({c})", [(f"p({x},{c})", True), (f"u({x},{c})", True)]))
            b.rules.append((f"r({c})", [(f"p({x},{c})", True)]))
    return b


def derived_atoms(b):
    return {h for h, _ in b.rules}


def _rename(atom, suffix, derived):
    if atom not in derived:
        return atom
    name, rest = atom.split("(", 1)
    return f"{name}_{suffix}({rest}"


def _intervene(rules, interventions):
    """Algorithm 3 on ground rules: drop rules for intervened heads, replace intervened body
    atoms by their fixed truth value (fixed(X) is a 1.0 fact for a positive intervention and
    absent, so false, for a negative one)."""
    out = []
    for head, body in rules:
        if head in interventions:
            continue
        new_body, keep = [], True
        for atom, pos in body:
            if atom in interventions:
                if interventions[atom] != pos:
                    keep = False
                    break
                continue
            new_body.append((atom, pos))
        if keep:
            out.append((head, new_body))
    for atom, value in interventions.items():
        if value:
            out.append((atom, []))
    return out


def swip_program(b, interventions, evidence):
    rules = _intervene(b.rules, interventions)
    return rules, dict(evidence), {}


def twin_program(b, interventions, evidence, evidence_world="e"):
    derived = derived_atoms(b)
    factual = [(_rename(h, "e", derived), [(_rename(a, "e", derived), p) for a, p in body]) for h, body in b.rules]
    cf_int = {_rename(a, "i", derived): v for a, v in interventions.items()}
    counter = [(_rename(h, "i", derived), [(_rename(a, "i", derived), p) for a, p in body]) for h, body in b.rules]
    counter = _intervene(counter, cf_int)
    ev = {_rename(a, evidence_world, derived): v for a, v in evidence.items()}
    qmap = {a: _rename(a, "i", derived) for a in derived}
    return factual + counter, ev, qmap


def to_problog(b, rules, evidence, query):
    lines = [f"{p}::{a}." for p, a in b.facts]
    lines += ["; ".join(f"{p}::{a}" for p, a in ad) + "." for ad in b.ads]
    heads = {h for h, _ in rules}
    for head, body in rules:
        if not body:
            lines.append(f"{head}.")
            continue
        lits = []
        for atom, pos in body:
            lits.append(atom if pos else f"\\+{atom}")
        lines.append(f"{head} :- {', '.join(lits)}.")
    mentioned = set(evidence) | {query} | {a for _, body in rules for a, _ in body}
    exogenous = {a for _, a in b.facts} | {a for ad in b.ads for _, a in ad}
    for atom in sorted(mentioned - heads - exogenous):
        lines.append(f"{atom} :- fail.")
    for atom, value in evidence.items():
        lines.append(f"evidence({atom}, {'true' if value else 'false'}).")
    lines.append(f"query({query}).")
    return "\n".join(lines) + "\n"


def relevant_rules(rules, targets):
    by_head = {}
    for head, body in rules:
        by_head.setdefault(head, []).append(body)
    seen, stack = set(), list(targets)
    while stack:
        a = stack.pop()
        if a in seen:
            continue
        seen.add(a)
        for body in by_head.get(a, []):
            stack.extend(atom for atom, _ in body)
    return [(h, body) for h, body in rules if h in seen], seen


def primal_graph(b, rules, targets):
    rel, atoms = relevant_rules(rules, targets)
    g = nx.Graph()
    g.add_nodes_from(atoms)
    for head, body in rel:
        clique = [head] + [a for a, _ in body]
        for i, x in enumerate(clique):
            for y in clique[i + 1:]:
                if x != y:
                    g.add_edge(x, y)
    for ad in b.ads:
        members = [a for _, a in ad if a in atoms]
        for i, x in enumerate(members):
            for y in members[i + 1:]:
                g.add_edge(x, y)
    return g


def treewidth(g):
    if g.number_of_nodes() == 0:
        return 0
    from networkx.algorithms.approximation import treewidth_min_fill_in
    width, _ = treewidth_min_fill_in(g)
    return width


def widths(b, interventions, evidence):
    query = f"r({b.goal})"
    s_rules, s_ev, _ = swip_program(b, interventions, evidence)
    t_rules, t_ev, qmap = twin_program(b, interventions, evidence)
    ws = treewidth(primal_graph(b, s_rules, [query] + list(s_ev)))
    wt = treewidth(primal_graph(b, t_rules, [qmap[query]] + list(t_ev)))
    return ws, wt


def probability(b, rules, evidence, query):
    from problog import get_evaluatable
    from problog.program import PrologString
    text = to_problog(b, rules, evidence, query)
    result = get_evaluatable("sdd").create_from(PrologString(text)).evaluate()
    return float(next(iter(result.values())))


def probabilities(b, interventions, evidence, mechanism=False):
    """P_SWIP and P_TN; with mechanism=True also TN with the evidence on the counterfactual copy."""
    query = f"r({b.goal})"
    s_rules, s_ev, _ = swip_program(b, interventions, evidence)
    t_rules, t_ev, qmap = twin_program(b, interventions, evidence)
    out = (probability(b, s_rules, s_ev, query), probability(b, t_rules, t_ev, qmap[query]))
    if mechanism:
        m_rules, m_ev, _ = twin_program(b, interventions, evidence, evidence_world="i")
        out += (probability(b, m_rules, m_ev, qmap[query]),)
    return out


def is_descendant(b, node, of):
    return node in nx.descendants(b.dag, of)


def draw_query(b, rng, want_descendant):
    """One negative intervention on a tree node and one negative evidence atom on a tree node,
    as in Section 5; the pair is resampled until it lands in the requested stratum."""
    tree = [v for v in range(b.n) if v != b.root]
    for _ in range(500):
        vi, ve = rng.sample(tree, 2)
        if is_descendant(b, ve, vi) == want_descendant:
            return {f"r({vi})": False}, {f"r({ve})": False}, vi, ve
    return None
