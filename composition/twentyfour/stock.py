"""Search the named Plan 29 demand in the signed single-factor splitting grammar."""

import json
from collections import Counter, deque
from functools import cache
from itertools import combinations, permutations, product
from time import perf_counter
from types import SimpleNamespace

from ..twentythree import stock as prior


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def orient(fs):
    for a, b in product((1, -1), repeat=2):
        yield tuple(tuple(s * x for x in v) for v, s in zip(fs, (a, b, a * b)))


def support(f):
    return sum(1 << j for j, x in enumerate(f) if x)


@cache
def graph():
    vertices = sorted(
        tuple(sum(s * int(i == a) for s, a in zip(signs, ids)) for i in range(9))
        for k in (1, 2)
        for ids in combinations(range(9), k)
        for signs in product((1, -1), repeat=k)
    )
    legal = set(vertices)
    near = {
        x: [y for y in vertices if sub(x, y) in legal and support(x) != support(y)]
        for x in vertices
    }
    dist = {}
    for v in vertices:
        d = dist[v] = {v: 0}
        queue = deque([v])
        while queue:
            x = queue.popleft()
            for y in near[x]:
                if y not in d:
                    queue.append(y)
                    d[y] = d[x] + 1
        assert len(d) == len(vertices)
    branches = [(v, left_factor, sub(v, left_factor)) for v in vertices for left_factor in near[v]]
    return vertices, near, dist, branches


def distance(x, y):
    d = graph()[2]
    return sum(d[u][v] for u, v in zip(x, y))


@cache
def branch(x, y, z, split):
    vertices, near, d, branches = graph()
    opt = branches if split else ((a, a, a) for a in vertices)
    return min((d[x][a] + d[y][b] + d[z][c], a, b, c) for a, b, c in opt)


def sharing(x, y, z):
    opts = []
    for a, b, i in product(orient(y), orient(z), range(3)):
        plan = [branch(x[j], a[j], b[j], j == i) for j in range(3)]
        opts.append((1 + sum(v[0] for v in plan), i, a, b, plan))
    return min(opts)


def replace(fs, i, y):
    return fs[:i] + (y,) + fs[i + 1 :]


def step_paths(x, y):
    _, near, d, _ = graph()
    if x == y:
        yield ()
        return
    for i in range(3):
        for v in near[x[i]]:
            if d[v][y[i]] + 1 != d[x[i]][y[i]]:
                continue
            left = replace(x, i, v)
            right = replace(x, i, sub(x[i], v))
            for tail in step_paths(left, y):
                yield ((x, left, right), *tail)


@cache
def dictionary():
    from u3_compiler import compile_columns

    return {tuple(v.factor_support_masks): i for i, v in enumerate(compile_columns())}


@cache
def wire(fs):
    from u3_plan18_cover import witness_from_rank_one
    from u3_plan28_catalog import MatrixFormat, RankOneTerm, Z

    return witness_from_rank_one(
        dictionary()[tuple(map(support, fs))],
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), fs),
    )


def zero(required, produced, ordinal):
    from plan17_records import term_sum
    from plan28_bridge_records import BridgeNode
    from u3_branch import stable_digest

    assert term_sum(required) == term_sum(produced)
    uid = stable_digest(
        dict(
            split_inputs=[v.term_sha256 for v in required],
            split_outputs=[v.term_sha256 for v in produced],
        )
    )
    return BridgeNode.create(
        operation_id=uid,
        role="zero_relation",
        required_terms=required,
        produced_terms=produced,
        execution_ordinal=ordinal,
        interface_width=1,
    )


def replay(steps, initial, interface):
    from u3_plan29_focus import _simulate_order

    s = initial.copy()
    seen = []
    for node in steps:
        assert Counter(node.required_terms) <= s
        s.subtract(node.required_terms)
        s.update(node.produced_terms)
        assert min(s.values()) >= 0 and max(prior.columns(s).values()) <= 1
        assert s.total() <= int(interface["peak_ceiling"])
        assert all(
            w.term_sha256 not in interface["sealed_anchor_witness_ids"]
            and w.term_sha256 != interface["protected_m_witness_id"]
            for w in node.required_terms
        )
        seen.append(s.total())
    ok, peak, _ = _simulate_order(tuple(initial.elements()), steps)
    assert (
        ok
        and max(seen) == peak
        and prior.active(prior.envelope(steps), initial) == (True, True, peak)
    )
    return seen, prior.guards(steps, interface)


def individual(initial, sources, goal, interface, tail):
    d = min(distance(x.factors, g) for x in sources for g in orient(goal.factors))
    direct = sum(
        all(graph()[2][u][v] <= 1 for u, v in zip(x.factors, g))
        for x in sources
        for g in orient(goal.factors)
    )
    occupied = set(w.support_masks for w in initial)
    seen = Counter()
    witness = None
    for x, g in product(sources, orient(goal.factors)):
        if distance(x.factors, g) != d:
            continue
        for seq in step_paths(x.factors, g):
            seen["tested"] += 1
            live = occupied.copy()
            for u, left_factor, r in seq:
                key, left, right = [tuple(map(support, v)) for v in (u, left_factor, r)]
                live.remove(key)
                if left in live or right in live or left == right:
                    break
                live.update((left, right))
            else:
                seen["column_safe"] += 1
                if witness:
                    continue
                steps = []
                for i, (u, left_factor, r) in enumerate(seq):
                    lhs = x if i == 0 else wire(u)
                    rhs = goal if i + 1 == len(seq) else wire(left_factor)
                    steps.append(zero([lhs], [rhs, wire(r)], i))
                from u3_plan29_focus import _simulate_order

                if not _simulate_order(tuple(initial.elements()), steps + tail)[0]:
                    continue
                prod = [goal] + [wire(r) for _, _, r in seq]
                joint = zero([x], prod, 0)
                heights, guards = replay(steps + tail, initial, interface)
                fused, guard2 = replay([joint] + tail, initial, interface)
                assert guards == guard2 and heights[-1] == fused[-1]
                witness = dict(
                    source=x.to_data(),
                    outputs=[w.to_data() for w in prod],
                    path=[step.to_data() for step in steps],
                    fused=fused,
                    heights=heights,
                    guards=guards,
                )
    assert witness, (goal.term_sha256, d, seen)
    return dict(goal=goal.term_sha256, direct=direct, minimum=d, counts=seen, witness=witness)


def controls(nodes, interface, initial, primitives):
    from u3_plan29_focus import _primitive_bridge_node, _simulate_order
    from u3_plan29_shell import _witness

    log = []
    for raw in primitives:
        q = SimpleNamespace(
            primitive_id=raw["primitive_id"],
            provenance_ids=raw["provenance_ids"],
            required_terms=tuple(map(_witness, raw["required_terms"])),
            produced_terms=tuple(map(_witness, raw["produced_terms"])),
        )
        word = (*nodes, _primitive_bridge_node(q, 3))
        guards = prior.guards(word, interface)
        hist = Counter()
        for order in permutations(word):
            prof = prior.envelope(order)
            dep, safe, peak = prior.active(prof, initial)
            ok, top, _ = _simulate_order(tuple(initial.elements()), order)
            assert ok == (dep and safe) and (not ok or peak == top)
            hist[prof[1].total() - (initial & prof[1]).total()] += 1
        log.append([q.primitive_id, guards, sorted(hist.items())])
    return log


def search(t, nodes, initial, interface, primitives):
    sources = [
        x
        for x in initial
        if x.term_sha256 not in interface["sealed_anchor_witness_ids"]
        and x.term_sha256 != interface["protected_m_witness_id"]
    ]
    target, forward, back, old = nodes
    assert old.role == "zero_relation"
    assert (
        forward.required_terms == back.produced_terms
        and forward.produced_terms == back.required_terms
    )
    assert target.required_terms[0].term_sha256.startswith("c056b44")
    goals = [
        old.required_terms[0],
        target.required_terms[0],
        forward.required_terms[0],
        interface["r2_witness"],
    ]
    rows = [
        individual(initial, sources, v, interface, [old] if i == 0 else [target] if i == 1 else [])
        for i, v in enumerate(goals)
    ]
    pairs = []
    for y, z in combinations(goals, 2):
        independent = min(
            (distance(x.factors, a) + distance(w.factors, b), x.term_sha256, w.term_sha256)
            for x, w in permutations(sources, 2)
            for a, b in product(orient(y.factors), orient(z.factors))
        )
        shared = min((sharing(x.factors, y.factors, z.factors), x.term_sha256) for x in sources)
        pairs.append(dict(y=y.term_sha256, z=z.term_sha256, independent=independent, shared=shared))
    return dict(
        trial=t["trial_id"],
        initial=initial.total(),
        sources=len(sources),
        individual=rows,
        pairs=pairs,
        shared=shared_program(sources, initial, interface, nodes),
        controls=controls(nodes[:-1], interface, initial, primitives),
        ceiling=interface["peak_ceiling"],
    )


def run(times, inputs):
    from u3_plan29_host_relations import _selector_lift_services

    t0 = perf_counter()
    binding, interfaces, t, nodes, initial, _, _, interface = prior.setup()
    assert prior.selector(binding, interfaces, t, nodes)
    raw = json.loads((prior.PRIOR.parent / "plan29" / "plan29.json").read_text())
    times["binding"] = perf_counter() - t0
    t0 = perf_counter()
    out = search(t, nodes, initial, interface, raw["shell"]["primitives"])
    times["search"] = perf_counter() - t0
    sources = [
        x
        for x in initial
        if x.term_sha256 not in interface["sealed_anchor_witness_ids"]
        and x.term_sha256 != interface["protected_m_witness_id"]
    ]
    t0 = perf_counter()
    out["retained_pair"] = retained_pair(sources, nodes[0], nodes[1], interface["r2_witness"])
    out["at_33"] = restored_pair(nodes, initial, interface)
    times["retained_pair"] = perf_counter() - t0
    t0 = perf_counter()
    s = prior.shelf()
    assert {v.service_id for v in s} == set(binding.document["handoff"]["service_ids"])
    _, allowed = _selector_lift_services(binding, interfaces, t["selector_ids"][0])
    pool = [v for v in s if v.service_id in allowed]
    holes = [prior.envelope(order)[1] - initial for order in permutations(nodes)]
    minima = [
        m for i, m in enumerate(holes) if m not in holes[:i] and not any(y < m for y in holes)
    ]
    (shared,) = set.intersection(*map(set, minima))
    assert not any(shared in v.operation.produced_terms for v in s)
    out["control"] = prior.scan(pool, nodes, initial, interface, minima)
    assert out["control"]["counts"]["covered"] == 0
    times["full_service_control"] = perf_counter() - t0
    return out


def shared_program(sources, initial, interface, nodes):
    from u3_plan29_focus import _simulate_order

    target, forward, back, old = nodes
    y, z = target.required_terms[0], interface["r2_witness"]
    (cost, i, a, b, plan), _, source = min(
        (sharing(x.factors, y.factors, z.factors), x.term_sha256, x) for x in sources
    )
    h, left_factor, r = tuple(zip(*[q[1:] for q in plan]))

    def entry(v):
        return y if v == a else z if v == b else source if v == source.factors else wire(v)

    counts = Counter()
    witness = None
    for pre, left, right in product(
        step_paths(source.factors, h), step_paths(left_factor, a), step_paths(r, b)
    ):
        seq = pre + ((h, left_factor, r),) + left + right
        assert len(seq) == cost
        steps = [zero([entry(u)], [entry(s), entry(t)], j) for j, (u, s, t) in enumerate(seq)]
        counts["tried"] += 1
        path = [*steps, target]
        ok, peak, _ = _simulate_order(tuple(initial.elements()), path)
        if not ok or peak > interface["peak_ceiling"]:
            continue
        heights, guards = replay(path, initial, interface)
        if not all(guards.values()):
            continue
        counts["success"] += 1
        if witness:
            continue
        supplied = prior.envelope(steps)[0]
        assert supplied[source] == -1 and supplied[y] == supplied[z] == 1
        joint = zero([source], tuple((+supplied).elements()), 0)
        fused, guard2 = replay([joint, target], initial, interface)
        assert guard2 == guards and fused[-1] == heights[-1]
        failed = Counter()
        for order in permutations((joint, target, forward, back)):
            profile = prior.envelope(order)
            dep, safe, top = prior.active(profile, initial)
            ok, cap, _ = _simulate_order(tuple(initial.elements()), order)
            assert ok == (dep and safe) and (not ok or top == cap)
            failed[profile[1].total() - (initial & profile[1]).total()] += 1
        # The old zero relation can never precede this target without a
        # transient occupation of the same column at the two output steps.
        common = set(w.column for w in old.produced_terms) & set(
            w.column for w in target.produced_terms
        )
        assert len(common) == 1
        witness = dict(
            source=source.term_sha256,
            steps=[step.to_data() for step in steps],
            joint=joint.to_data(),
            fused=fused,
            heights=heights,
            guards=guards,
            target=target.to_data(),
            with_inverse=sorted(failed.items()),
            collision=sorted(common),
        )
    assert witness
    return dict(counts=counts, cost=cost, witness=witness)


def retained_pair(sources, target, forward, r2):
    """Minimum relaxed subtree costs when both fixed directions must be used."""
    y = target.required_terms[0].factors
    z = r2.factors
    p = forward.required_terms[0].factors
    q = forward.produced_terms[1].factors
    V, E, d, B = graph()
    idx = {a: i for i, a in enumerate(V)}
    edges = [tuple(map(idx.get, r)) for r in B]
    J = [[idx[h] for h in E[x]] for x in V]
    stock = [s.factors for s in sources]

    @cache
    def leaf(y):
        return tuple(d[x][y] for x in V)

    @cache
    def merge(a, b, split):
        # First price every fork at its parent. Then take the minimum including
        # an arbitrary path above the fork, in increasing total cost.
        if split:
            w = [100] * len(V)
            for i, s, t in edges:
                w[i] = min(w[i], a[s] + b[t])
        else:
            w = [i + j for i, j in zip(a, b)]
        levels = [[] for _ in range(max(w) + 1)]
        for i, v in enumerate(w):
            levels[v].append(i)
        for h, H in enumerate(levels):
            for i in H:
                if w[i] != h:
                    continue
                for j in J[i]:
                    if w[j] > h + 1:
                        w[j] = h + 1
                        levels[h + 1].append(j)
        return tuple(w)

    def val(f):
        return min(sum(f[j][idx[t]] for j, t in enumerate(x)) for x in stock)

    def tri(a, b, c):
        best = 100
        for x, left_factor, r, h, k in product(orient(a), orient(b), orient(c), range(3), range(3)):
            left = [merge(leaf(left_factor[j]), leaf(r[j]), j == h) for j in range(3)]
            f = [merge(leaf(x[j]), left[j], k == j) for j in range(3)]
            best = min(best, 2 + val(f))
        return best

    triples = [[tri(a, b, c) for a, b, c in [(y, z, v), (z, v, y), (v, y, z)]] for v in (p, q)]
    singles = [min(distance(f, g) for f in stock for g in orient(u)) for u in (y, z, p, q)]
    distances = [min(distance(f, g) for g in orient(z)) for f in (y, p, q)]
    pairs = [min(sharing(f, u, v)[0] for f in stock) for u, v in ((p, z), (y, q))]
    assert triples == [[8, 7, 8], [8, 7, 7]]
    assert min(singles) >= 3 and singles[:3] == [4, 4, 4]
    assert distances == [3, 4, 3] and pairs == [6, 5]
    return dict(triples=triples, singles=singles, to_r2=distances, pairs=pairs)


def restored_pair(nodes, initial, interface):
    """Keep both services unchanged and allow one more live term."""
    target, forward, back, old = nodes
    (source,) = (s for s in initial if s.term_sha256.startswith("e734ab0f"))
    Y, Q = forward.produced_terms
    (P,) = forward.required_terms
    Z = interface["r2_witness"]
    # Distances from either designated output to the service ports and R2.
    # Siblings in a split may differ on only one axis.
    distances = [
        [min(distance(f.factors, v) for v in orient(g.factors)) for g in (Y, P, Q, Z)]
        for f in target.produced_terms
    ]
    assert distances == [[1, 2, 3, 2]] * 2
    assert all(sum(a != b for a, b in zip(w.support_masks, Z.support_masks)) >= 2 for w in (Y, P))
    steps = []

    def split(w, i, ids):
        x = tuple(int(j in ids) - int(-j in ids) for j in range(1, 10))
        f = w.factors
        out = []
        for u in (x, sub(f[i], x)):
            a = replace(f, i, u)
            entry = next((v for v in (Y, Q, Z) if a == v.factors), None)
            out.append(entry if entry else wire(a))
        steps.append(zero([w], out, len(steps)))
        return out

    h, _ = split(source, 2, (1, 7))
    a, b = split(h, 1, (1, -6))
    b, _ = split(b, 0, (4, 5))
    z, _ = split(b, 2, (1, 6))
    a, _ = split(a, 0, (2, 5))
    y, a = split(a, 2, (1, 6))
    q, _ = split(a, 2, (3, -6))
    assert (y, q, z) == (Y, Q, Z)
    trial = steps + [back, forward, target]
    raised = dict(interface, peak_ceiling=33)
    heights, guards = replay(trial, initial, raised)
    assert max(heights) == 33 and all(guards.values())
    return dict(
        steps=[s.to_data() for s in trial], heights=heights, guards=guards, distances=distances
    )
