"""A single finite-field point count tests descent for each of the three pairs.

Independently count over base fields. Propagate to extensions using elliptic
Frobenius recurrences and the actual actions on exceptional components.
"""

from collections import Counter
from fractions import Fraction
from itertools import product

from sympy import primerange

from .kummer import Field, char

ID = (0, 0, 1, 1)
PAIRS = ((0, 1), (0, 2), (1, 2))
NAMES = ("Y-Ytw", "Y-K", "Ytw-K")


def mul(g, h):
    a, b, k, e = g
    x, y, l, d = h
    return (a + k * x) % 3, (b + k * y) % 3, k * l, e * d


def equalities(t):
    return tuple(t[i] == t[j] for i, j in PAIRS)


def descends(g):
    x, y, k, e = g
    return (e == 1 and (k == -1 or (x + y) % 3 == 0), g == ID, k == 1 and x == y)


def generated(H, g):
    group = set(H)
    stack = [g]
    while stack:
        h = stack.pop()
        if h in group:
            continue
        group.add(h)
        stack.extend({mul(h, i) for i in group} | {mul(i, h) for i in group})
    return frozenset(group)


def all_groups():
    G = set(product(range(3), range(3), (-1, 1), (-1, 1)))
    start = frozenset({ID})
    groups = {start}
    Q = [start]
    while Q:
        H = Q.pop()
        for g in G - H:
            K = generated(H, g)
            if K not in groups:
                Q.append(K)
                groups.add(K)
    for H in groups:
        assert all(mul(u, v) in H for u in H for v in H)
    return sorted(groups, key=lambda H: (len(H), sorted(H)))


def densities():
    rows = Counter()
    for H in all_groups():
        r = len({(k, (x - y) % 3) for x, y, k, _ in H})
        Hi = {g for g in H if g[-1] == 1}
        F = len(Hi)
        p = Fraction(F, len(H))
        if any((x + y) % 3 and k == 1 for x, y, k, e in Hi):
            p *= Fraction(1, 3) if all(g[2] == 1 for g in Hi) else Fraction(2, 3)
        v = tuple(Fraction(sum(descends(g)[i] for g in H), len(H)) for i in range(3))
        assert v == (p, Fraction(1, len(H)), Fraction(1, r))
        rows[v] += 1
    assert tuple(max(v[i] for v in rows if v[i] < 1) for i in range(3)) == (
        Fraction(2, 3),
        Fraction(1, 2),
        Fraction(1, 2),
    )
    return [
        {"fractions": list(map(str, k)), "subgroups": n}
        for k, n in sorted(rows.items())
    ]


def label(F, a):
    U, V = F.add[a, F.neg[1]], F.add[a, 1]
    K = 1 if F.q % 3 == 1 else -1

    def cube(u):
        return bool(F.nroots[u])

    x = 0 if cube(U) else 1
    y = 0 if cube(V) else 1 if not x or cube(F.mul[U, F.inv[V]]) else 2
    g = (x, y, K, int(F.chi[F.neg[1]]))
    assert descends(g) == (
        cube(F.mul[U, V]) and F.q % 4 == 1,
        F.q % 12 == 1 and cube(U) and cube(V),
        F.q % 3 == 1 and cube(F.mul[U, F.inv[V]]),
    )
    return g


def powers(g, q, t, n):
    previous = (2, 2, 2)
    now = t
    h = g
    for j in range(1, n + 1):
        m = q**j
        a, b, c = now
        TY, TT, TK = char(*h)
        surface = [m * TY + a * b, m * TT + a * c, m * TK + a * c]
        assert equalities(surface) == descends(h)
        if h[2] == 1:
            assert a % 3 == c % 3 == 2 and b % 3 == 2 * h[3] % 3
            if h[3] == 1 and (h[0] + h[1]) % 3:
                assert b * b + b * c + c * c == 3 * m
                assert (a * (b - c) + m * (TY - TT)) and (a * (b - c) + m * (TY - TK))
        yield h, tuple(u + 1 + m * m for u in surface)
        previous, now = (
            now,
            tuple(x * y - q * z for x, y, z in zip(t, now, previous, strict=True)),
        )
        h = mul(h, g)


def observations():
    rows = []
    fields = [(int(p), 1) for p in primerange(5, 98)] + [
        (5, 2),
        (7, 2),
        (5, 3),
        (7, 3),
        (5, 4),
    ]
    profile = Counter()
    families = Counter()
    exceptional = {}
    previous = {}
    agreements = 0
    for p, m in fields:
        F = Field(p, m)
        size = F.q - 3
        rows.append((F.q, size))
        for a in range(2, F.q):
            if a == p - 1:
                continue
            base = F.sample(a)
            g = label(F, a)
            assert char(*g) == base[2:5]
            obs = list(powers(g, F.q, base[5:8], 12))
            assert obs[0][1] == base[8:]
            if m == 1:
                previous[p, a] = obs
            elif a < p:
                # The signs of x,y are only fixed up to simultaneous reversal.
                h, t = previous[p, a][m - 1]
                assert t == base[8:] and char(*h) == base[2:5]
                agreements += 1
            first = tuple(
                next(i for i, (_, t) in enumerate(obs, 1) if equalities(t)[k])
                for k in range(3)
            )
            profile[first] += 1
            families[g] += 1
            for i, (_, t) in enumerate(obs, 1):
                assert equalities(t) == tuple(i % d == 0 for d in first)
            if equalities(char(*g)) != descends(g):
                exceptional.setdefault(g, base)
            if g[2:] == (1, 1) and (g[0] + g[1]) % 3 and p % 3 == 2:
                exceptional.setdefault(g, base)
    assert exceptional
    return {
        "fields": rows,
        "parameters": sum(profile.values()),
        "terms": 12 * sum(profile.values()),
        "direct_extension_checks": agreements,
        "splitting_times": [[list(k), n] for k, n in sorted(profile.items())],
        "classes": [[list(k), v] for k, v in sorted(families.items())],
        "controls": [[list(k), v] for k, v in sorted(exceptional.items())],
    }


def run():
    return {"pairs": NAMES, "signatures": densities(), "finite": observations()}
