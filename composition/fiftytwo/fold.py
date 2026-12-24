"""Origin-complete search under both orders with unconstrained suffix length."""

from ..fortyeight.fold import BITS, ORDERS, intersections, past, replay, simulate


def repair(a, b, choice, H, S, bad):
    assert S[0] == S[1]
    cells = past(24, "dispatch")["cells"]
    from collections import defaultdict

    reach = defaultdict(set)

    def walk(x, t):
        out = set()
        for order in ORDERS:
            k, y = t, x
            for v in order:
                out.add((k, y))
                k, y = H[k][BITS.index(v)], y | v
            q = [(k, y)]
            seen = set(q)
            for k, y in q:
                for l, v in enumerate(BITS):
                    z = H[k][l], y | v
                    if z not in seen:
                        q.append(z)
                        seen.add(z)
            out.update(seen)
        return out

    for x, t in enumerate(S[0]):
        for key in walk(x, t):
            reach[key].add(x)

    from functools import cache
    from itertools import product

    @cache
    def conflict(u, v):
        return any(not row[u] & row[v] for row in cells)

    fixed = [{} for _ in H]
    for (j, u), L in reach.items():
        fixed[j][u] = L
    needed = [(reach[j, u], reach[j, v]) for j, (u, v) in bad]
    choices = sorted({tuple(sorted(set.union(*z))) for z in product(*needed)}, key=len)

    # A single origin must itself admit an answer on every reachable state.
    @cache
    def tail(k, y):
        q = [(k, y)]
        seen = set(q)
        g = {}
        for i, z in q:
            if i in g and conflict(z, g[i]):
                return
            g[i] = z
            for j, v in enumerate(BITS):
                p = H[i][j], z | v
                if p not in seen:
                    q.append(p)
                    seen.add(p)
        return seen

    def attempt(x, t):
        tags = {(t, x)}
        for e, f in ORDERS:
            k = H[t][BITS.index(e)]
            tags.add((k, x | e))
            U = tail(H[k][BITS.index(f)], x | e | f)
            if U is None:
                return
            tags.update(U)
        groups = defaultdict(set)
        for k, y in tags:
            if any(conflict(y, z) for z in groups[k]):
                return
            groups[k].add(y)
        if all(len(v) < 3 or all(intersections(v, cells)) for v in groups.values()):
            return tags

    from collections import Counter
    from itertools import combinations

    from pysat.card import CardEnc
    from pysat.formula import IDPool
    from pysat.solvers import Solver

    base = []
    pool = IDPool()
    at = [defaultdict(set) for j in H]
    rows = []
    src = []
    for x in range(512):
        D = {}
        for t in range(len(H)):
            v = attempt(x, t)
            if v:
                assert v == walk(x, t)
                m = pool.id()
                D[t] = m
                for j, u in v:
                    at[j][u].add(m)
        src.append(pool.id())
        base.append([-src[-1], *D.values()])
        if len(D) > 1:
            base.extend(CardEnc.atmost(list(D.values()), 1, vpool=pool).clauses)
        rows.append(D)
    # Factor repeated arrival constraints through one switch per state/value.
    cover = []
    switches = []
    for g in at:
        tags = {i: pool.id() for i in g}
        switches.append(tags)
        for i, k in tags.items():
            base.extend([-x, k] for x in sorted(g[i]))
            base.append([-k, *sorted(g[i])])
        cover.append(list(tags.values()))
    # Include pair conflicts up front on small groups. Larger intersections
    # are learned lazily from conflicting arrival masks.
    for tags in switches:
        if len(tags) < 48:
            base.extend(
                [-tags[i], -tags[j]] for i, j in combinations(tags, 2) if conflict(i, j)
            )
    info = []
    costs = [-u[k] for k, u in zip(S[0], rows) if k in u]
    core = []

    def bound(cap, all_states):
        if cap < 512 - len(costs):
            return
        clauses = CardEnc.atmost(
            costs, bound=cap - 512 + len(costs), vpool=pool
        ).clauses
        with Solver(
            name="cadical195",
            bootstrap_with=base + clauses + (cover if all_states else []),
        ) as sat:
            while sat.solve(assumptions=src):
                model = set(sat.get_model())
                R = [next(u for u, x in q.items() if x in model) for q in rows]
                G = [sorted(i for i, k in t.items() if k in model) for t in switches]
                issues = [
                    (i, g)
                    for i, g in enumerate(G)
                    if g and not all(intersections(g, cells))
                ]
                if all_states:
                    assert all(G)
                issues = [(i, t) for i, t in issues if t]
                if not issues:
                    changes = [(x, t) for x, t in enumerate(R) if S[0][x] != t]
                    assert len(changes) <= cap
                    if all(G):
                        assert simulate(H, [R, R], None, cells) == ([], G)
                    return [changes, sum(not g for g in G)]
                for i, T in issues:
                    for x in T[:]:
                        r = [k for k in T if k != x]
                        if r and not all(intersections(r, cells)):
                            T = r
                    clause = [-switches[i][j] for j in T]
                    sat.add_clause(clause)
                    base.append(clause)
            if cap == 512 and not all_states:
                L = sorted(sat.get_core(), key=src.index)
                for x in L[:]:
                    z = [y for y in L if y != x]
                    if not sat.solve(assumptions=z):
                        L = z
                core.extend(src.index(x) for x in L)
                assert not sat.solve(assumptions=L)

    for all_states in [False, True]:
        high = bound(512, all_states)
        if not high:
            info.append(None)
            continue
        lo, hi = -1, len(high[0])
        while hi - lo > 1:
            m = (lo + hi) // 2
            q = bound(m, all_states)
            if q:
                high = q
                hi = len(q[0])
            else:
                lo = m
        info.append(high)
    # Independent proof on the surviving two-origin core. Enumerate
    # every start, including those omitted by the SAT preprocessing.
    assert len(core) == 2
    from math import prod

    def validate(paths):
        W = defaultdict(set)
        for k, y in paths:
            W[k].add(y)
        return next(
            (
                [k, i, sorted(g)]
                for k, g in sorted(W.items())
                for i, v in enumerate(intersections(g, cells))
                if not v
            ),
            None,
        )

    legal = []
    for x in core:
        z = {}
        for t in range(len(H)):
            v = walk(x, t)
            if validate(v) is None:
                z[t] = v
        assert set(z) == set(rows[x])
        legal.append(z)
    cert = [
        [i, j, validate(L | R)]
        for (i, L), (j, R) in product(*(a.items() for a in legal))
    ]
    assert len(cert) == prod(map(len, legal)) and all(g[-1] for g in cert)
    return {
        "certificate": cert,
        "core": [[x, sorted(rows[x])] for x in core],
        "case": [a, b, choice],
        "initial": list(map(len, choices)),
        "domains": sorted(Counter(map(len, rows)).items()),
        "origin_lower": 512 - len(costs),
        "empty": [i for i, G in enumerate(cover) if not G],
        "answers": info,
        "clauses": len(base),
    }


def run(times, inputs):
    return replay(times, inputs, repair)
