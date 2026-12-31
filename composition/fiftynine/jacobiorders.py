"""Minimum paid edits for an exact seven-client arrival."""

from functools import cache
from itertools import product

from ..fiftyseven.rightsets_marks import branch, cash, instance, options


def routes():
    states, bit, done, _tree = instance(1)
    S = (1 << len(states)) - 1
    for z, j in ((516, 1), (129, 0)):
        S = branch(states, S, z, bit)[1][j]
    T = branch(states, S, 768, bit)[1][1]
    V = branch(states, T, 556, bit)[1][1]

    @cache
    def disclosed(s):
        return done(s, 2) or done(s, 3)

    @cache
    def live(s):
        w = states[(s & -s).bit_length() - 1]
        r = bit >> 1
        while s:
            r |= w ^ states[(s & -s).bit_length() - 1]
            s &= s - 1
        return r

    @cache
    def bins(z):
        d = [0] * (z.bit_count() + 1)
        for i, k in enumerate(states):
            d[(k & z).bit_count()] |= 1 << i
        return d

    @cache
    def questions(s):
        r = live(s)
        a = []
        z = r
        while z:
            p = tuple(v & s for v in bins(z) if v & s)
            if len(p) > 1:
                a.append((z, p))
            z = (z - 1) & r
        return tuple(
            sorted(a, key=lambda r: (not (r[0] & bit >> 1), r[0].bit_count(), r[0]))
        )

    @cache
    def optimistic(s, i, d):
        if i == 2 and disclosed(s):
            return sum(optimistic(s, j, d) for j in (0, 1))
        if i != 2 and done(s, i):
            return 0
        if not d:
            return 10000
        o = 10000
        for z, parts in questions(s):
            k = int(not z & (bit >> 1))
            if k >= o:
                return o
            o = min(o, k + sum(optimistic(g, i, d - 1) for g in parts))
        return o

    @cache
    def side(s, i, d, w, c, used, room):
        if i == 2 and disclosed(s):
            a = side(s, 0, d, w, c, used, room)
            b = side(s, 1, d, w, c, used, room)
            return a[0] + b[0], [-2, a[1], b[1]]
        if i != 2 and done(s, i):
            return 0, 0
        floor = optimistic(s, i, d)
        if not d or room <= 0 or floor >= 10000:
            return 10000, None
        best = (10000, None)
        for z, parts in questions(s):
            if z.bit_count() > room:
                continue
            r = bool(z & used)
            payable = int(not z & (bit >> 1)) + sum(
                optimistic(g, i, d - 1) for g in parts
            )
            if payable >= best[0]:
                continue
            for k in range(4):
                t, m, u, _, nc, due = options(z, w, c, d, r, d, bit, k, 0)
                assert due == d - 1
                if m or t > room or u >= best[0]:
                    continue
                arms = [z, k]
                for g in parts:
                    a, b = side(g, i, d - 1, k, nc, z if r else used | z, room - t)
                    u += a
                    if u >= best[0]:
                        break
                    arms.append(b)
                else:
                    best = u, arms
                    if u == floor:
                        return best
        return best

    candidates = []
    out = []
    for a, P in questions(S):
        A = next((x for x in P if (x & V) == V), 0)
        if not A or disclosed(A):
            continue
        for b, Q in questions(A):
            if V not in Q:
                continue
            u = sum(optimistic(g, 2, 2) for g in P if g != A)
            t = sum(optimistic(g, 2, 1) for g in Q if g != V)
            out.append(
                (a, b, u, t, [g.bit_count() for g in P], [g.bit_count() for g in Q])
            )
            candidates.append((a, b, P, Q, A, u + t))

    def solve(y):
        boxes = {}

        def classify(H, m, e, w):
            k = (H, m, e, w)
            return boxes.setdefault(k, [])

        for a, b, P, Q, A, extra in candidates:
            r = bool(a & (516 | 129))
            used = a if r else (516 | 129 | a)
            t = bool(used & b)
            taken = b if t else used | b
            v = bool(taken & y)
            hist = [516, 129, a, b]

            def gain(s, z, h, on, hist=hist):
                return [(0, 0)] + [
                    (j, z.bit_count() - (z ^ x).bit_count())
                    for j, x in enumerate(hist[:h], 1)
                    if on and cash(z, x, live(s), bit)
                ]

            for i, j, k in product(range(4), repeat=3):
                h1, m1, e1, _, c1, _ = options(a, 0, 0, 3, r, 3, bit, i, 0)
                h2, m2, e2, _, c2, _ = options(b, i, c1, 2, t, 2, bit, j, 0)
                h3, m3, e3, _, _, _ = options(y, j, c2, 1, v, 1, bit, k, 0)
                m = sum(z.bit_count() for z in (m1, m2, m3))
                e = e1 + e2 + e3
                for (u, p), (l, q) in product(
                    gain(A, b, 3, r and t), gain(V, y, 4, t and v)
                ):
                    if u and l and l not in (4, u):
                        continue
                    H = 5 + h1 + h2 + h3 - p - q
                    if H > 18:
                        continue
                    sig = classify(H, m, e + extra, len({u, l} - {0}))
                    sig.append(
                        (
                            a,
                            b,
                            [i, j, k],
                            u,
                            l,
                            P,
                            Q,
                            A,
                            5 + h1,
                            5 + h1 + h2 - p,
                            c1,
                            c2,
                            used,
                            taken,
                            e,
                        )
                    )
        lower = sorted(
            v
            for v in boxes
            if not any(
                z != v and all(w <= x for w, x in zip(z, v, strict=True)) for z in boxes
            )
        )
        rows = []
        for v in lower:
            H, M, _, W = v
            allowed = [
                r
                for key, pool in boxes.items()
                if key[0] <= H and key[1] <= M and key[3] <= W
                for r in pool
            ]
            assert all(
                key[1] == M
                for key in boxes
                if key[0] <= H and key[1] <= M and key[3] <= W
            )

            def best(relax, allowed=allowed, H=H, v=v):
                price = 10000
                proof = None
                for a, b, K, u, l, P, Q, A, h1, h2, c1, c2, used, taken, e in allowed:
                    if e >= price:
                        continue
                    arms = []
                    for G, t, d, k, c, r, h in (
                        (P, A, 2, K[0], c1, used, h1),
                        (Q, V, 1, K[1], c2, taken, h2),
                    ):
                        branch_codes = []
                        for g in G:
                            if g == t:
                                branch_codes.append(-1)
                                continue
                            delta, row = side(g, 2, d, k, c, r, 100 if relax else H - h)
                            branch_codes.append(row)
                            e += delta
                        arms.append(branch_codes)
                    if e < price:
                        price = e
                        proof = [a, b, y, K, u, l, A, arms]
                    if price == v[2]:
                        break
                return price, proof

            floor = best(True)[0]
            actual, proof = best(False)
            rows.append([v, actual, proof, floor])
        return rows

    return {"pairs": out, "solutions": [solve(y) for y in (596, 636)]}


def plain(g, p, X, Y):
    G, R = g
    T = []
    for f, b, actions in G:
        if b >= 0:
            T.append(0)
            continue

        def fee(a, r, f=f):
            if f == 2 and r == -2:
                return (X, Y, p + 4)[a]
            return (9, 8, p)[a]

        T.append(min(max(T[n] + fee(a, r) for n, r in L) for a, L in actions))
    return T[R[2]]


def checks():
    from ..fiftythree._serial import graph

    out = []
    thresholds = []
    for j in (1, 2, 3):
        g = graph(j, True)
        values = []
        for p in (17, 23, 100):
            A = (2 * j + 1) * p
            B = 25 * (j + 1)
            for k in (0, 1):
                for w in (0, 1, 2, 25):
                    W = A - B + w
                    if W < 9:
                        continue
                    X, Y = (W, 8) if k == 0 else (9, W)
                    h = plain(g, p, X, Y)
                    assert h >= min(A, W + B)
                    values.append(h)
            for step in (19, 20, 21, 22, 23):
                X = A + step - (j + 1) * (p + 9)
                Y = A + 22 - B
                h = plain(g, p, X, Y)
                thresholds.append([j, p, X, Y, h])
        out.append([j, values])
    return out, thresholds


def run(times, inputs):
    flags, threshold = checks()
    return {"charge": routes(), "flags": flags, "threshold": threshold}
