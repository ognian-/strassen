"""A lifetime veto, the actual short-clock outage and a protected withdrawal."""

from functools import lru_cache
from itertools import product

from pysat.solvers import Solver

from ..sixtyone import horizons as V
from ..sixtyone import horizons_prime as P
from ..sixtyone import horizons_roster as R
from ._write import emit


def channel():
    rows = []
    for correct, stop in product((False, True), repeat=2):
        tags = {}
        for i, k in product(range(2), repeat=2):
            c = (i, k if i == stop else 0)
            tags.setdefault(c, set()).add(k * int(i != correct))
        allowed = all(len(s) == 1 for s in tags.values())
        assert allowed == (stop != correct)
        rows.append([correct, stop, allowed])
    return {
        "channels": rows,
        "controls": [V.lanes(n) for n in (2, 9, 21)],
        "halt": V.guard(7, 3),
    }


def prime():
    lx = P.lx
    word = lx.register()
    R = [lx.adv.windows(word, i) for i in (73728, 90112)]
    tables = [
        [
            (a, b)
            for h, k in ((64, 33), (128, 64))
            for c, a, b in [lx.adv.boxes(r, h, k, 2)]
        ]
        for r in R
    ]
    gaps = [P.gap(p, r) for p, r in zip(tables, R, strict=True)]
    menus = []
    for p, r, g in zip(tables, R, gaps, strict=True):
        a, b = p[0]
        u, v = g["read"]
        assert g["date"] == 31
        B = []
        for j in range(128):
            delta = int(r[j, v] - r[j, u])
            l, h = int(a[j, 31]), int(b[j, 31])
            D = set(range(l, 65 if h == 63 else h + 3))
            if (l, h) == (31, 33):
                D.remove(32 + delta % 3)
            B.append((D, delta))
        menus.append(B)

    def query(i, j, when, timing=False):
        vals = [(r[:, j] - r[:, i]).tolist() for r in R]

        def y(b, x):
            return 1 + 128 * b + x

        def z(b, x):
            return 300 + vals[b][x]

        def f(b, x):
            return 500 + (128 * b + x if timing else menus[b][x][1])

        def plan(b, cell, bit):
            def common(ids, start, n):
                if not n:
                    return []
                D = set.intersection(*(menus[b][x][0] for x in ids))
                Q = [u for u in sorted(D) if u > start]
                if 64 in Q:
                    Q.extend([64] * 2)
                return Q[:n] if len(Q) >= n else None

            initial = common(cell, -1, when)
            if initial is None:
                return
            ans = [initial]
            for w in (0, 1):
                ids = [x for x in cell if bit(x) == w]
                if ids:
                    sub = common(ids, min(63, initial[-1]), 3 - when)
                    if sub is None:
                        return
                    ans.append(sub)
                else:
                    ans.append([])
            return ans

        with Solver(name="g3") as S:
            for b, p in enumerate(tables):
                S.add_clause([y(b, 0)])
                for l, h in p:
                    for date in (True, False):
                        H = (
                            lx.adv.graph(l[:, :j], h[:, :j])
                            if date
                            else lx.adv.graph(l, h)
                        )
                        for x, u in enumerate(H):
                            for q in lx.adv.vertices(u & ((1 << x) - 1)):
                                for s in (1, -1):
                                    line = [s * y(b, x), s * y(b, q)]
                                    if date:
                                        S.add_clause(line)
                                    else:
                                        for t in (1, -1):
                                            S.add_clause(
                                                line + [t * z(b, x), t * z(b, q)]
                                            )
            for b in range(2):
                for x in range(128):
                    # Ask only where the actual increment is known.
                    S.add_clause([f(b, x), -f(b, x)])
            cuts = 0
            while S.solve():
                m = set(S.get_model())
                cells = []
                ok = True
                for b in range(2):
                    bit = lambda x, b=b, m=m: when < 3 and f(b, x) in m
                    for a, c in product(range(2), repeat=2):
                        U = [
                            x
                            for x in range(128)
                            if (y(b, x) in m) == a and (z(b, x) in m) == c
                        ]
                        if not U:
                            continue
                        good = plan(b, U, bit)
                        if good:
                            cells.append([b, a, c, len(U), good])
                            continue
                        for q in U.copy():
                            sub = [x for x in U if x != q]
                            if sub and not plan(b, sub, bit):
                                U = sub
                        jobs = [
                            r(b, x)
                            for x in U
                            for r in ((y, z, f) if when < 3 else (y, z))
                        ]
                        S.add_clause([-k if k in m else k for k in jobs])
                        cuts += 1
                        ok = False
                if ok:

                    def ones(v, m=m):
                        return sorted({q for q in v if q in m})

                    return {
                        "price": when,
                        "cuts": cuts,
                        "ordinary": [v - 1 for v in ones(range(1, 257))],
                        "dry": [
                            v - 300
                            for v in ones(z(b, x) for b in range(2) for x in range(128))
                        ],
                        "live": []
                        if when == 3
                        else [
                            v - 500
                            for v in ones(f(b, x) for b in range(2) for x in range(128))
                        ],
                        "cells": cells,
                    }
        return {"price": when, "cuts": cuts}

    return {
        "tests": [
            [
                i,
                j,
                [query(i, j, h) for h in (3, 2, 1)]
                + [query(i, j, h, True) for h in (2, 1)],
            ]
            for i, j in [(1, 11), (2, 12), (1, 13), (0, 14)]
        ],
        "gaps": gaps,
    }


def roster():
    pur = R.pur
    data = pur.past(54, "priorityclauses")
    E, _ = pur.letters(
        "recent", data, [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    )
    raw, sig, _, arrive = pur.alphabets()
    K = list(E)
    k, price, plan = R.tariff()["plans"][0]
    assert (k, price) == (11, 254)
    origins = sorted({(g, i) for g, c, i in plan})
    src = sorted({i for g, i in origins})

    @lru_cache(None)
    def near(r, a):
        return min(
            (len(pur.swaps(raw[r], raw[i])), i) for i, x in enumerate(sig) if a == x
        )

    tests = []
    for F, b in [(R.BASE, 559), ((451, 487, 563, 577, 703, 775), 558)]:
        P = pur.private(tuple(K[i] for i in F))
        U = pur.union(K[i] for i in F)
        C = P[2] & K[b]
        R0 = P[2] & ~K[b]
        X = [j for j, x in enumerate(K) if x & ~U]
        assert all(K[j] & R0 == R0 for j in X)
        for seed in sorted({s for s, m in arrive}):
            candidate = [
                j
                for j in X
                if C & ~K[j]
                and any(c == seed and (c, m) in arrive for a, m, c in E[K[j]])
            ]
            forced = [
                min(
                    (
                        (*near(r, a), j, m)
                        for j in candidate
                        for a, m, c in E[K[j]]
                        if c == seed and (c, m) in arrive
                    ),
                    default=None,
                )
                for r in (35, 59)
            ]
            first = []
            for g, p in enumerate(P):
                D = p if g != 2 else C
                eligible = [
                    j
                    for j, x in enumerate(K)
                    if D & ~x
                    and (x & R0 or x & ~U)
                    and any(c == seed and (c, m) in arrive for a, m, c in E[x])
                ]
                first.append(len(eligible))
            tests.append([F[0], seed, len(candidate), forced, first])

    def shared(F, weak):
        U = pur.union(K[i] for i in F)
        P = pur.private(tuple(K[i] for i in F))
        X = [j for j, x in enumerate(K) if x & ~U]
        C = P[2] & K[weak]
        targets = [
            [
                j
                for j, x in enumerate(K)
                if not x & ~U
                and not (x & (pur.union(P) ^ P[2]))
                and not (C & ~x)
                and (x & P[2] & ~C).bit_count() == h
                and any(a == 20 for a, m, t in E[x])
            ]
            for h in range(5)
        ]
        neutral = [
            next(
                (
                    j
                    for j, x in enumerate(K)
                    if not x & (~U | P[2])
                    and any(near(r, a)[0] <= 3 for a, m, t in E[x])
                ),
                None,
            )
            for r in src
        ]
        rows = []
        for c in sorted({s for s, m in arrive}):
            for limit in (3, 10):
                use = {
                    r: {
                        K[j] & ~U
                        for j in X
                        for a, m, t in E[K[j]]
                        if (t, m) in arrive and near(r, a)[0] <= limit
                    }
                    for r in src
                }
                S = sorted(set.intersection(*use.values()))

                def first(g, r, c=c, limit=limit, S=S):
                    for j in X:
                        if not (P[g] if g != 2 else P[g] & K[weak]) & ~K[j]:
                            continue
                        y = K[j] & ~U
                        if y not in S:
                            continue
                        for a, m, t in E[K[j]]:
                            if c != t or (t, m) not in arrive or near(r, a)[0] > limit:
                                continue
                            for z in S:
                                if y & ~z and z & ~y and any(v & ~(y | z) for v in S):
                                    return [j, m, near(r, a)[1]]

                v = [first(*q) for q in origins]
                rows.append([c, limit, v])
                if all(v):
                    break
        return {"targets": targets, "neutral": neutral, "rows": rows}

    return {
        "origins": origins,
        "necessary": tests,
        "first": shared(R.BASE, 559),
        "second": shared((451, 487, 563, 577, 703, 775), 558),
    }


def run():
    return {"operation": channel(), "priorities": prime(), "issue": roster()}


if __name__ == "__main__":
    emit(run)
