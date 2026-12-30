"""Minimum retained joints at the optimal cost. Test all projections of actual laws."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyseven.jointloss import replay
from ..fiftyseven.sixturns import loops, permuting, record
from ..fiftyseven.turnjoint import chain, equalities, labels, state

ALL = (1 << 7140) - 1


def put(a, b):
    # Entry i contains every pair hidden by at most i losses.
    return (
        a[0] & b[0],
        (a[0] & b[1]) | (a[1] & b[0]),
        (a[0] & b[2]) | (a[1] & b[1]) | (a[2] & b[0]),
    )


def labels6(mark):
    P, X = loops(6)
    return labels(
        [record(P, u) for u in X if not mark or 2 * u[0] < P], permuting(5), 5
    )


def design():
    M, S = state(5)
    L = tuple(chain(p)[:3] for p in permuting(5))
    # Winding at the penultimate date is pointwise independent of the assignment.
    H = labels6(False)
    assert len(set(H[8][0])) == 1
    E = {}
    catalog = {}
    for i, layout in enumerate(L):
        layout = (*layout, 0)
        for k in range(1, 16):
            z = tuple(x for j, x in enumerate(layout) if k >> j & 1)
            e = equalities([H[k][0][q] for q in S[i]])
            assert E.setdefault(z, e) == e
            catalog.setdefault(z, []).append((i, k))

    @cache
    def tied(z, d):
        if len(z) <= d:
            return ALL
        if not d:
            return E[z]
        out = 0
        for j in range(len(z)):
            out |= tied(z[:j] + z[j + 1 :], d - 1)
        return out

    bonus = {}
    for z in E:
        if len(z) == 1:
            continue
        original = (ALL, ALL, ALL)
        for i in z:
            original = put(original, (E[i,], ALL, ALL))
        t = tuple(tied(z, j) for j in range(3))
        # Bonus is the extra distance after subtracting the individual observations.
        out = []
        for d in range(3):
            b = 0
            for j in range(3 - d):
                b |= t[d + j] & (original[j] ^ (original[j - 1] if j else 0))
            b |= ALL ^ original[2 - d]
            out.append(b)
        if out[0] != ALL:
            bonus[z] = tuple(out)
    return H, M, S, L, E, bonus, catalog


def menus(M, L):
    queue = {(0, frozenset(L[0]))}
    prev = set()
    dist = {0: 0}
    todo = [0]
    for i in todo:
        for j in M[i]:
            if j not in dist:
                dist[j] = dist[i] + 1
                todo.append(j)
    for n in range(9):
        nxt = set()
        for p, g in sorted(queue, key=lambda t: (t[0], sorted(t[1]))):
            if not p and g not in prev:
                prev.add(g)
                yield n, sorted(g)
            for q in M[p]:
                if dist[q] <= 7 - n:
                    nxt.add((q, g.union(L[q])))
        queue = nxt


def cuts(U, bill):
    checks = [[] for _ in U]
    for i, j in combinations(range(5), 2):
        a = [k for k, q in enumerate(U) if (q >> i ^ q >> j) & 1]
        if not a:
            return
        checks[a[-1]].append(a[:-1])

    def search(x, h):
        i = len(x)
        if i == len(U):
            yield dict(zip(U, x, strict=True)) | {0: h}
            return
        need = max([0] + [3 - sum(x[j] for j in a) for a in checks[i]])
        for t in range(need, h + 1):
            yield from search([*x, t], h - t)

    yield from search([], bill)


def optimum():
    H, M, S, L, E, B, C = design()
    tally = Counter()
    scores = Counter()
    best = [6, None]
    pair = [8, None]
    # The upper witness comes from independent repetitions at two layouts.
    upper = [(0, 4)] * 3 + [(2, 13)] * 3
    assert replay(H, S, upper, True, 14, 2, 0) == [66, 10]

    @cache
    def realize(goal, n):
        # A relaxation put nested subsets in a single tuple even when they
        # might be available at different visits. Check simultaneity exactly.
        avail = [0] * 120
        for i, t in enumerate(goal):
            for j, k in C[t]:
                avail[j] |= 1 << i
        q = {(0, avail[0]): [0]}
        for _ in range(n):
            nxt = {}
            for (p, seen), words in q.items():
                for j in M[p]:
                    nxt.setdefault((j, seen | avail[j]), words + [j])
            q = nxt
        return q.get((0, (1 << len(goal)) - 1))

    def restore(path, stock, n):
        items = path + [(z,) for z, h in stock.items() for _ in range(h)]
        route = realize(tuple(sorted(set(items))), n)
        if route is None:
            return
        out = []
        for z in items:
            i, p, k = min((route.index(p), p, k) for p, k in C[z] if p in route)
            out.append((i, p, k))
        take = [(p, k) for i, p, k in sorted(out)]
        return [take, replay(H, S, take, True, 14, 2, 0)]

    for n, menu in menus(M, L):
        records = [(z, b) for z, b in B.items() if all(not x or x in menu for x in z)]
        for stock in cuts(menu, 14 - n):
            tally[n] += 1
            base = (ALL, ALL, ALL)
            for i, h in stock.items():
                for _ in range(h):
                    base = put(base, (E[i,], ALL, ALL))
            # The maximum possible extra distance is at most links.
            options = [(z, b) for z, b in records if all(stock[i] for i in z)]

            def search(R, links, path, small, n=n, stock=stock, options=options):
                if not R[2]:
                    if links >= best[0] and (not small or links >= pair[0]):
                        return
                    # The lower bound already holds when nested cuts are obtained
                    # at different visits. Thus keeping the shortest route per
                    # alphabet is valid even before checking simultaneity.
                    assert links >= 5
                    full = restore(path, stock, n)
                    if full is None:
                        return
                    if links < best[0]:
                        best[:] = links, full
                    if small and links < pair[0]:
                        pair[:] = links, full
                    return
                deficit = 1 + int(bool(R[1])) + int(bool(R[0]))
                general = links + deficit < best[0]
                pairs = small and links + deficit < pair[0]
                if not general and not pairs:
                    return
                scores[n] += 1
                required = R[3 - deficit]
                hit = required & -required
                # A chosen currently unresolved pair must gain in at least one later record.
                for z, b in options:
                    if (
                        b[0] & hit
                        or (not general and len(z) > 2)
                        or not all(stock[i] for i in z)
                    ):
                        continue
                    for i in z:
                        stock[i] -= 1
                    search(
                        put(R, b), links + len(z) - 1, path + [z], small and len(z) == 2
                    )
                    for i in z:
                        stock[i] += 1

            search(base, 0, [], True)
    result = {
        "best": best,
        "pairs": pair,
        "stocks": sorted(tally.items()),
        "visits": sorted(scores.items()),
        "upper": upper,
    }
    marked = [(0, 9), (0, 4), (0, 4), (8, 4), (8, 4), (12, 4), (12, 4)]
    result["marked"] = replay(labels6(True), S, marked, True, 14, 2, 1)
    return result


def niven():
    # Simultaneous uncertainty in the required distance and client.
    from ..fiftyseven.nivenwalk import step

    checks = []
    for e in (0, 1, 5):
        _, A, B, D = step(1, e)
        Q = step(3, e)[1]
        a, b, c = A[1], B[1], D[1]
        assert Q[:2] == (3, c)
        for H in range(2, 27):
            s = H // 2
            U = [i for i in range(1, 6 * H - 2, 2) if i % 3]
            assert len(U) == 2 * H - 1
            for M in range(1, H + 1):
                q = 6 * (M // 2) + 3
                t = min(U[s - 1], q)
                # Through t-1 use C at every Q, leave U empty.
                w = sum(i < t for i in U)
                g = (t + 2) // 6

                def fits(h, u_before, q_before, H=H):
                    r = h - h // 2
                    return (
                        h // 2 >= q_before
                        and 2 * r <= 2 * H - 1 - u_before
                        and 2 * r + h // 2 + h <= 3 * H - 1 - u_before
                    )

                assert all(fits(h, w, g) for h in range(M, H + 1))
                if t == q:
                    assert H >= 4 and 2 * H - 1 - w >= H + 2
                    # Even M buys A at the first U instead of waiting, then skips Q.
                    assert (
                        w >= 1 and 3 * H - 2 - (w - 1) >= 2 * (H - H // 2) + H // 2 + H
                    )
                    extra = 1 if M % 2 else a + b - c
                else:
                    extra = 1
                checks.append([e, M, H, t, extra])
    return checks
