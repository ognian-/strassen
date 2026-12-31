"""Deadline with editable comparisons, and two more outside positions."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise

from ..fiftyfive.stopaddress import games
from ..fiftyfour._equal import Library
from ..fiftysix._datescope import instance
from ..fortyseven.common import past


def trial(V, T, A, t):
    rows, n = instance(V, A)
    allmask = (1 << len(rows)) - 1
    yes = [
        sum(1 << j for j, (_, x) in enumerate(rows) if x >> k & 1) for k in range(28)
    ]
    reject = [
        sum(1 << j for j, (b, x) in enumerate(rows) if not b >> k & 1) for k in range(n)
    ]

    def terminal(X):
        return any(not (X & r) for r in reject)

    @cache
    def short(X, U, q):
        if not U or terminal(X):
            return True
        if not q or (q == 1 and not terminal(U)):
            return False
        for y in yes:
            if short((X & ~y) | U, U & ~y, q - 1) and short((X & y) | U, U & y, q - 1):
                return True
        return False

    def accept(X, U, i, d, q=t):
        if not U or terminal(X):
            return True
        if q <= 2:
            return short(X, U, q)
        k, l, r = T[i]
        # Exempt the entire suffix at an old premature terminal.
        if k < 0:
            return True
        y = yes[k]
        if accept((X & ~y) | U, U & ~y, l, d, q - 1) and accept(
            (X & y) | U, U & y, r, d, q - 1
        ):
            return True
        if d:
            for j, y in enumerate(yes):
                if j == k:
                    continue
                if accept((X & ~y) | U, U & ~y, l, False, q - 1) and accept(
                    (X & y) | U, U & y, r, False, q - 1
                ):
                    return True
        return False

    roots = []
    for k, j in combinations(range(29), 2):
        X, U, i = allmask, allmask, 0
        # The two negative answers suffice, including repetitions.
        for p in (k, j - 1):
            X, U, i = (X & ~yes[p]) | U, U & ~yes[p], T[i][1]
        assert U and not accept(X, U, i, False, t - 2)
        roots.append((U.bit_count(), X.bit_count()))
    assert not accept(allmask, allmask, 0, True)
    h = [len(rows), n, t, len(roots), short.cache_info().currsize]
    short.cache_clear()
    return [h, [[x, y, c] for (x, y), c in sorted(Counter(roots).items())]]


def calendar():
    prices = {tuple(l): v for l, v in past(56, "firstfour")["prices"]}
    lib = Library(past(54, "shelves"))
    prices[1, 1, 1, 0] = -lib.price(lib.pool, (), (1, 1, 1, 0))[0]

    @cache
    def full(p, q, b):
        score = 0
        for W in combinations(
            [
                (g, i)
                for g, n in enumerate((4, 4, 3, 2, 2))
                for i in range(n - 1)
                if (g, i) not in [p, q]
            ],
            2,
        ):
            rows = [[0] * n for n in (4, 4, 3, 2, 2)]
            for (g, i), v in zip((p, q, *W), (b, 3 - b, 1, 1), strict=True):
                rows[g][i] = v
            score = max(score, sum(prices[tuple(r)] for r in rows if any(r)))
        return score

    def one(w):
        live = []
        for j, g in enumerate(w):
            i = w[:j].count(g)
            live.append((g, i) if i + 1 < w.count(g) else None)
        tag = tuple(
            p if p is None or p[0] < 2 else "triple" if p == (2, 0) else "short"
            for p in live
        )
        i = w.index(2)
        table = {
            k: (full(p, q, 1), full(p, q, 2))
            for k, (p, q) in enumerate(pairwise(live))
            if p and q
        }
        return (tag, w[i + 1] == 2), table

    supports = (
        "01010101.......",
        "0.1.0.1.0.1.0.1",
        ".0.1.0.1.0.1.01",
        "01.......010101",
        "0.1..0..1.0.101",
        "01..01..01..0.1",
        "0..1..0..1.0101",
        "..01.01.01.0.1.",
        ".....0.1.010101",
        "0.....1.0101.01",
    )
    witness = []
    census = []
    for s in supports:
        cells = {}
        detail = {}
        contradictions = set()
        oriented = {}
        for C in combinations(range(7), 3):
            for d in ((3, 4, 3, 4), (3, 4, 4, 3), (3, 3, 4, 4)):
                D = iter(d)
                seq = iter(2 if i in C else next(D) for i in range(7))
                w = tuple(int(i) if i != "." else next(seq) for i in s)
                tag, F = one(w)
                best = {j: max(v) for j, v in F.items()}
                assert cells.setdefault(tag, best) == best
                for j, v in F.items():
                    z, h = detail.setdefault((tag, j), (w, v))
                    if h != v:
                        contradictions.add(tag)
                        if not witness:
                            witness = [z, w, j, h, v, max(v)]
                    paid = tuple(
                        j
                        for j, p in enumerate(tag[0])
                        if p == "short"
                        and any(
                            tag[0][k] in ((0, 0), (1, 0))
                            for k in (j - 1, j + 1)
                            if 0 <= k < len(w)
                        )
                        and w[j] == 2
                    )
                    assert oriented.setdefault((tag, paid, j), v) == v
        census.append([len(cells), len(contradictions)])
    assert witness
    return {"supports": census, "fixed": witness, "three": prices[1, 1, 1, 0]}


def run(times, inputs):
    prev = past(58, "choicesprefix")
    answer = []
    for (shape, A, V, T), (s, checks) in zip(games(), prev, strict=False):
        assert shape == s
        costs = [b for b, h, tree, Q, m in checks if tree and Q]
        assert min(costs) == 17
        answer.append([s, trial(V, T, A, 9 + (s[0] == 3)), len(costs)])
    return {"calls": answer, "calendar": calendar()}
