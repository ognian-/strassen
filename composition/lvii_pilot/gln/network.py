"""Common integral frames for coordinate nilpotents on a directed graph."""

from fractions import Fraction
from itertools import permutations
from math import inf

from .punctures import ordp


def vp(x, p):
    return ordp(x.numerator, p) - ordp(x.denominator, p)


def readings(n, edges, p):
    rows = []
    slots = {}
    for i, (a, b, h, q) in enumerate(edges):
        assert a != b and q % p and h >= 0 and 0 <= a < n and 0 <= b < n
        v = [Fraction(0)] * n
        v[a] = Fraction(-q * p**h)
        v[b] = Fraction(p**h)
        rows.append((v, i))
        for t in ((a, 0), (b, 1)):
            slots[t] = min(slots.get(t, (inf, None)), (h, i))
    return rows, slots


def compress(n, edges, p):
    """Select original congruences, simultaneously in every modulus."""
    rows, slots = readings(n, edges, p)
    ids = set()
    while rows:
        u, k, j = min(
            (vp(x, p), i, j) for i, (v, _) in enumerate(rows) for j, x in enumerate(v)
        )
        if u == inf:
            break
        row, b = rows.pop(k)
        ids.add(b)
        for v, _ in rows:
            c = v[j] / row[j]
            assert vp(c, p) >= 0
            for b0, x in enumerate(row):
                v[b0] -= c * x
    peaks = [slots.get((i, d), (inf, None))[0] for i in range(n) for d in (0, 1)]
    lose = max(peaks)
    saved = False
    for i in range(n):
        U = []
        for d in (0, 1):
            m, a = slots.get((i, d), (inf, None))
            if a is None:
                saved = True
            elif not any(edges[j][d] == i and edges[j][2] == m for j in ids):
                U.append((m, a))
        assert len(U) <= 1
        if not U:
            saved = True
        for m, a in U:
            if not saved and m == lose:
                saved = True
            else:
                ids.add(a)
    assert len(ids) <= 2 * n - 1
    return sorted(ids)


def edge_error(M, e):
    a, b, _h, q = e
    # Return unscaled errors of the defining matrix equation.
    return (
        [M[b][b] - q * M[a][a]]
        + [M[b][j] for j in range(len(M)) if j != b]
        + [-q * M[i][a] for i in range(len(M)) if i != a]
    )


def agreement(M, edges, p):
    return min(
        (h + ordp(x, p) for a, b, h, q in edges for x in edge_error(M, (a, b, h, q))),
        default=inf,
    )


def component(n, edges, p, k):
    blocks = list(range(n))
    graph = [[] for _ in range(n)]
    extra = []
    out = [0] * n
    inc = [0] * n
    for a, b, h, q in sorted(edges, key=lambda t: t[2]):
        l = k - h
        if l <= 0:
            break
        out[a] = max(out[a], l)
        inc[b] = max(inc[b], l)
        if blocks[a] == blocks[b]:
            extra.append((a, b, l, q))
        else:
            blocks = [blocks[a] if x == blocks[b] else x for x in blocks]
            graph[a].append((b, l, Fraction(q)))
            graph[b].append((a, l, Fraction(1, q)))
    eta = [None] * n
    tree = []
    for i in range(n):
        if eta[i] is not None:
            continue
        eta[i] = Fraction(1)
        stack = [i]
        tree.append((None, i, 0))
        while stack:
            a = stack.pop()
            for b, l, q in graph[a]:
                if eta[b] is None:
                    eta[b] = q * eta[a]
                    tree.append((a, b, l))
                    stack.append(b)
    s = [0] * n
    for a, b, l, q in extra:
        s[a] = max(s[a], l - vp(eta[b] - q * eta[a], p))
    for arcs in (reversed(tree), tree):
        for a, b, l in arcs:
            if a is not None:
                s[a] = max(s[a], min(l, s[b]))
                s[b] = max(s[b], min(l, s[a]))
    costs = [
        [s[i] if i == j else max(inc[i], out[j]) for j in range(n)] for i in range(n)
    ]
    diagonal = sum(k - max(l, s[b]) for a, b, l in tree)
    off = sum(k - costs[i][j] for i in range(n) for j in range(n) if i != j)
    total = p ** (diagonal + off)
    iso = sum(a == b == 0 for a, b in zip(inc, out, strict=True))
    connected = len(set(blocks)) - iso
    if any(s):
        units = 0
    else:
        units = total * (p - 1) ** connected // p**connected
        for i in range(1, iso + 1):
            units = units * (p**i - 1) // p**i
    return costs, eta, total, units


def solve(n, edges, p, k):
    assert 1 <= n <= 8
    costs, eta, total, units = component(n, edges, p, k)
    opt, _, perm = min(
        (
            sum(costs[i][j] for i, j in enumerate(P)),
            sum(i != j for i, j in enumerate(P)),
            P,
        )
        for P in permutations(range(n))
    )
    diagonal = [costs[i][i] for i in range(n)]
    m = p ** (opt + k + 1)
    M = [[0] * n for _ in range(n)]
    for i, j in enumerate(perm):
        a, b = eta[i].as_integer_ratio()
        M[i][i] = a * pow(b, -1, m) * p ** diagonal[i] % m
        if i != j:
            M[i][j] = p ** costs[i][j]
    assert agreement(M, edges, p) >= k
    assert (opt == 0) == bool(units)
    return {
        "minimum": opt,
        "diagonal": diagonal,
        "perm": perm,
        "witness": M,
        "total": total,
        "units": units,
    }


def sharp(n):
    if n == 2:
        E = [(0, 1, 0, 3), (0, 1, 0, 9), (1, 0, 1, 3)]
        return E, 2, [[[1, 0], [0, 9]], [[1, 0], [0, 3]], [[0, 1], [0, 0]]]
    E = (
        [(0, i, 0, 3) for i in range(1, n)]
        + [(i, i % (n - 1) + 1, 1, 3**8) for i in range(1, n)]
        + [(1, 0, 2, 3)]
    )

    def entry(a, b, h):
        return [[h * int(i == a and j == b) for j in range(n)] for i in range(n)]

    W = [entry(i, i % (n - 1) + 1, 32) for i in range(1, n)] + [
        entry(0, i, 16) for i in range(1, n)
    ]
    W.append([[(1 if i == 0 else 3) * int(i == j) for j in range(n)] for i in range(n)])
    return E, 6, W


def run():
    certificates = []
    for n in (2, 3, 4, 5, 6, 9, 13, 16, 24):
        E, k, W = sharp(n)
        assert len(W) == len(E) == 2 * n - 1 == len(compress(n, E, 2))
        for i, M in enumerate(W):
            assert agreement(M, E, 2) < k <= agreement(M, E[:i] + E[i + 1 :], 2)
        certificates.append({"rank": n, "required": len(E), "precision": k})
    costs = []
    for n in range(3, 8):
        directed = [(i, (i + 1) % n, 0, 3) for i in range(n)]
        mixed = directed[: n - 1] + [(0, n - 1, 0, 3)]
        for k in (1, 3, 7):
            for name, E, r, b in (
                ("oriented", directed, n, 0),
                ("reversed", mixed, n - 2, 1),
            ):
                R = solve(n, E, 2, k)
                s = max(0, k - ordp(3**r - 1, 2))
                assert R["minimum"] == n * s - b * max(0, 2 * s - k)
                costs.append({"rank": n, "model": name, "k": k, **R})
    return {"prices": costs, "sharp": certificates}
