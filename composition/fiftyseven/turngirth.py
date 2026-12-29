"""Earliest interaction with a vanishing pair, and constraints of arbitrary arity."""

from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product
from math import prod

from . import _turnmatrix as tm
from . import turncube as c

REQUIRES = ("turncube",)


def early():
    # Up to seven runs the nontrivial incoming subsets are singletons
    # or complements and every external centre has just one visit.
    T = (1, 2, 3)
    counts = []
    for h in (6, 7):
        words = total = 0
        for w in c.compact(h, (1, 2, 3, 4)):
            if min(w.count(t) for t in T) < 2:
                continue
            if not w.index(1) < w.index(2) < w.index(3):
                continue
            words += 1
            L = tm.labelled(tm.edges(w), T, lambda x, y: x)
            for _, _, x, _ in c.law(L, T):
                assert x == [1, 1, 1]
                total += 1
        counts.append([h, words, total])
    return counts


def trails(word):
    bag = Counter(zip((0, *word), (*word, 0), strict=True))

    def go(t, n, v):
        if not n:
            assert v == 0
            yield t[:-1]
            return
        for i, j in bag:
            if i == v and bag[i, j]:
                bag[i, j] -= 1
                yield from go(t + (j,), n - 1, j)
                bag[i, j] += 1

    yield from go((), len(word) + 1, 0)


def die(w, T, mode, fix):
    paths = tm.edges(w, T if fix else None)
    board = [q for q in trails(w) if tm.edges(q, T if fix else None) == paths]
    rows = list(c.materialize(board, T, mode))
    z = tm.labels(paths, T, mode)
    a = list(c.law(z, T))
    assert {key: (n, d) for key, n, d, _ in a} == {
        key: (n, d) for key, n, d in c.observed(rows)
    }
    a.sort(key=lambda t: (sum(t[2]), t[0]))
    cells, k, x, v = a[0]
    r = c.report(board, rows, T, cells, k, x, v)
    r["input"] = w
    r["mode"] = mode
    r["frozen"] = fix
    r["types"] = Counter(s.count(0) for _, _, s, _ in a)
    return r


def independent(r):
    # Recombination of a double ring. One complete circuit iff the bit sum is odd.
    rows = [w for w in product((0, 1), repeat=r) if sum(w) % 2]
    assert len(rows) == 2 ** (r - 1)
    for i in range(r):
        assert len({w[:i] + w[i + 1 :] for w in rows}) == len(rows)
    # Bit one is a swap. The event records a straight turn at label zero.
    raw = Q(sum(prod(1 - 2 * t for t in w) for w in rows), 2**r * len(rows))
    return [r, len(rows), str(raw), str(raw / 2**r)]


def nonrectangular():
    V = range(3)
    hist = Counter()
    for f, g in product(permutations(V), repeat=2):
        if all(g[f[i]] != i for i in V):
            x = sum(f[i] == i for i in V)
            y = sum(g[i] == (1, 0, 2)[i] for i in V)
            hist[x, y] += 1
    for a, b in [(1, 0), (0, 1), (1, 1)]:
        assert sum(x**a * y**b * n for (x, y), n in hist.items()) == hist.total()
    assert not hist[3, 3] and hist[3, 1] and hist[1, 3]
    return [[x, y, n] for (x, y), n in sorted(hist.items())]


def full_tests():
    W = [
        ((3, 2, 4, 3, 1, 2, 5, 4), (3, 2, 4), 1),
        ((1, 2, 4, 1, 3, 2, 5, 4), (1, 2, 4), 2),
        ((1, 4, 2, 1, 3, 4, 3, 2), (1, 4, 2), 2),
        ((2, 3, 4, 2, 5, 3, 5, 4), (2, 3, 4), 1),
    ]
    cases = []
    for w, T, mode in W:
        a, b = [die(w, T, mode, f) for f in (False, True)]
        assert b["zero"] == 3 and abs(Q(b["third"])) == Q(1, 64)
        if w[4] != w[6]:
            assert a["zero"] == 3 and a["binary"] == b["binary"]
        else:
            assert a["zero"] == 2
        cases.append([a, b])
    return cases


def largecells():
    # Repeated factorial powers at two vertices of degree four.
    # A and B have four labelled exits, a common cycle chooses the pairings.
    t = 4
    V = range(t)
    samples = []
    for f, g in product(permutations(V), repeat=2):
        v = x = 0
        while True:
            x += 1
            v = g[f[v]]
            if not v:
                break
        if x == t:
            samples.append((f, g))
    # Two boxes of selected incoming and outgoing arrows at each end.
    # With no exposed loops the off-diagonal imbalance is the ordinary
    # intersection less the product divided by t, and each diagonal is 1.
    trials = 0
    A = {0, 1}
    for B in ({0, 1}, {0, 2}, {2, 3}):
        for C in ({0, 1}, {0, 2}, {2, 3}):
            hist = Counter(
                (sum(f[i] in A for i in A), sum(g[i] in C for i in B))
                for f, g in samples
            )
            for j, k in product(range(3), repeat=2):
                empirical = Q(
                    sum(
                        n * tm.falling(x, j) * tm.falling(y, k)
                        for (x, y), n in hist.items()
                    ),
                    len(samples),
                )
                # After the first matching on a double vertex every link is uniform.
                p, q = tm.weights(t, 0, 2, 2, j, False)
                r, s = tm.weights(t, 0, 2, 2, k, False)
                expected = (p - q) * (r - s) - q * s * (len(A & B) - 1) * (
                    len(A & C) - 1
                )
                assert empirical == expected
                trials += 1
            if len(A & B) == 1 or len(A & C) == 1:
                for x, y in product(range(3), repeat=2):
                    assert hist[x, y] * len(samples) == sum(
                        hist[x, v] for v in range(3)
                    ) * sum(hist[v, y] for v in range(3))
    return [len(samples), trials]


def run(times, inputs):
    return {
        "minimum": early(),
        "examples": full_tests(),
        "parity": [independent(r) for r in range(2, 13)],
        "composite": nonrectangular(),
        "rectangles": largecells(),
    }
