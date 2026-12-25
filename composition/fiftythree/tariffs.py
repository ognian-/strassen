"""Independent tariff choices with paid stopping and one hostile answer."""

from collections import Counter
from functools import cache
from itertools import permutations, product

from .common import past


def individual(n, u, p, c, s):
    # Units of 1/12, so six is fair private guessing.
    a = min(c, 6)
    return [
        n * p,
        (2 * n + 1) * u,
        (2 * n - 2) * u + p,
        n * a + s,
        (2 * n - 2) * u + a + s,
        n * u + 12 + s,
    ]


def bound(m, p, parity):
    # Recover m particular coordinates using at most p infallible questions.
    k = max(m - p, 0)
    if not k:
        return 0
    if not parity:
        return 2 * k + 1
    r = k
    while 2 ** (r - k) < r + 1:
        r += 1
    return r


def terminal(T, n):
    V = [x for x in range(1 << n) if (T >> x) & 1]
    d = sum(int(len({(v >> j) & 1 for v in V}) > 1) for j in range(n))
    if any((v ^ w).bit_count() == d for v in V for w in V):
        return d
    assert d == 3
    if all(sum((v >> j) & 1 for v in V) * 2 == len(V) for j in range(n)):
        return 3
    for v in range(8):
        if max((v ^ w).bit_count() for w in V) <= 1:
            assert all((v ^ (1 << j)) in V for j in range(3))
            return 4
    raise AssertionError(V)


def game(n, parity):
    N = 1 << n
    full = (1 << N) - 1
    col = [
        sum(1 << x for x in range(N) if (x & j).bit_count() % 2)
        for j in range(1, N)
        if parity or j.bit_count() == 1
    ]
    maps = []
    for I in permutations(range(n)):
        for t in range(N):
            perm = [
                1 << (sum(((x >> i) & 1) << k for k, i in enumerate(I)) ^ t)
                for x in range(N)
            ]
            maps.append(
                [
                    sum(v for j, v in enumerate(perm) if x >> j & 1)
                    for x in range(full + 1)
                ]
            )

    @cache
    def norm(a, b):
        return min((M[a], M[b]) for M in maps)

    seen = {}

    def explore(A, B):
        assert A & B == 0
        if (A, B) in seen:
            return seen[A, B][0]
        options = set()
        for safe, M in product((False, True), col):
            L = set()
            for R in [M, full ^ M]:
                C = A & R
                D = (B & R) | (0 if safe else (A ^ C))
                if C | D:
                    L.add(norm(C, D))
            if A and not safe:
                L.add(norm(0, A))
            if (A, B) in L:
                continue
            kids = tuple(sorted({explore(*t) for t in sorted(L)}))
            options.add((int(safe), kids))
        j = len(seen)
        seen[A, B] = [j, A, B, terminal(A | B, n), sorted(options)]
        return j

    k = explore(full, 0)
    assert k == len(seen) - 1
    return list(seen.values())


def pay(G, u, p, c, s):
    a = min(6, c)
    table = [0, s + a, s + 2 * a, s + 3 * a, s + min(3 * a, 12)]
    y = []
    for j, C, D, t, L in G:
        v = table[t]
        for protected, children in L:
            v = min(v, (p if protected else u) + max(y[k] for k in children))
        y.append(v)
    return y[-1]


def loss(G, r, p, c, s):
    """Minimum terminal charge with separate hard limits."""
    a = min(6, c)
    table = [0, s + a, s + 2 * a, s + 3 * a, s + min(3 * a, 12)]

    @cache
    def best(j, r, p):
        v = table[G[j][3]]
        for safe, I in G[j][4]:
            if safe and p or not safe and r:
                v = min(v, max(best(i, r + safe - 1, p - safe) for i in I))
        return v

    return best(len(G) - 1, r, p)


def run(times, inputs):
    # Each bit selects one of the opposite minimizers of the original tariffs.
    assert past(51, "menus")["paths"]["losses"] == [[0, 1, 1], [1, 0, 1]]
    out = []
    for n in range(1, 4):
        F, G = game(n, False), game(n, True)
        tables = []
        for policy, H in enumerate([F, G]):
            A = []
            for c in range(1, 7):
                for s in (0, 3, 12):
                    Z = [
                        [loss(H, r, p, c, s) for r in range(2 * n + 2)]
                        for p in range(n + 1)
                    ]
                    assert all(
                        row.index(0) == bound(n, p, policy) for p, row in enumerate(Z)
                    )
                    A.append([c, s, Z])
            tables.append(A)
        counts = Counter()
        witnesses = {}
        for u, p, c, s in product(range(1, 8), range(1, 15), range(1, 7), (0, 3, 12)):
            by = pay(F, u, p, c, s)
            y = individual(n, u, p, c, s)
            assert by == min(y), (n, u, p, c, s, by, y)
            v = pay(G, u, p, c, s)
            envelope = min(
                i * p + j * u + z
                for a, b, T in tables[1]
                if (a, b) == (c, s)
                for i, r in enumerate(T)
                for j, z in enumerate(r)
            )
            assert v <= min(envelope, by), (n, u, p, c, s, by, v, envelope)
            label = (tuple(i for i, f in enumerate(y) if f == by), v < by, v < envelope)
            counts[label] += 1
            witnesses.setdefault(label, [u, p, c, s, by, v, envelope])
        out.append(
            {
                "n": n,
                "graphs": [F, G],
                "caps": tables,
                "prices": [[k, v, witnesses[k]] for k, v in sorted(counts.items())],
            }
        )
    # Separately verify the existence of binary parity check matrices
    # at every raw threshold and that the preceding length fails.
    borders = []
    for k in range(1, 513):
        r = bound(k, 0, True)
        assert r + 1 <= 1 << (r - k) and r > 1 << (r - 1 - k)
        assert r >= r - k
        if k == 1 or r - k != borders[-1][1]:
            borders.append([k, r - k])
    return {"frontiers": out, "threshold": borders}
