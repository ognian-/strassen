"""Ternary subsequence parity in the physical two-cut octonion connection."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise, product

from ..lvi_pilot import transport as t

I, A, B = t.I, t.A, t.B
C = t.compose(B, t.compose(A, B))
Z = t.compose(t.compose(A, A), t.compose(C, C))


def star(w):
    return "".join("A" if x == "B" else "B" for x in w[::-1])


def necklace(w):
    return min(w[i:] + w[:i] for i in range(len(w)))


def compose(w):
    g = I
    for v in w:
        g = t.compose(A if v == "A" else B, g)
    return g


def normal(w):
    # Number of A's moved across a final odd power of B.
    j = sum(w[i + 1 :].count("B") % 2 for i, x in enumerate(w) if x == "A")
    a, b = w.count("A"), w.count("B")
    ans = compose("B" * (b % 2) + "A" * ((a - j) % 4) + "BAB" * (j % 4))
    assert ans == compose(w)
    return ans


def difference(w):
    a = b = 0
    for x in w:
        if x == "A":
            a += 1
        else:
            b += a * (a - 1) // 2
    k = 0
    for x in reversed(w):
        if x == "B":
            k += 1
        else:
            b += k * (k - 1) // 2
    return b % 2


def family(n):
    for sites in combinations(range(n), n // 2):
        w = "".join("A" if x in sites else "B" for x in range(n))
        if w < star(w):
            yield w


def ledger(w):
    p = t.path(w)
    v = [(u - x, r - y) for (x, y), (u, r) in pairwise(p)]
    hits = [t.edge(a, b) for a, b in pairwise(p)]
    assert [g for g in hits if g != I] == [A if x == "A" else B for x in w]
    return v, sorted((x % 4, y, a, b) for (x, y), (a, b) in zip(p[:-1], v, strict=True))


@cache
def marks(g, mode):
    E = t.E
    u = t.act(g, E[2])
    x = t.add(E[0], t.scale(2, u))  # twice the fixed-sphere state
    a, b, d = E[1], E[2], t.scale(2, E[7])
    if mode == "all":
        a, b = t.act(g, a), t.act(g, b)
    if mode != "fixed":
        d = t.act(g, d)
    return t.seam(x, a, b, d, False)


@cache
def futures():
    queue = [(I, "")]
    seen = {I}
    for g, v in queue:
        for x, tau in zip("AB", (A, B), strict=True):
            f = t.compose(tau, g)
            if f not in seen:
                queue.append((f, v + x))
                seen.add(f)
    assert len(queue) == 32
    return queue


@cache
def least(g):
    h = t.compose(Z, g)
    assert marks(g, "all") == marks(h, "all")
    first = []
    rev = []
    for f, word in futures():
        x, y = t.compose(f, g), t.compose(f, h)
        a, b = marks(x, "fixed"), marks(y, "fixed")
        if a != b:
            assert a == [b[0], b[2], b[1]]
            if not first:
                first = [word, a, b]
            if not rev and marks(x, "final") == b and marks(y, "final") == a:
                rev = [word, b, a]
    assert len(first[0]) == {2: 1, 3: 2, 4: 0, 5: 1}[abs(g[1])]
    return first, rev


def run(times, inputs):
    assert all(map(t.automorphism, (A, B)))
    assert t.compose(A, C) == t.compose(C, A)
    assert compose("AAAA") == compose("BB") == I and compose("AA") != I
    assert (
        len(
            {
                compose("B" * b + "A" * a + "BAB" * c)
                for a, b, c in product(range(4), range(2), range(4))
            }
        )
        == 32
    )
    assert compose("ABA") != compose("BAB")
    assert Z == (1, -2, -3, -4, -5, 6, 7)
    table = []
    first = {}
    for n in range(2, 15, 2):
        counts = Counter()
        for w in family(n):
            v = star(w)
            g, h = normal(w), normal(v)
            split = difference(w)
            assert h == (t.compose(Z, g) if split else g)
            assert t.compose(g, g) == t.compose(h, h)
            fresh = necklace(w) != necklace(v)
            counts[fresh, split] += 1
            if n <= 12:
                x, L = ledger(w)
                y, R = ledger(v)
                assert L == R and x[-1] == y[-1] == (-4 * n, 0)
                assert [(i, -j) for i, j in reversed(x[:-1])] == y[:-1]
            if split:
                F, V = least(g)
                if fresh:
                    first.setdefault((n, len(F[0])), [w, v, g, h, F, V])
        table.append([n, [counts[q, j] for q in (False, True) for j in (0, 1)]])
    return {
        "pairs": table,
        "first": list(first.values()),
        "seams": [
            [list(g), *least(g)]
            for g in sorted(
                {
                    compose("B" * b + "A" * a + "BAB" * c)
                    for a, b, c in product(range(4), range(2), range(4))
                }
            )
        ],
    }
