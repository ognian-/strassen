"""Recompute the live policies, using the LXII physical clocks and literal swaps."""

import operator
from functools import lru_cache, reduce
from itertools import product

from pysat.solvers import Solver

from ..sixtyone import horizons as V
from ..sixtyone import horizons_prime as P
from ..sixtyone import horizons_roster as R
from ..sixtytwo import horizons_reserves as G
from ._write import emit


def channel():
    rows = []
    for n, h, x, guess in product((1, 2, 7), range(10), range(4), range(2)):
        f = (2 * x - 1) * (1 - 2 * guess)
        sign = tuple(int(k > 0) for k in (2 * h + 1 - 2 * n, f, -f))
        correct = bool(guess) == bool(x)
        assert sign == (int(h >= n), int(not correct), int(correct))
        rows.append([n, h, x, guess, *sign])
    return {
        "scores": rows,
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

    def query(i, j, when, rules):
        vals = [(r[:, j] - r[:, i]).tolist() for r in R]

        def y(b, x):
            return 1 + 128 * b + x

        def z(b, x):
            return 300 + vals[b][x]

        def f(b, x):
            return 500 + 128 * b + x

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
            # r=-1 is client-specific, r=0 is register-specific,
            # r>0 is a menu of r common predicates, selected after dry.
            size = 2 if rules == 0 else max(0, rules)

            def sel(b, a, c, j):
                return 1000 + ((4 * b + 2 * a + c) * 8 + j)

            def entry(j, d):
                assert 0 <= d < 128
                return 1200 + j * 128 + d

            for b, a, c in product(range(2), repeat=3):
                if not size:
                    continue
                choices = [b] if rules == 0 else range(size)
                S.add_clause([sel(b, a, c, j) for j in choices])
                for k in choices:
                    for x, (_, d) in enumerate(menus[b]):
                        disable = [
                            -sel(b, a, c, k),
                            (-1 if a else 1) * y(b, x),
                            (-1 if c else 1) * z(b, x),
                        ]
                        for s in (-1, 1):
                            S.add_clause(disable + [s * f(b, x), -s * entry(k, d)])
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
                        "live": [v - 500 for v in ones(range(500, 756))],
                        "predicates": [
                            [d for d in range(128) if entry(k, d) in m]
                            for k in range(size)
                        ],
                        "selectors": [
                            [
                                b,
                                a,
                                c,
                                next(
                                    k
                                    for k in ([b] if rules == 0 else range(size))
                                    if sel(b, a, c, k) in m
                                ),
                            ]
                            for b, a, c in product(range(2), repeat=3)
                        ]
                        if size
                        else [],
                        "plans": cells,
                    }
            return {"price": when, "cuts": cuts}

    trials = []
    for i, j in [(1, 11), (2, 12), (1, 13), (0, 14)]:
        row = []
        for when, rules in [(3, -1), (2, -1), (1, -1), (1, 0)] + [
            (1, k) for k in range(1, 9)
        ]:
            if rules == 2 and "plans" in row[3][2]:
                break
            out = query(i, j, when, rules)
            row.append([when, rules, out])
            if rules > 0 and "plans" in out:
                break
        trials.append([i, j, row])
    return {"tests": trials, "gaps": gaps}


def roster():
    pur = R.pur
    data = pur.past(54, "priorityclauses")
    E, _ = pur.letters(
        "recent", data, [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    )
    raw, sig, _, arrive = pur.alphabets()
    K = list(E)
    plans = R.tariff()["plans"]
    plan = reduce(operator.iadd, [w for k, p, w in plans], [])
    origins = sorted({(g, i) for g, c, i in plan})
    src = sorted({i for g, i in origins})

    @lru_cache(None)
    def near(r, a):
        return min(
            (len(pur.swaps(raw[r], raw[i])), i) for i, x in enumerate(sig) if a == x
        )

    def build(F, weak, seed, limit):
        U = pur.union(K[i] for i in F)
        P = pur.private(tuple(K[i] for i in F))
        R = P[2] & ~K[weak]

        def pool(r):
            return [
                (j, m, near(r, a)[1], near(r, a)[0])
                for j, x in enumerate(K)
                for a, m, t in E[x]
                if t == seed and (t, m) in arrive and near(r, a)[0] <= limit
            ]

        allrows = {r: pool(r) for r in src}
        X = {r: {} for r in src}
        for r, row in allrows.items():
            for v in row:
                if y := (K[v[0]] & ~U):
                    assert not R & ~K[v[0]]
                    X[r].setdefault(y, v)
        S = sorted(set.intersection(*(set(M) for M in X.values())))
        neutral = [
            next((v for v in row if not K[v[0]] & (~U | P[2])), None)
            for row in allrows.values()
        ]
        first = []
        for g, r in origins:
            choices = [
                (v, K[v[0]] & ~U)
                for v in allrows[r]
                if (P[g] if g != 2 else P[g] & K[weak]) & ~K[v[0]] and K[v[0]] & ~U in S
            ]
            first.append(
                next(
                    (
                        [v, [S.index(q) for q in (x, y, z)]]
                        for v, x in choices
                        for y in S
                        if x & ~y and y & ~x
                        for z in S
                        if z & ~(x | y)
                    ),
                    None,
                )
            )
        return {
            "seed": seed,
            "start": F[0],
            "limit": limit,
            "neutral": neutral,
            "common": S,
            "later": [[X[r][s] for s in S] for r in src],
            "first": first,
        }

    return {
        "origins": origins,
        "raw": src,
        "prices": [[k, p] for k, p, w in plans],
        "tests": [
            build(F, w, s, l)
            for F, w in [(R.BASE, 559), ((451, 487, 563, 577, 703, 775), 558)]
            for s, l in [(1, 3), (9, 20)]
        ],
    }


def run():
    return {
        "operation": channel(),
        "issue": roster(),
        "priorities": prime(),
        "quotas": G.run(),
    }


if __name__ == "__main__":
    emit(run)
