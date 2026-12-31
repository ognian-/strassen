"""Audit four-site changes using surviving clique cores."""

from collections import Counter
from itertools import combinations, product
from time import process_time

from ..fiftyseven import turnglue as old


def run(times, inputs):
    begin = process_time()
    _, G = old.board()
    B, A = old.windows(old.certificates(), G)
    S = A[0] | A[1] | A[2] | A[3]
    reach = old.neighbourhood(G)
    stats = Counter()
    pending = set()
    seen = set()

    def core(K):
        C = [*K[:39]]
        hard = 0
        for j, t in enumerate(C):
            if t.bit_count() == 1:
                continue
            for i in old.bits(t):
                if not C[j] >> i & 1:
                    continue
                for z in old.split(C[j], i, B):
                    if all(j == l or reach(z) & u for l, u in enumerate(C)):
                        C[j] = z
                        break
            if C[j].bit_count() > 1:
                hard |= C[j]
        assert all(reach(x) & y for x, y in combinations(C, 2))
        return C, hard

    corners = []
    for j, c, v in [(0, 9, 466), (3, 27, 454)]:
        masks = [w & ~(1 << 177) for w in B[j]]
        assert masks[c] >> v & 1
        assert all(reach(x) & y for x, y in combinations(masks, 2))
        assert [i for i, w in enumerate(masks) if not w & G[177]] == [c]
        index = [0] * len(G)
        for place, t in enumerate(masks):
            for site in old.bits(t):
                index[site] |= 1 << place
        corners.append((masks, c, v, index))

    def turn(R):
        for masks, c, v, idx in corners:
            if R >> v & 1:
                return False
            touched = 0
            for i in old.bits(R):
                touched |= idx[i]
            for j in old.bits(touched):
                t = masks[j] & ~R
                if j != c and not t & G[177]:
                    return False
                neighbors = reach(t) & ~R
                if any(j != i and not x & neighbors for i, x in enumerate(masks)):
                    return False
        return True

    assert G[454] >> 466 & 1

    def locked(V, K):
        # K has 38 pairwise incompatible subblocks, each contained in a component.
        idx = {i: j for j, x in enumerate(K) for i in old.bits(x)}
        forced = K[:]
        other = []
        for t in V:
            r = next((idx[i] for i in old.bits(t) if i in idx), None)
            if r is None:
                other.append(t)
            else:
                forced[r] = t
        if any(not u & v for u, v in zip(K, forced, strict=True)):
            raise AssertionError
        neighbours = list(map(reach, forced))
        allowed = {
            v: sum(1 << j for j, z in enumerate(neighbours) if not z & v) for v in other
        }
        return propagate(allowed)

    def propagate(allowed):
        if any(not a for a in allowed.values()):
            return "clique"
        queue = [v for v, a in allowed.items() if a.bit_count() == 1]
        while queue:
            t = queue.pop()
            v = allowed.pop(t)
            for x, a in allowed.items():
                if a & v and x & reach(t):
                    if a == v:
                        return "forced"
                    allowed[x] = a ^ v
                    if (a ^ v).bit_count() == 1:
                        queue.append(x)
        return ""

    def survivors(V, K):
        # A fourth release changes only one of these 39 components. Record the
        # available names in the other components before deleting that colour.
        original = K[:39]
        palette = set(original)
        neighbors = list(map(reach, original))

        def choices(t):
            return sum(1 << j for j, z in enumerate(neighbors) if not z & t)

        other = {v: choices(v) for v in V if v not in palette}

        def split(i):
            j = next(j for j, t in enumerate(original) if t >> i & 1)
            pieces = old.split(original[j], i, B)
            without = ~(1 << j)
            allowed = {v: a & without for v, a in other.items()}
            for t in pieces:
                allowed[t] = choices(t) & without
            hold = propagate(allowed)
            if hold:
                return hold, None
            return "", sorted([*other, *pieces, *original[:j], *original[j + 1 :]])

        return split

    models = []
    trials = []

    def finish(R, V, K):
        from pysat.solvers import Solver

        # Assign an actual clique first. Each remaining block needs at least one
        # allowed colour. If several survive in a model any one can be picked.
        fixed = {x: i for i, x in enumerate(K)}
        U = [x for x in V if x not in fixed]
        labels = list(range(38))

        def variable(i, c):
            return 1 + 38 * i + c

        rooms = [[j for j in labels if j >= len(K) or not reach(K[j]) & x] for x in U]
        clauses = [[variable(i, c) for c in t] for i, t in enumerate(rooms)]
        for i, j in combinations(range(len(U)), 2):
            if reach(U[i]) & U[j]:
                clauses.extend(
                    [-variable(i, c), -variable(j, c)]
                    for c in rooms[i]
                    if c in rooms[j]
                )
        with Solver(name="cadical195", bootstrap_with=clauses) as solver:
            solver.conf_budget(18000)
            status = solver.solve_limited()
            trials.append([list(old.bits(R)), len(K), len(clauses), status])
            if not status:
                return status
            yes = set(solver.get_model())
            for i, x in enumerate(U):
                fixed[x] = next(c for c in rooms[i] if variable(i, c) in yes)
        name = {i: c for t, c in fixed.items() for i in old.bits(t)}
        assert all(name[i] != name[j] for i in old.bits(S) for j in old.bits(S & G[i]))
        assert all(
            len({name[i] for i in old.bits(w & ~R)}) <= 1 for row in B for w in row
        )
        models.append([list(old.bits(R)), [name[i] for i in old.bits(S)]])
        return True

    def visit(R, change=None):
        if R in seen:
            return
        seen.add(R)
        n = R.bit_count()
        if n == 4 and turn(R | (1 << 177)):
            stats["turn"] += 1
            return
        if change is not None:
            split, i = change
            hold, V = split(i)
            if hold:
                stats[hold] += 1
                return
        else:
            V = old.components(B, S, R)
        if any(reach(v) & v for v in V):
            stats["loop"] += 1
            if n < 4:
                t = next(v for v in V if reach(v) & v)
                for i in old.bits(t):
                    visit(R | 1 << i)
            return
        K = old.obstruction(V, reach)
        if len(K) >= 39:
            stats[f"{n}/clique"] += 1
            if n == 4:
                return
            _, H = core(K)
            split = survivors(V, K) if n == 3 else None
            for i in old.bits(H & ~R):
                visit(R | 1 << i, (split, i) if split else None)
            return
        if n < 4:
            assert n == 3
            old.locked(B, G, reach, R)
            stats["3/turn"] += 1
            for i in old.bits(S & ~R):
                visit(R | 1 << i)
            return
        if len(K) == 38 and locked(V, K):
            stats["propagation"] += 1
            return
        if not models and len(trials) < 6:
            ans = finish(R, V, K)
            if ans is not None:
                stats["valid" if ans else "unsat"] += 1
                return
        pending.add(tuple(old.bits(R)))

    for a, b in product(old.LOCAL, old.CIRCUIT):
        visit((1 << a) | (1 << b))
    for a, b in product(old.LOCAL, (467, 560)):
        visit(old.mask([a, 178, 393, b]))
    times["seam"] = process_time() - begin
    return {
        "upper": old.paint(B, S, G),
        "tested": len(seen),
        "counts": dict(stats),
        "remaining": sorted(pending),
        "models": models,
        "trials": trials,
    }
