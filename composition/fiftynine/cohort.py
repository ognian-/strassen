"""Calibrations with coupled errors, common banks and a concealed backup."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from gmpy2 import mpq as Q

from ..fiftyeight import calibrations_banks as banks
from ..fiftyeight.calibrations_jointclock import onset10
from ..fiftyseven.calibrations_clock import quote, t, window
from ..fiftyseven.calibrations_spares import extend
from ..fiftysix.sparebits import U, allowed
from ..fiftythree.overlaps import edit
from ..fiftytwo.protocols import codes
from ..fortyseven.common import past


def slab(b):
    # F(q;alpha,beta) has degree (2,1,2). All degree-two
    # Bernstein coefficients of both derivatives are positive.
    e = t.EPS

    def coeff(u, v):
        A = t.adverse(None, 0, v * e)
        B = t.adverse(None, 1, v * e)
        return tuple(x + u * (y - x) for x, y in zip(A, B, strict=True))

    def diff(s, r):
        return tuple(x - y for x, y in zip(s, r, strict=True))

    def add(s, r, x):
        return tuple(a + x * y for a, y in zip(s, r, strict=True))

    def positive(line):
        L, R = b["L"], t.R
        assert t.val(line, L) > 0 and t.val(line, R) > 0
        assert line[0] + line[1] * (L + R) / 2 + line[2] * L * R > 0

    f = [diff(coeff(t.R8, j), coeff(0, j)) for j in (-1, 0, 1)]
    f[1] = add(tuple(2 * v for v in f[1]), add(f[0], f[2], 1), Q(-1, 2))
    for u in (-b["R8"], b["R8"]):
        g = [coeff(u, j) for j in (-1, 0, 1)]
        for j in (0, 1):
            d = add(
                diff(g[j + 1], g[j]),
                diff(diff(g[0], g[1]), diff(g[1], g[2])),
                Q(2 * j - 1, 2),
            )
            positive(d)
            for x in f:
                positive(add(x, d, -1))


def guard(base, b):
    cap = base["cap"]
    e = t.EPS
    first, last = t.R8, b["R8"]
    s10 = onset10()
    start, _ = quote(b, cap, first, 0)
    q = start

    def contact(beta):
        # Certified short enclosures. Work in a common positive scale,
        # rounding each coefficient down with error at most one.
        if beta is None:

            def at(q):
                return s10(q, True)

            f, g = tuple(t.adverse(None, i, 0, e) for i in (0, 1))
            lines = [
                tuple(-z for z in f),
                tuple(v - u for u, v in zip(f, g, strict=True)),
            ]
        else:

            def at(q):
                return t.raw(q, beta)

            f, g = t.pairtest(beta)
            lines = [tuple(-z for z in f), g]
        scale = 2**176 / Q(max(abs(z) for f in lines for z in f))
        a, b = [tuple(int((scale * z) // 1) for z in f) for f in lines]

        def short(q):
            m, n = int(q.numerator), int(q.denominator)

            def value(t):
                return (n * t[0] + m * t[1]) * n + t[2] * m * m

            u, v = value(a), value(b)
            r = n * n + n * m + m * m
            if u > 0 and v > 0:
                return (u, v + r, u + r, v, at, q)
            x, y = at(q)
            if y < 0:
                x, y = -x, -y
            return (x, y, x, y, at, q)

        return short

    def lt(V, W):
        if V[2] * W[1] < V[3] * W[0]:
            return True
        if V[0] * W[3] >= V[1] * W[2]:
            return False
        return Q(*V[4](V[5])) < Q(*W[4](W[5]))

    def point(q):
        return (
            q.numerator,
            q.denominator,
            q.numerator,
            q.denominator,
            lambda z: (z.numerator, z.denominator),
            q,
        )

    left, end = point(first), point(last)
    scales = [contact(Q(i, 4) * e) for i in range(5)]
    ten = contact(None)
    counts = [0] * len(scales)
    number = 0
    while not lt(end, left):
        number += 1
        z = scales[0](q)
        if lt(left, ten(q)):
            for j, u in enumerate(scales):
                if lt(left, u(q)):
                    counts[j] += 1
        assert lt(left, z)
        left = z
        q = t.prev(q, cap)
    assert number == base["plateaus"] and [counts[-1], counts[0]] == base["silent"]
    assert counts == sorted(counts, reverse=True)
    a, _, q, r = map(Q, base["new"])
    assert quote(b, cap, a, e)[0] < q and quote(b, cap, a, 0)[0] == q
    assert b["strict_left"](t.adverse(None, a, 0, e), cap)[0] == q

    def test(u):
        return t.val(t.adverse(None, a, u * e), q) < 0

    assert test(0) and not test(1)
    lo, hi = 0, 2**40
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if test(Q(mid, 2**40)):
            lo = mid
        else:
            hi = mid
    pts = []
    for v in (lo, hi):
        u = Q(v, 2**40)
        w, y = quote(b, cap, a, u * e)
        assert w < y and (w == q) == (v == lo)
        # Verify the original fifth-to-first tie with actual signs.
        X = t.jobs()[1]
        for z in (w, y):
            h = t.adverse(z, a, u * e)
            A = [
                abs(m + h * (n + z * k * (1 + {8: -a, 9: u * e}.get(i, 0))))
                for i, (m, n, k) in enumerate(X)
            ]
            B = sorted([abs(m + h * n) for m, n, k in X], reverse=True)
            assert A[9] == A[10] == sorted(A, reverse=True)[4] and A[8] == max(A)
            assert (A[9] * B[0] < A[8] * B[4]) == (z == w)
        pts.append([str(1 + u), str(w), str(y)])
    return {
        "cap": cap,
        "counts": counts,
        "threshold": pts,
        "start": str(q),
        "neighbor": str(r),
    }


def three(rows):
    # The first coordinate is sorted. At each second-coordinate cap
    # retain the least total seen. Compare on the full triple.
    rows = sorted(set(rows))
    if not rows:
        return ()
    out = []
    best = [10**30] * (max(y for x, y, c in rows) + 1)
    for x, y, c in rows:
        if best[y] <= c:
            continue
        out.append((x, y, c))
        while y < len(best) and c < best[y]:
            best[y] = c
            y += 1
    return tuple(out)


@cache
def mix(V, W):
    return three((x + a, y + b, c + k) for x, y, c in V for a, b, k in W)


def cohorts():
    old = past(58, "calibrations_banks")
    data = past(55, "latebank")["fronts"]
    cases = past(53, "overlaps")["cases"]
    # Refit independent policies for h=3,4 in the 37 contrary cases.
    # The installations must still share a prefix-code pair.
    report = []
    for stop in (0, 1):
        ids = [i for i, _ in old["changes"] if data[i][3] == stop]
        if not ids:
            continue
        G = banks.Profiles()
        keys = {}
        for i in ids:
            k, u, v, _, d, pad, *_ = data[i]
            h, r, w, _, E, _ = cases[k]
            keys[i] = tuple(
                G.identify(h | 32, edit(r, w), E, x, stop, d, pad) for x in (u, v)
            )
        menu = {U: set() for U in set(keys.values())}
        for A, B in product(codes(3 + stop), codes(3)):
            f = G.fees(A, B)
            for (p, q), entries in menu.items():
                joint = [
                    (x, y, r + s, i == j)
                    for (i, x, r), (j, y, s) in product(f[p], f[q])
                ]
                early = three((x, y, c) for x, y, c, _ in joint)
                late = three((x, y, c) for x, y, c, z in joint if z)
                if late:
                    entries.add((early, late))
        results = {}
        for key, V in menu.items():
            board = {(h, j): [] for h in (3, 4) for j in range(h + 1)}
            for early, late in V:
                E = [((0, 0, 0),)]
                D = [((0, 0, 0),)]
                for _ in range(4):
                    E.append(mix(E[-1], early))
                    D.append(mix(D[-1], late))
                for (h, j), table in board.items():
                    table.extend((max(x, y), c) for x, y, c in mix(E[h - j], D[j]))
            results[key] = {p: banks.front(v) for p, v in board.items()}
        for i in ids:
            changes = []
            prices = []
            for h in (3, 4):
                fronts = [results[keys[i]][h, j] for j in range(h + 1)]
                for j, F in enumerate(fronts):
                    original = banks.price(old["laws"][i], h, j)
                    assert banks.front((*F, *original)) == F
                    if original != F:
                        changes.append([h, j, original, F])
                # Latest number already dispatched retaining each point
                # of the early frontier. Retrying once costs an extra tick.
                h0 = []
                for x, c in fronts[0]:
                    b = max(t for t, row in enumerate(fronts) if (x, c) in row)
                    h0.append([x, c, b, None if b == h else b - 1])
                prices.append([h, fronts, h0])
            report.append([i, changes, prices])
    mix.cache_clear()
    assert len(report) == 37
    allrows = []
    for i, rec in enumerate(old["laws"]):
        boards = [banks.price(rec, 4, j) for j in range(5)]
        allrows.append(
            [i, [max(j for j, F in enumerate(boards) if v in F) for v in boards[0]]]
        )
    return {
        "bank_count": len(allrows),
        "old_last": dict(sorted(Counter(j for _, v in allrows for j in v).items())),
        "refits": sorted(report),
    }


@cache
def partitions(X):
    if not X:
        return ((),)
    ans = []
    for P in partitions(X[1:]):
        ans.append(((X[0],), *P))
        for i, p in enumerate(P):
            ans.append((*P[:i], (X[0], *p), *P[i + 1 :]))
    return tuple(ans)


def leaf(t, W, kit, labels, spare):
    @cache
    def possible(T):
        return extend(tuple(labels[j] for j in U if j not in T))

    ext = [(j, possible(tuple(sorted((*t, j))))) for j in U if j not in t]
    if len(W) > 1:
        S = tuple(s for s in kit if all(m >> s & 1 for _, m in ext))
        assert spare in S
        return [
            S,
            [[r, 1 + 8 * ((len(S) + r - 1) // r)] for r in range(1, len(S) + 1)],
            True,
        ]
    pair = W[0]
    z = next(i for i in t if i not in pair)
    V = [j for j in U if j not in pair]
    originals = [j for j in V if allowed((*pair, j))]
    assert z in originals
    graph = {}
    for s in kit:
        edges = [
            (u, v)
            for u, v in combinations(V, 2)
            if possible(tuple(sorted((*pair, u, v)))) >> s & 1
        ]
        if set(originals).union(*map(set, edges)) == set(V):
            graph[s] = edges
    S = tuple(sorted(graph))
    assert spare in S
    moved = all(
        all(j in originals or tuple(sorted((j, z))) in edges for j in V)
        for edges in graph.values()
    )

    def tables(cap):
        def price(s):
            E = [(1 << j) | (1 << k) for j, k in graph[s] if z in (j, k) or cap == 2]

            @cache
            def cover(M):
                if not M:
                    return 0
                t = M & -M
                return min((1 + cover(M & ~e) for e in E if e & t), default=1000)

            return cover

        costs = {s: price(s) for s in S}
        target = sum(1 << j for j in V)
        opts = []
        for r in range(1, len(originals) + 1):
            for B in combinations(originals, r):
                live = target ^ sum(1 << j for j in B)
                opts.append((r, {s: costs[s](live) for s in S}))

        @cache
        def size(V):
            return min(r + sum(C[j] for j in V) for r, C in opts)

        return [
            [n, min(max(size(B) for B in P) for P in partitions(S) if len(P) == n)]
            for n in range(1, len(S) + 1)
        ]

    R = tables(2)
    if moved:
        B = tables(1)
        assert B[0][1] <= 1 + 8 * len(S)
        return [S, R, True, B]
    return [S, R, False]


def spares():
    a = past(56, "sparebits")["banks"]
    b = past(58, "calibrations_spares")
    records = []
    for (labels, _), installation in zip(a, b, strict=True):
        K = installation["palette"]
        rows = [leaf(t, W, K, labels, m) for t, W, m in installation["leaves"]]
        costs = []
        for r in range(1, 6):

            def worst(q, r=r, rows=rows):
                return max(
                    (u[3] if q == 1 and len(u) == 4 else u[1])[min(r, len(u[0])) - 1][1]
                    for u in rows
                )

            costs.append([r, worst(2), worst(1) if all(u[2] for u in rows) else None])
        records.append({"start": labels, "kit": K, "prices": costs, "rows": rows})
    extend.cache_clear()
    return records


def run(times, inputs):
    hist = past(58, "calibrations_jointclock")
    b = window()
    slab(b)
    return {
        "signed": [guard(row, b) for row in hist["joint"]],
        "lost": hist["lost"],
        "cohorts": cohorts(),
        "spares": spares(),
    }
