"""Exact single-name scan prices of edge colors, including linear and cyclic separation."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb


def color(n, i, j, kind):
    d = abs(i - j)
    return (
        (min(i, j), max(i, j))
        if kind == "pair"
        else d
        if kind == "line"
        else min(d, n - d)
    )


def standard(n, kind):
    if n == 2:
        return 0, 0, 0, 0
    base = n * (n * n - 4) // 3
    if kind == "pair":
        return base, n - 1, base, n - 1
    ideal = base - 2 * (n - 2)
    if kind == "line":
        extra = int((n - 1) & (n - 2) != 0)
        return ideal + 2 * extra, n - 2 + extra, ideal + 2 * extra, n - 2 + extra
    if n == 3:
        return 0, 0, 0, 0
    if n % 3:
        return ideal, n - 2, ideal, n - 2
    k = n // 3
    extra = int(k & (k - 1) != 0)
    return ideal - 3 + 2 * extra, n - 2 + extra, ideal - 3 + 3 * extra, n - 2


def exact(n, kind):
    # Lex minimum (total, peak), and lex minimum (peak, total).
    @cache
    def both(U):
        if len({color(n, i, j, kind) for i, j in combinations(U, 2)}) == 1:
            return [(0, 0, ()), (0, 0, ())]
        q = len(U)
        choices = [[], []]
        for j in U:
            V = tuple(i for i in U if i != j)
            d = max(Counter(color(n, i, j, kind) for i in V).values())
            pay = q * (q - 1) - comb(d + 1, 2)
            for A, B, L in both(V):
                # A shallow branch can hide a deeper, cheaper child.
                for k in (0, 1):
                    choices[k].append((A + pay, 1 + max(B, q - 1 - d), (j, *L)))
        return [min(choices[0]), min(choices[1], key=lambda t: (t[1], t[0], t[2]))]

    a, b = both(tuple(range(n)))
    assert (*a[:2], *b[:2]) == standard(n, kind)
    both.cache_clear()
    return a, b


def simulate(n, kind, order):
    U = list(range(n))
    count = Counter()
    for i, x in enumerate(order):
        U.remove(x)
        sides = {}
        for j in U:
            sides.setdefault(color(n, x, j, kind), []).append(j)
        fav = max(sides.values(), key=len)
        rest = [j for j in U if j not in fav]
        for v in U:
            q = 0
            for y in rest:
                q += 1
                if v == y:
                    break
            count[i + 1 + q] += 1
    assert len({color(n, x, y, kind) for x, y in combinations(U, 2)}) == 1
    count[len(order)] += comb(len(U), 2)
    assert sum(count.values()) == comb(n, 2)
    return sum(i * c for i, c in count.items()), max(count), sorted(count.items())


def make(n, kind, peak=False):
    if n == 2:
        return ()
    if kind == "pair":
        return tuple(range(n - 2))
    if kind == "line":
        L = [0, n - 1]
    elif n % 3 == 0 and (not peak or not ((n // 3) & (n // 3 - 1))):
        L = [0, n // 3, 2 * n // 3]
    else:
        L = [0, 2]
    base = len(L)
    reached = set(L)
    missing = set(range(n)) - reached
    q = 0
    while missing:
        if q == len(L):
            assert 1 in missing
            reached.add(1)
            missing.remove(1)
            L.append(1)
        z = L[q]
        for y in L[:q]:
            for delta in (0,) if kind == "line" else (-n, 0, n):
                a = z + y + delta
                if a % 2 == 0 and a // 2 in missing:
                    L.append(a // 2)
                    missing.remove(a // 2)
                    reached.add(a // 2)
        q += 1
    return tuple(reversed(L[base:]))


def run(times, inputs):
    result = []
    for n in range(2, 15):
        for kind in ("pair", "line", "cycle"):
            a, b = exact(n, kind)
            assert all(simulate(n, kind, R)[:2] == (A, B) for A, B, R in (a, b))
            result.append([n, kind, a, b])
    cert = []
    for n in range(2, 131):
        for kind in ("line", "cycle"):
            T = standard(n, kind)
            for k in (0, 1):
                order = make(n, kind, k)
                x = simulate(n, kind, order)
                assert x[:2] == T[2 * k : 2 * k + 2], (n, kind, k, T, order, x)
                if n in (5, 7, 9, 13, 18, 24, 27):
                    cert.append([n, kind, k, order, x])
    return {"minimum": result, "examples": cert}
