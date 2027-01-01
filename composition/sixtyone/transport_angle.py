"""Optimal circular corrections for the four- and five-control triality laws."""

import itertools as it
from collections import Counter

import numpy as np

from ._write import emit
from .lifts import E, J
from .transport import lift, verify_lifts


def faces(n):
    for i, j in it.combinations(range(n), 2):
        a, b = 1 << i, 1 << j
        for x in range(1 << n):
            if not x & (a | b):
                yield (i, j), (x, x + a, x + a + b, x + b)


def turns(h, q, x, i):
    a = (h[x ^ (1 << i)] - h[x]) % q
    assert a
    return 2 * a - q


def gray(bits):
    # Rank of a binary vector in reflected Gray order.
    z = w = 0
    for bit in bits:
        w ^= bit
        z = 2 * z + w
    return z


def address(law):
    # The universal block joins the union of the singleton-cliques.
    U = [i for i, t in enumerate(law) if t == 7]
    C = [[i for i, t in enumerate(law) if t == s] for s in (1, 2, 4)]
    p = 1 << max(map(len, C))
    q = p << len(U)

    def h(x):
        def bits(c):
            return [(x >> i) & 1 for i in c]

        v = sum(gray(bits(c)) * (p >> len(c)) for c in C) % p
        if sum(bits(U)) % 2:
            v = p - 1 - v
        return p * gray(bits(U)) + v

    return q, [h(x) for x in range(1 << len(law))]


def check(law, q, h):
    n = len(law)
    for (i, j), (x, y, z, w) in faces(n):
        period = (
            turns(h, q, x, i)
            + turns(h, q, y, j)
            + turns(h, q, z, i)
            + turns(h, q, w, j)
        )
        assert abs(period) == 2 * q * ((law[i] & law[j]).bit_count() % 2)
    amp = Counter(
        abs(turns(h, q, x, i))
        for x in range(1 << n)
        for i in range(n)
        if not x & (1 << i)
    )
    assert max(amp) == q - 2
    return amp


def hamiltonian():
    # Visit a square only after all four ranks are known.
    cells = [[] for _ in range(16)]
    for _, face in faces(4):
        for x in face:
            cells[x].append(face)
    h = [-1] * 16
    h[0] = 0
    records = []

    def visit(path):
        x = path[-1]
        for face in cells[x]:
            a, b, c, d = (h[z] for z in face)
            if (
                min(a, b, c, d) >= 0
                and ((a < b) + (b < c) + (c < d) + (d < a)) % 2 == 0
            ):
                return
        if len(path) == 16:
            if x.bit_count() == 1 and path[1] < x:
                records.append(path)
            return
        for i in range(4):
            y = x ^ (1 << i)
            if h[y] < 0:
                h[y] = len(path)
                visit(path + [y])
                h[y] = -1

    visit([0])
    distributions = Counter()
    for path in records:
        a = check((1, 1, 1, 1), 16, [path.index(x) for x in range(16)])
        distributions[tuple(sorted(a.items()))] += 1
    return {
        "cycles": records,
        "turns": [[list(z), v] for z, v in distributions.items()],
    }


def sparse(n, arcs):
    # No topological ordering required as input. Use the recurrences.
    pred = [[j for j, i in arcs if i == v] for v in range(n)]

    def count(i):
        return 1 + sum(count(j) for j in pred[i])

    p = [count(i) for i in range(n)]
    P = max(p)

    def chi(i, x):
        return (-1) ** (((x >> i) & 1) + sum((x >> j) & 1 for k, j in arcs if k == i))

    def t(i, x):
        return (P - p[i]) * chi(i, x) - sum(p[j] * chi(j, x) for j in pred[i])

    for (i, j), (x, y, z, w) in faces(n):
        assert abs(t(i, x) + t(j, y) + t(i, z) + t(j, w)) == 2 * P * (
            (i, j) in arcs or (j, i) in arcs
        )
    amps = Counter(
        abs(t(i, x)) for i in range(n) for x in range(1 << n) if not x >> i & 1
    )
    assert max(amps) == P - 1
    return {"arcs": arcs, "paths": p, "turns": amps}


def path_arcs(n):
    return [(i, i + 1) if i % 2 == 0 else (i + 1, i) for i in range(n - 1)]


def sparse_cases():
    ans = {}
    for n in range(4, 10):
        ans[f"path{n}"] = sparse(n, path_arcs(n))
        ans[f"cycle{n}"] = sparse(n, path_arcs(n) + [(0, n - 1)])
    ans["two_stars"] = sparse(
        8, [(0, 1), (0, 2), (0, 3), (0, 4), (1, 5), (1, 6), (1, 7)]
    )
    return ans


def run():
    laws = verify_lifts()
    counts = Counter()
    samples = {}
    for mask, L in sorted(laws.items()):
        for law in L:
            q, h = address(law)
            t = check(law, q, h)
            if mask in samples:
                assert samples[mask]["q"] == q
            else:
                counts[q] += 1
                samples[mask] = {"law": law, "q": q, "h": h, "turns": t}
    five = Counter()
    for law in it.product([1, 2], repeat=5):
        q, h = address(law)
        check(law, q, h)
        five[q] += 1

    U, D, V = lift(0, 1)
    H = -E[6] @ E[7]
    a, b = U.T @ J @ D, U.T @ H @ V
    x, y = map(int, np.argwhere(a != 0)[0])
    q, h = address((1, 1, 1, 1))
    v = turns(h, q, 0, 0)
    assert 0 < abs(v) < q
    open_edge = [x, y, int(a[x, y]), int(b[x, y]), v, q * 2]
    all_cycles = hamiltonian()
    return {
        "masks": samples,
        "by_modulus": counts,
        "five_by_law": five,
        "full": all_cycles,
        "sparse": sparse_cases(),
        "open": open_edge,
    }


if __name__ == "__main__":
    emit(run)
