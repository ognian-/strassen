"""Projection, separation and order of labels across two declared contexts."""

import json
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations
from math import lcm
from pathlib import Path

BASE = Path(__file__).resolve().parents[2] / "artifacts" / "campaign57"


def all_returns(inputs=None):
    def read(name):
        return json.loads(
            (
                (Path(inputs) if inputs is not None else BASE) / f"{name}.json"
            ).read_text()
        )

    menu = [r for r in read("sixturns") if r["n"] == 6]
    clauses = [s["separation"][1][0][-1] for s in menu]
    assert len(clauses) == 2 and clauses[0] == clauses[1] and len(clauses[0]) == 30
    home = tuple(range(5))

    def prefixes(w):
        h = z = 0
        for j in w[:-1]:
            z |= 1 << j
            h |= 1 << z
        return h

    queue = {(home, prefixes(home)): ()}
    catalog = {}
    for n in range(9):
        nxt = {}
        for (u, panel), moves in queue.items():
            if u == home and panel not in catalog:
                catalog[panel] = moves
            if n == 8:
                continue
            for i in range(4):
                v = u[:i] + (u[i + 1], u[i]) + u[i + 2 :]
                if sum(a > b for a, b in combinations(v, 2)) <= 7 - n:
                    nxt.setdefault((v, panel | prefixes(v)), moves + (i,))
        queue = nxt

    @cache
    def cheapest(rows):
        if not rows:
            return ()
        s, _ = min(rows, key=lambda r: r[0].bit_count())
        options = []
        while s:
            b = s & -s
            s -= b
            rest = tuple((u, j - bool(u & b)) for u, j in rows if j > bool(u & b))
            options.append((b.bit_length() - 1,) + cheapest(rest))
        return min(options, key=lambda a: (len(a), a))

    bills = {}
    scans = Counter()
    for menu_bits, moves in catalog.items():
        rows = {c & menu_bits for c in clauses[0]}
        if not all(rows):
            continue
        scans[len(moves)] += 1
        survivors = sorted(
            s for s in rows if not any(t != s and t & s == t for t in rows)
        )
        for d in range(1, 4):
            q = cheapest(tuple((s, d) for s in survivors))
            price = len(moves) + len(q)
            best = min((price, moves, q), bills.get((d, len(moves)), (100, (), ())))
            bills[d, len(moves)] = best
    designs = {}
    for d in range(1, 4):
        bound = min(v for (i, n), v in bills.items() if i == d)
        assert bound[0] <= 10 + (3, 4, 6)[d - 1]
        for table in menu:
            values = table["marginals"]
            V = [
                [
                    values[sum(1 << p[j] for j in range(5) if z >> j & 1)]
                    for z in bound[2]
                ]
                for p in permutations(range(5))
            ]
            assert (
                min(
                    sum(x != y for x, y in zip(a, b, strict=True))
                    for a, b in combinations(V, 2)
                )
                == d
            )
        designs[str(d)] = [bound[0], list(bound[1]), list(bound[2])]
    return {
        "minimum": designs,
        "walk_menus": len(catalog),
        "feasible": [[n, v] for n, v in sorted(scans.items())],
        "prices": [[d, n, v[0]] for (d, n), v in sorted(bills.items())],
    }


def graph_rank(edges):
    # Every missing scalar is a cycle on the labelled centring cells.
    parent = {}

    def root(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x

    extra = []
    for i, (a, b) in enumerate(edges):
        u, v = root(a), root(b)
        if u == v:
            extra.append(i)
        else:
            parent[u] = v
    return extra


def overlap(r):
    assert r >= 2

    # Positive t and its pi/4 counterpart u. Iterate divisors instead of a ring grid.
    def cell(j, x):
        return j, x <= 0, x % 30

    pairs = []
    for t in range(1, r + 1):
        u, k = divmod(-r * (r - t), r + t)
        if k:
            continue
        if (t - r) % 2 == 0:
            pairs.append((1, t, 1 + (u - r) % 2, u))
        else:
            assert (u - r) % 2 == 0
            pairs.append((1, u, 2, t))
    pairs.sort(key=lambda z: z[2])
    cells = [(cell(a, t), cell(b, u)) for a, t, b, u in pairs]
    cuts = graph_rank(cells)
    columns = [(t, u + b - 1) for a, t, b, u in pairs]
    assert not graph_rank(columns)
    separate = sum(pairs[q][2] == 1 for q in cuts)
    return [separate, len(cuts) - separate], pairs, cuts


def centres():
    hist = Counter()
    special = {}
    for r in range(2, 1261):
        (u, v), pairs, cuts = overlap(r)
        hist[(u, v)] += 1
        if r in (180, 630, 1260) or (u or v) and (bool(u), bool(v)) not in special:
            special.setdefault((bool(u), bool(v)), r)
            special[r] = [u, v, pairs, cuts]
    cases = {str(k): v for k, v in special.items() if isinstance(k, int)}
    first = [
        [int(a), int(b), v]
        for k, v in special.items()
        if isinstance(k, tuple)
        for a, b in [k]
    ]
    return {
        "hist": [[a, b, h] for (a, b), h in sorted(hist.items())],
        "first": first,
        "cases": cases,
    }


EDGES = list(combinations(range(5), 2))


def solve(A):
    B = [list(map(Fraction, a)) for a in A]
    pivot = []
    for j in range(len(B[0])):
        i = len(pivot)
        k = next((k for k in range(i, len(B)) if B[k][j]), None)
        if k is None:
            continue
        B[i], B[k] = B[k], B[i]
        val = B[i][j]
        B[i] = [x / val for x in B[i]]
        for k, r in enumerate(B):
            if k != i and r[j]:
                B[k] = [x - r[j] * y for x, y in zip(r, B[i], strict=True)]
        pivot.append(j)
    return B, pivot


def kernel(S):
    U = [k for k in range(10) if S >> k & 1]
    if not U:
        return []
    A = [[int(i in EDGES[k]) for k in U] for i in range(5)]
    R, B = solve(A)
    out = []
    for j in range(len(U)):
        if j in B:
            continue
        r = [0] * 10
        r[U[j]] = 1
        for h, k in enumerate(B):
            assert R[h][j].denominator == 1
            r[U[k]] = -int(R[h][j])
        out.append(r)
    return out


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def project(S, C):
    D = kernel(S)
    n = len(D)
    if not n:
        return [0, 1, 1, None]
    R, B = solve(
        [
            [dot(x, y) for y in D]
            + [int(i == j) for j in range(n)]
            + [dot(x, y) for y in C]
            for i, x in enumerate(D)
        ]
    )
    assert B == list(range(n))
    free = lcm(*(x.denominator for r in R for x in r[n : n * 2]))
    inner = lcm(*(x.denominator for r in R for x in r[2 * n :]))
    sharp = None
    for j, z in enumerate(C):
        a = [r[2 * n + j] for r in R]
        if lcm(*(x.denominator for x in a)) == inner:
            y = [dot(a, b) * inner for b in zip(*D, strict=True)]
            assert all(x.denominator == 1 for x in y)
            assert all(dot(y, q) == inner * dot(z, q) for q in D)
            sharp = [z, list(map(int, y))]
            break
    return [n, free, inner, sharp]


def primitive():
    # Orbit reduction under permutations of the five free vertices.
    perms = [
        [EDGES.index(tuple(sorted((p[i], p[j])))) for i, j in EDGES]
        for p in permutations(range(5))
    ]
    C = kernel(1023)
    seen = set()
    rows = []
    for mask in range(1024):
        if mask in seen:
            continue
        orbit = {sum(1 << v for i, v in enumerate(p) if mask >> i & 1) for p in perms}
        seen |= orbit
        rows.append([mask, mask.bit_count(), len(orbit), *project(mask, C)])
    return {"basis": C, "orbits": rows, "common": lcm(*(y[5] for y in rows))}


def quaternion(i, j):
    if i == 0 or j == 0:
        return 1, i + j
    if i == j:
        return -1, 0
    return (1 if j == i % 3 + 1 else -1), 6 - i - j


def octonion(i, j):
    # (a,b)(c,d)=(ac-conj(d)b,da+b conj(c)).
    if i < 4 and j < 4:
        return quaternion(i, j)
    if i < 4:
        s, v = quaternion(j - 4, i)
        return s, 4 + v
    if j < 4:
        s, v = quaternion(i - 4, j)
        return s * (-1 if j else 1), 4 + v
    s, v = quaternion(j - 4, i - 4)
    return s * (1 if j != 4 else -1), v


def loops():
    # A quarter turn is a signed permutation with exactly the same fixed
    # subspace as a non-resonant fifth turn around the indicated axis.
    def rot(n, x):
        j = x % 4
        if not j or j == n:
            return 1, x
        s, v = quaternion(n, j)
        return s, v + 4 * (x // 4)

    axes = {}
    for n in range(1, 4):
        for i in range(8):
            for j in range(8):
                sa, a = rot(n, i)
                sb, b = rot(n, j)
                sc, c = octonion(a, b)
                sd, d = octonion(i, j)
                se, e = rot(n, d)
                assert c == e and sa * sb * sc == sd * se
        axes[n] = {x for x in range(8) if rot(n, x) == (1, x)}
    moving = set(range(8)) - axes[3]
    assert moving == {1, 2, 5, 6}
    out = []
    for d in range(5):
        for a, b in [(1, 1), (1, 2), (2, 1), (2, 2)]:
            for n in (1, 5):

                def piece(j, axis, offset, n=n):
                    if not 4 + offset <= j < 6 + offset:
                        return axes[3]
                    return axes[axis] if n % 5 else set(range(8))

                I = [piece(j, a, 0) & piece(j, b, d) for j in range(16)]
                extra = sum(len(q & moving) for q in I)
                agree = 2 * max(2 - d, 0)
                assert extra == (agree * (a == b) if n == 1 else 2 * agree)
                out.append([d, a, b, n, sum(map(len, I)), extra])
    assert quaternion(3, 1) == (1, 2) and quaternion(3, 2) == (-1, 1)
    return {"fixed": [sorted(s) for s in axes.values()], "units": "t/16", "joint": out}


def run():
    return {
        "turns": all_returns(),
        "rings": centres(),
        "primitive": primitive(),
        "loops": loops(),
    }
