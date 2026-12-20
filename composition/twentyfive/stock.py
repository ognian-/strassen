"""One signed terminal merge on the Plan 29 demand with both inverse services."""

import json
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from time import perf_counter

from ..campaign24 import ARCHIVE
from ..twentyfour import stock as old


def forests(sources, Y, Q, Z, P):
    """Enumerate all shortest forks, separating each axis and restoring exact paths."""
    V, adj, d, branches = old.graph()
    index = {x: i for i, x in enumerate(V)}
    forks = [tuple(index[t] for t in entry) for entry in branches]
    jumps = [[index[h] for h in adj[x]] for x in V]

    @cache
    def leaf(y):
        return tuple(d[x][y] for x in V)

    @cache
    def merge(a, b, split):
        if split:
            w = [100] * len(V)
            for i, s, t in forks:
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
                for j in jumps[i]:
                    if w[j] > h + 1:
                        w[j] = h + 1
                        levels[h + 1].append(j)
        return tuple(w)

    @cache
    def options(s, a, b, split):
        trial = branches if split else [(u, u, u) for u in V]
        best = merge(a, b, split)[index[s]]
        return [
            (v, left_child, r)
            for v, left_child, r in trial
            if d[s][v] + a[index[left_child]] + b[index[r]] == best
        ]

    for v in (P, Q):
        for a, b, c in ((Y, Z, v), (Z, v, Y), (v, Y, Z)):
            for x, left_child, r, h, k in product(
                old.orient(a), old.orient(b), old.orient(c), range(3), range(3)
            ):
                left = [
                    merge(leaf(left_child[j]), leaf(r[j]), j == h) for j in range(3)
                ]
                f = [merge(leaf(x[j]), left[j], k == j) for j in range(3)]
                for s in sources:
                    if sum(f[j][index[t]] for j, t in enumerate(s)) != 5:
                        continue
                    for outer in product(
                        *(options(s[j], leaf(x[j]), left[j], k == j) for j in range(3))
                    ):
                        upper, solo, down = zip(*outer)
                        for lower in product(
                            *(
                                options(
                                    down[j], leaf(left_child[j]), leaf(r[j]), h == j
                                )
                                for j in range(3)
                            )
                        ):
                            start, A, C = zip(*lower)
                            for pre, child, pre2, low, last in product(
                                old.step_paths(s, upper),
                                old.step_paths(solo, x),
                                old.step_paths(down, start),
                                old.step_paths(A, left_child),
                                old.step_paths(C, r),
                            ):
                                seq = (
                                    pre
                                    + ((upper, solo, down),)
                                    + child
                                    + pre2
                                    + ((start, A, C),)
                                    + low
                                    + last
                                )
                                assert len(seq) == 7
                                yield v == Q, seq


def join(a, b):
    for c in old.orient(b):
        diff = [j for j in range(3) if a[j] != c[j]]
        if len(diff) != 1:
            continue
        j = diff[0]
        r = tuple(x + y for x, y in zip(a[j], c[j]))
        if r in old.graph()[2]:
            yield old.replace(a, j, r)


def lineage(initial, word):
    live = {w: (-1, w.column) for w in initial}
    uses = []
    for i, op in enumerate(word):
        consumed = [live.pop(t) for t in op.required_terms]
        for j, t in enumerate(op.produced_terms):
            assert t not in live
            live[t] = (i, j)
        uses.append([consumed, len(live)])
    return uses


def experiment(t, nodes, initial, interface):
    from u3_plan29_focus import _simulate_order

    target, forward, back, _ = nodes
    Y, Q = forward.produced_terms
    (P,) = forward.required_terms
    Z = interface["r2_witness"]
    avoid = {
        interface["protected_m_witness_id"],
        *interface["sealed_anchor_witness_ids"],
    }
    sources = [x for x in initial if x.term_sha256 not in avoid]
    table = {h: v for v in [*sources, Y, Q, Z, P] for h in old.orient(v.factors)}

    @cache
    def key(u):
        return table[u] if u in table else old.wire(u)

    @cache
    def split(u, left_child, r, i):
        return old.zero(
            [key(u)], sorted([key(left_child), key(r)], key=lambda w: w.term_sha256), i
        )

    counts = Counter()
    found = {}
    seen = set()
    for desired, seq in forests(
        [w.factors for w in sources], Y.factors, Q.factors, Z.factors, P.factors
    ):
        name = "Q" if desired else "P"
        counts[name + "_paths"] += 1
        steps = [split(*s, i) for i, s in enumerate(seq)]
        # Deduplicate the literal directed operations before comparing futures.
        ids = tuple(x.operation_id for x in steps)
        if ids in seen:
            continue
        seen.add(ids)
        counts[name + "_literal"] += 1
        ok, peak, _ = _simulate_order(tuple(initial.elements()), steps)
        if not ok:
            continue
        assert peak == 32
        counts[name + "_ready"] += 1
        if not desired:
            continue
        before = [*steps, back, forward]
        ok, peak, _ = _simulate_order(tuple(initial.elements()), before)
        if not ok:
            continue
        assert peak == 32
        counts["pair"] += 1
        s = initial + old.prior.envelope(before)[0]
        assert s[Q] == s[Y] == s[Z] == 1
        extras = sorted(
            (x for x in s if x not in (Y, Z) and x.term_sha256 not in avoid),
            key=lambda w: w.term_sha256,
        )
        duplicate = any(
            x.required_terms == forward.required_terms
            and set(x.produced_terms) == set(forward.produced_terms)
            for x in steps
        )
        for a, b in combinations(extras, 2):
            for r in join(a.factors, b.factors):
                counts["merges"] += 1
                w = key(r)
                same = any(set(x.produced_terms) == {a, b} for x in steps)
                merger = old.zero([a, b], [w], 9)
                word = [*before, merger, target]
                ok, peak, _ = _simulate_order(tuple(initial.elements()), word)
                if not ok or peak > 32:
                    continue
                heights, g = old.replay(word, initial, interface)
                if not all(g.values()):
                    for reason, ok in g.items():
                        if not ok:
                            counts["rejected_" + reason] += 1
                    continue
                use = lineage(initial, word)
                assert len(set(i for i, j in use[-2][0])) == 2
                assert [v for u, v in use] == heights and word[-1] == target
                counts["legal"] += 1
                counts["same_split"] += same
                counts["duplicate"] += duplicate
                counts["involves_Q"] += Q in (a, b)
                counts["distinct_no_duplicate"] += not same and not duplicate
                kind = "repeat_rule" if duplicate else "no_repeat"
                if kind in found:
                    continue
                log = []
                tail = [back, forward, merger, target]
                for order in permutations(range(4)):
                    f = steps + [tail[i] for i in order]
                    dep, safe, top = old.prior.active(old.prior.envelope(f), initial)
                    ok, cap, _ = _simulate_order(tuple(initial.elements()), f)
                    assert ok == (dep and safe) and (not ok or top == cap)
                    log.append([order, dep, safe, top])
                found[kind] = dict(
                    steps=[v.to_data() for v in word],
                    guards=g,
                    heights=heights,
                    uses=use,
                    same_split=same,
                    tail=log,
                )
    assert "no_repeat" in found
    return dict(trial=t["trial_id"], counts=counts, solutions=found)


def run(times, inputs):
    from u3_plan29_host_relations import _selector_lift_services

    t0 = perf_counter()
    binding, interfaces, t, nodes, initial, _, _, interface = old.prior.setup()
    assert old.prior.selector(binding, interfaces, t, nodes)
    ref = json.loads((ARCHIVE / "stock.json").read_text())
    assert t["trial_id"] == ref["trial"]
    times["setup"] = perf_counter() - t0
    t0 = perf_counter()
    data = experiment(t, nodes, initial, interface)
    from plan29_input import hydrate_bridge_node

    for w in data["solutions"].values():
        replay = tuple(hydrate_bridge_node(s) for s in w["steps"])
        assert old.prior.selector(binding, interfaces, t, replay)
        assert old.replay(replay, initial, interface) == (w["heights"], w["guards"])
    times["merge"] = perf_counter() - t0
    t0 = perf_counter()
    shell = json.loads((old.prior.PRIOR.parent / "plan29" / "plan29.json").read_text())[
        "shell"
    ]["primitives"]
    prior = old.search(t, nodes, initial, interface, shell)
    s = [
        v
        for v in initial
        if v.term_sha256 not in interface["sealed_anchor_witness_ids"]
        and v.term_sha256 != interface["protected_m_witness_id"]
    ]
    prior["retained_pair"] = old.retained_pair(
        s, nodes[0], nodes[1], interface["r2_witness"]
    )
    prior["at_33"] = old.restored_pair(nodes, initial, interface)
    assert json.loads(json.dumps(prior)) == {
        k: v for k, v in ref.items() if k != "control"
    }
    data.update(
        splits=[prior["shared"]["witness"]["heights"], prior["at_33"]["heights"]],
        original=prior["retained_pair"],
        selector=t["selector_ids"],
    )
    times["controls"] = perf_counter() - t0
    t0 = perf_counter()
    services = old.prior.shelf()
    assert len(services) == 37030 and {v.service_id for v in services} == set(
        binding.document["handoff"]["service_ids"]
    )
    _, allowed = _selector_lift_services(binding, interfaces, t["selector_ids"][0])
    pool = [v for v in services if v.service_id in allowed]
    holes = [old.prior.envelope(order)[1] - initial for order in permutations(nodes)]
    minima = [
        m
        for i, m in enumerate(holes)
        if m not in holes[:i] and not any(y < m for y in holes)
    ]
    (shared,) = set.intersection(*map(set, minima))
    assert not any(shared in v.operation.produced_terms for v in services)
    data["control"] = old.prior.scan(pool, nodes, initial, interface, minima)
    assert json.loads(json.dumps(data["control"])) == ref["control"]
    times["services"] = perf_counter() - t0
    return data
