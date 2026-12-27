"""Leading terms constrained by one filtered span and a common installation flag."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product

import numpy as np

from ..fiftyfour.pivots import (
    READINGS,
    START,
    Filtration,
    cliques,
    cones,
    facets,
    layout,
    place,
    possible,
    rows,
    toll,
    vectors,
)


class Tilt(Filtration):
    def order(self, w):
        k = 100 * toll(w) - w.count("p") + 2 * (w.count("s") + w.count("t"))
        k = 32 * k + len(w)
        for t in self.key:
            k = k * 32 + w.count(t)
        return k


class Bias(Filtration):
    def __init__(self, var, bump):
        self.var = var
        self.bump = bump
        super().__init__("u")

    def order(self, w):
        k = (
            1000 * len(w)
            + 3 * w.count(self.var)
            + self.bump * sum(w.count(t) for t in "pst")
        )
        for t in self.key:
            k = k * 32 + w.count(t)
        return k


def quadratic():
    x = facets()
    a, _, w, t, *_ = x
    words = list(possible(a, w, t, 9))
    P = 2 * vectors(a, words)
    lim = 2**21
    O = Filtration("u")
    O.verify()

    @cache
    def neighbors(i):
        _, _, h, v, *_ = place(x, P[i])
        return frozenset(
            int(j)
            for j in np.flatnonzero(np.maximum(h, P @ v.T).sum(axis=1) <= lim)
            if i != j
        )

    @cache
    def high(i):
        return len(neighbors(i)) >= 8

    Z = {}
    for v in ("aaarryyyy", "aauuuuyyy", "dduuuuuuu"):
        i = words.index(v)
        ii = sorted((j for j in neighbors(i) if high(j)), reverse=True)
        assert not any(set(words[j]) & set("pst") for j in ii)
        stats = Counter()
        cases = cliques(x, words, P, i, ii, O, stats, exhaust=True)
        assert cases and all(len(r) == 9 and v in r for r in cases)
        A = O
        B = Tilt("u")
        if v == "aaarryyyy":
            A = Bias("r", 0)
            B = Bias("r", 2002)
        elif v == "dduuuuuuu":
            B = Bias("u", 2008)
        A.verify()
        B.verify()
        assert not any(
            A.order(q) > A.order(v) and O.order(q) < O.order(v) and high(j)
            for j, q in enumerate(words)
        )
        if v != "aauuuuyyy":
            assert max(B.order(words[j]) for j in ii) < min(
                B.order(h * 2) for h in "pst"
            )
            assert B.order(v) + min(B.order(h) for h in "pst") > 2 * max(
                B.order(words[j]) for j in ii
            )
        rows = []
        for r in cases:
            forms = Counter(
                "".join(sorted(z + h))
                for z, h in combinations_with_replacement([*r, *a], 2)
                if len(z + h) > 9
            )
            assert all(len(q) <= 6 for q in r if q != v)
            costly = [k for k, m in forms.items() for _ in range(m - 1)]
            need = (
                B.flagged(r, a) and B.support([*a, *r], READINGS.values())
                if v != "aaarryyyy"
                else None
            )
            rows.append([r, need, costly])
        # Every first replacement of v also determines the slope for all changes
        # of every other row, including possible simultaneous replacements.
        n = Counter()
        for j, s in enumerate(words):
            if toll(s) > 10:
                continue
            if A.order(s) >= A.order(v) or B.order(s) <= B.order(v) or not high(j):
                continue
            n["leading"] += 1
            da = A.order(v) - A.order(s)
            db = B.order(s) - B.order(v)

            @cache
            def opts(q, j=j, da=da, db=db, A=A, B=B):
                return [
                    h
                    for h in sorted(neighbors(j))
                    if A.order(q) >= A.order(words[h])
                    and (A.order(q) - A.order(words[h])) * db
                    == (B.order(words[h]) - B.order(q)) * da
                ]

            trial = (
                cases
                if v != "aaarryyyy"
                else [[v, *[words[k] for k in q]] for q in combinations(ii, 8)]
            )
            for r in trial:
                choices = [opts(q) for q in r if q != v]
                if not all(choices):
                    continue
                n["sets"] += 1
                for indices in product(*choices):
                    if any(g not in neighbors(h) for g, h in combinations(indices, 2)):
                        continue
                    n["pairs"] += 1
                    box = x
                    for k in (j, *indices):
                        if np.maximum(P[k] @ box[3].T, box[2]).sum() > lim:
                            break
                        box = place(box, P[k])
                    else:
                        n["all"] += 1
        Z[v] = {
            "seeds": rows,
            "neighbors": [words[j] for j in ii],
            "filtered": dict(stats),
            "transitions": dict(n),
        }
        assert not n["all"]
    return Z


def cubic_points():
    labels, V = rows(3)
    b, w, t = zip(*list(cones(V, START[3])), strict=True)
    inv = np.array(
        [
            (int(weight) * V[list(face), :].inv()).tolist()
            for face, weight in zip(b, w, strict=True)
        ],
        np.int64,
    )
    x = layout(
        "".join(labels),
        np.array(V.tolist(), np.int64),
        np.array(b),
        np.array(w),
        np.array(t),
        inv,
    )
    _, _, w, t, *_ = x
    lim = 3**11
    low = np.minimum.accumulate(t[:, ::-1], axis=1)[:, ::-1]
    L = []

    def visit(s, first, dots, r):
        if not r:
            L.append(s)
            return
        for i in range(first, len(labels)):
            z = dots + t[:, i] * 3
            if np.maximum(w, z + 3 * (r - 1) * low[:, i]).sum() <= lim:
                visit(s + labels[i], i, z, r - 1)

    for r in range(2, 82):
        visit("", 0, np.zeros_like(w), r)
    return x, lim, L, 3 * vectors(labels, L)


class Third(Filtration):
    def __init__(self, name):
        super().__init__(name)
        self.terms = cache(self.terms)

    def terms(self, pool):
        inds = sorted(map(self.order, pool))
        terms = Counter(
            sum(t) for h in (2, 3) for t in combinations_with_replacement(inds, h)
        )
        top = max((x for x, v in terms.items() if v > 1), default=0)
        return inds, terms, top

    def supply(self, pool):
        return self.terms(tuple(sorted(pool)))

    def possible_product(self, triple, v):
        c = self.order(v)
        return c in triple[1] or c < triple[2]


def cubic_filters(x, goals, sets, M):
    flags = []
    for r in sets:
        if not M.flagged(r, x, goals):
            continue
        for row in permutations(r):
            if all(M.flagged(row[:k], x, (v,)) for k, v in enumerate(row)):
                flags.append(row)
    return sorted(flags)


def compatible(U, V, A, B):
    for j in range(1, len(U) + 1):
        s, t = set(U[:j]), set(V[:j])
        alpha = sorted(s - t, key=A.order)
        beta = sorted(t - s, key=A.order)
        if any(A.order(x) < A.order(y) for x, y in zip(alpha, beta, strict=True)):
            return False
        alpha.sort(key=B.order)
        beta.sort(key=B.order)
        if any(B.order(x) > B.order(y) for x, y in zip(alpha, beta, strict=True)):
            return False
    return True


def cubic():
    x, lim, words, P = cubic_points()
    axes = x[0]
    gates = list(READINGS.values())[:5]
    assert len(axes) == 7
    by = Counter(map(len, words))
    num = {d: sum(n for j, n in by.items() if j <= d) for d in range(1, 17)}
    assert max(by) == 16
    A, B = Third("u"), Third("y")
    A.verify()
    B.verify()
    counts = []

    def options(box, d):
        h, t = box[2:4]
        return np.flatnonzero(np.maximum(P[: num[d]] @ t.T, h).sum(axis=1) <= lim)

    survivors = []
    for d in (16, 15):
        good = set()
        g0 = g1 = g2 = 0
        for i, s in enumerate(words):
            if len(s) != d:
                continue
            box = place(x, P[i])
            cheap = options(box, 3)
            g0 += bool(len(cheap))
            for j in cheap:
                partial = place(box, P[j])
                for k in options(partial, 3 * len(words[j])):
                    if k == j:
                        continue
                    g1 += 1
                    rest = place(partial, P[k])
                    for l in options(rest, d):
                        if l in (i, j, k):
                            continue
                        g2 += 1
                        good.add(tuple(sorted(words[h] for h in (i, j, k, l))))
        U = cubic_filters(axes, gates, sorted(good), A)
        V = cubic_filters(axes, gates, sorted(good), B)
        poss = [(u, v) for u in U for v in V if compatible(u, v, A, B)]
        if d == 15:
            survivors = [(u, v) for u, v in poss if sorted(map(len, u))[-2] > 5]
            assert all(sorted(map(len, u)) == sorted(map(len, v)) for u, v in poss)
        counts.append(
            [
                d,
                g0,
                g1,
                g2,
                len(good),
                len(U),
                len(V),
                len(poss),
                len({u for u, v in poss}),
                len({v for u, v in poss}),
                next(iter(poss), None),
            ]
        )
    A.terms.cache_clear()
    return {"by_degree": sorted(by.items()), "flags": counts, "degree15": survivors}


def run(times, inputs):
    return {"quadratic": quadratic(), "cubic": cubic()}
