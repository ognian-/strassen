"""One joint rank question at any chosen point on the pass branch."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations

import numpy as np

from ..fiftyfour.common import past


def maps():
    for a, b, c in permutations(range(1, 8), 3):
        if a ^ b != c:
            yield (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)


def orbits():
    all_maps = list(maps())
    taken = set()
    for t in range(1, 7):
        for S in combinations(range(1, 8), t):
            for d in (1, 2):
                for pair in combinations(S, d):
                    if (S, pair) in taken:
                        continue
                    configs = {
                        (
                            tuple(sorted(g[x] for x in S)),
                            tuple(sorted(g[x] for x in pair)),
                        )
                        for g in all_maps
                    }
                    taken |= configs
                    yield S, pair, len(configs)


def best_bit(V, valid):
    # V[plan, cell] is total cost in a cell. Incompatible plans have infinite price.
    keep = np.unique(V, axis=0)
    assert np.min(keep, 0).max() < valid
    # Pareto pruning by length/price, done in bounded chunks.
    least = valid
    found = None
    for i, a in enumerate(keep):
        vals = np.minimum(a, keep[i:]).sum(1)
        j = vals.argmin()
        if vals[j] < least:
            b = keep[i + j]
            least = int(vals[j])
            found = [int(np.flatnonzero((V == t).all(1))[0]) for t in (a, b)]
    a, b = V[found]
    return least, found, [int(k) for k in np.flatnonzero(a <= b)]


def run():
    data = past(56, "rankflag")["masses"]
    weighted = Counter()
    for x, n in data:
        weighted[tuple(x)] = n
    assert len(weighted) == 3012 and sum(weighted.values()) == 1 << 36
    for g in (
        (0, 2, 1, 3, 4, 6, 5, 7),
        (0, 1, 4, 5, 2, 3, 6, 7),
        (0, 3, 2, 1, 4, 7, 6, 5),
    ):
        assert all(weighted[tuple(x[j - 1] for j in g[1:])] == n for x, n in data)
    X = np.array([x for x, v in data])
    Y = np.array([v for x, v in data], dtype=np.int64)
    cap = 1 << 41

    @cache
    def span(S):
        return (X[:, [j - 1 for j in S]] > 0).all(1)

    @cache
    def pre(S):
        if not S:
            return (0, ())

        def cost(i):
            T = tuple(j for j in S if j != i)
            a, b = pre(T)
            return (int(Y[span(T)].sum()) + a, b + (i,))

        return min(cost(j) for j in S)

    full = tuple(range(1, 8))
    base = min(pre(s) for s in combinations(full, 6))
    assert base[0] == 71823655907
    out = []
    for S, pair, mult in orbits():
        total, seq = pre(S)
        rest = set(full) - set(S)
        cell = sum(4**i * (X[:, j - 1] - 1) for i, j in enumerate(pair[::-1]))

        @cache
        def mass(T, S=S, pair=pair, cell=cell):
            z = span(tuple(sorted(set(S) | set(T))))
            a = np.zeros(4 ** len(pair), dtype=np.int64)
            np.add.at(a, cell[z], Y[z])
            return a

        allpass = mass(tuple(sorted(rest)))
        passed = mass(())
        plans = [("reject", np.where(allpass > 0, cap, 0))]
        for d in range(len(rest) + 1):
            for q in permutations(sorted(rest), d):
                probed = sum((mass(q[:j]) for j in range(len(q))), start=0)
                V = np.where(mass(q) > allpass, cap, probed)
                plans.append(("".join(map(str, q)), V))
        V = np.stack([q[1] for q in plans])
        cost, pick, ones = best_bit(V, cap)
        price = Fraction(base[0] - total - cost, int(passed.sum()))
        out.append(
            {
                "prefix": list(seq),
                "rank_sites": list(pair),
                "copies": mult,
                "savings": base[0] - total - cost,
                "flags": int(passed.sum()),
                "fee": str(price),
                "yes_cells": ones,
                "branches": [plans[i][0] for i in pick],
                "pass_mass": passed.tolist(),
                "accepted_mass": allpass.tolist(),
            }
        )
    sums = [sum(t["copies"] for t in out if len(t["rank_sites"]) == d) for d in (1, 2)]
    best = [
        max(
            (i for i, t in enumerate(out) if len(t["rank_sites"]) == d),
            key=lambda i: Fraction(out[i]["fee"]),
        )
        for d in (1, 2)
    ]
    return {"base": base[0], "totals": sums, "classes": out, "best": best}


def rnk(rows):
    # Small rational witnesses, elimination without sampling a field.
    basis = {}
    for row in rows:
        row = tuple(row)
        for k, r in basis.items():
            if row[k]:
                row = tuple(x - row[k] * y for x, y in zip(row, r, strict=True))
        j = next((k for k, x in enumerate(row) if x), None)
        if j is not None:
            basis[j] = tuple(Fraction(x, row[j]) for x in row)
    return len(basis)


def repeated(S, labs):
    from .horizons_geometry import solve

    h = len(labs)
    R, _ = solve([s + [int(i == j) for j in range(h)] for i, s in enumerate(S)])
    inv = [r[h:] for r in R]
    acc = {}
    P = [[0] * h for _ in range(h)]
    Q = [[0] * h for _ in range(h)]
    atoms = {}
    for j, t in enumerate(labs):
        a = Fraction(1, t)
        terms = [
            ((1, 0, 0, 1), (a, 0, 0, 1), (t, 0, 0, 1)),
            ((0, 0, a, 1), (0, 0, 1, -1), (t, 0, 0, 0)),
            ((1, 0, 0, 0), (0, a, 0, 1), (0, t, 0, -1)),
            ((0, 0, 0, 1), (a, 0, 1, 0), (-t, 0, 1, 0)),
            ((1, t, 0, 0), (-a, a, 0, 0), (0, 0, 0, 1)),
            ((-1, 0, a, 0), (0, 0, 0, 1), (t, t, 0, 0)),
            ((0, t, 0, -1), (a, 0, 0, 0), (0, 0, 1, 1)),
        ]
        for i in range(h):
            for k in range(h):
                z = S[i][j] * inv[j][k]
                if not z:
                    continue
                P[i][k] += z * t
                Q[i][k] += z * a
                atoms.setdefault(t, [[0] * h for _ in range(h)])[i][k] += z
                for s, w, n in terms:
                    G = acc.setdefault(s, [[0] * (4 * h) for _ in range(4 * h)])
                    for u, x in enumerate(w):
                        for v, y in enumerate(n):
                            G[4 * i + u][4 * k + v] += z * x * y
    for bit in range(4):
        for i in range(4 * h):
            for k in range(4 * h):
                ii, ib = divmod(i, 4)
                kk, kb = divmod(k, 4)
                assert sum(s[bit] * G[i][k] for s, G in acc.items()) == (
                    ii == kk and ib % 2 == kb % 2 and bit == ib // 2 * 2 + kb // 2
                )

    def sub(G, A, B):
        return [[G[i][j] for j in B] for i in A]

    bills = []
    for mask in range(1, 1 << h):
        K = [i for i in range(h) if mask >> i & 1]
        D = [i for i in range(h) if i not in K]
        J = [4 * i + j for i in K for j in range(4)]
        r = sum(rnk(sub(G, K, K)) for G in atoms.values())
        e = rnk([[sum(P[i][a] * Q[a][j] for a in D) for j in K] for i in K])
        price = sum(rnk(sub(G, J, J)) for G in acc.values())
        assert price == 3 * (len(K) + e) + 4 * r
        if len(D) == 1:
            v = D[0]
            pure = sum(bool(x) for x in P[v]) == int(bool(P[v][v])) or all(
                P[i][v] == 0 for i in K
            )
            assert price == 7 * (len(K) + int(not pure))
        bills.append([mask, r, e, price])
    return {"basis": S, "ratios": labs, "projections": bills}


def frames():
    return [
        repeated(S, labels)
        for S in [
            [[1, 1, 1], [0, 1, 0], [0, 0, 1]],
            [[1, 1, 0], [0, 1, 1], [0, 0, 1]],
            [[1, 1, 1], [0, 1, 1], [0, 0, 1]],
        ]
        for labels in [[1, 2, 3], [1, 1, 3], [1, 1, 1]]
    ]


def crosses():
    # Keep both ends of a path or cycle intact, charging a single common
    # exterior for all orientations and all edges present.
    from ..fiftysix import hubprice as hb

    costs, W = hb.tariffs()
    U = []
    for row in hb.EXTRA:
        for _, b in hb.GAUGES:
            w = np.zeros(72, dtype=np.int64)
            for i, c in row.items():
                a, j = divmod(i, 9)
                p = [hb.GAUGES[a][1][k] for k in b]
                t = next(k for k, (_, s) in enumerate(hb.GAUGES) if s == p)
                w[9 * t + j] = c
            U.append(w)
    W = np.unique(np.vstack([W, U]), axis=0)
    bills = W @ costs
    a = bills[:, :15].max(1)
    b = bills[:, 15]
    delta = 2 * b - 6 * a
    assert (bills[:, 16:] >= (4 * a - b)[:, None]).all()

    @cache
    def base(path, T):
        return [hb.tradeoff.core(t, T, path) for t in hb.TESTS]

    @cache
    def net(path, T):
        row = []
        for rev, G in hb.GAUGES:
            q = tuple(G[j] for j in (T[::-1] if rev else T))
            if not path:
                q = min(q[i:] + q[:i] for i in range(len(q)))
            row.extend(base(path, q))
        return W @ np.array(row) - (len(T) + int(path)) * b + len(T) * delta

    tests = {}
    menu = []
    # Enumerate exactly one representative up to square symmetries.
    for path in (False, True):
        for n in (1, 2):
            for v, _ in hb.opposite.representatives(
                n, path, None if path else np.zeros((16, 16)), 0
            ):
                if not path and n == 1 and v[0] % 5 == 0:
                    continue
                menu.append((path, v))
    for D, g in [(4, 1), (5, 1), (5, 2)]:
        cap = (a - delta) * D + (7 * delta - 6 * a) * g // 2
        assert np.array_equal(2 * cap, 2 * (a - delta) * D + (7 * delta - 6 * a) * g)

        def charge(r, cap=cap):
            mx = int(np.argmax(r - cap))
            return [int(r[mx] - cap[mx]), mx]

        data = [[int(path), list(T), *charge(net(path, T))] for path, T in menu]
        joint = []
        for label in [(True, (3,)), (False, (3, 3))]:
            for kind in (0, 1, 2):
                joint.append(
                    [
                        int(label[0]),
                        kind,
                        [
                            charge(
                                net(*label)
                                + net(kind == 1, (z,) * (2 if kind == 2 else 1))
                            )
                            for z in [3, 6, 9, 12]
                        ],
                    ]
                )
        tests[f"{D}:{g}"] = {"cases": data, "two": joint}
    return {"charges": bills.tolist(), "weights": W.tolist(), "tests": tests}
