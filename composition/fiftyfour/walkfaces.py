"""Conditional installation costs for balanced E,N,D histories."""

from collections import Counter
from itertools import combinations, pairwise
from math import comb, isqrt
from subprocess import check_output

from ..liv_pilot.punctures import (
    balanced,
    cells,
    conjugacy,
    necklace,
    ray_reader,
    reduce_word,
    spatial,
)
from ._prioritysets import build


def patch(n):
    k = (isqrt(8 * n + 1) - 1) // 2
    s = n - k * (k + 1) // 2
    corners = {(i, j) for i in range(k) for j in range(i + 1)} | {
        (k, j) for j in range(1, s + 1)
    }
    edges = set()
    for x, y in corners:
        edges.update(pairwise(((x, y), (x + 1, y), (x + 1, y + 1), (x, y))))
    assert len(edges) == 3 * n
    triangles = []
    for a, b in sorted(edges):
        if a[0] == b[0] + 1:
            for c in ((a[0], b[1]), (b[0], a[1])):
                if (b, c) in edges and (c, a) in edges:
                    triangles.append((a, b, c, a))
    assert len(triangles) == 2 * n - k - int(s > 0)
    return edges, triangles


def forced(n):
    E, T = patch(n)
    start = (1, 1)
    for tri in T:
        circuit = list(pairwise(tri))
        rem = E - set(circuit)
        A = {}
        for u, v in sorted(rem):
            A.setdefault(u, []).append(v)
        stack = [start]
        path = []
        while stack:
            a = stack[-1]
            if A.get(a):
                stack.append(A[a].pop())
            else:
                path.append(stack.pop())
        B = list(pairwise(reversed(path)))
        assert len(B) == len(rem) and set(B) == rem
        sites = [i for i, (p, _) in enumerate(B) if p in tri]

        def insert(i, tri=tri, circuit=circuit, B=B):
            j = tri.index(B[i][0])
            return tuple(B[:i] + circuit[j:] + circuit[:j] + B[i:])

        a, b = map(insert, sites[:2])
        assert set(a) == set(b) == E and necklace(a) != necklace(b)
    return len(T)


def scan():
    with build("walkfaces") as exe:
        out = check_output([exe], text=True)
    records = []
    for line in out.splitlines():
        n, m, word, calls, *hist = line.split()
        n, m = int(n), int(m)
        counts = list(map(int, hist))
        assert len(counts) == m and sum(counts) == comb(3 * n, n) * comb(2 * n, n)
        W = spatial(tuple((1, 3, 6)[int(x)] for x in word))
        assert len(set(W)) - len({a for a, _ in W}) + 1 == m
        if n >= 3:
            assert m == forced(n)
        records.append([n, m, word, int(calls), counts])
    return records


def sides(n):
    faces = []
    for (x, y), _, r, _ in cells(n):
        if n == 1 or r < n:
            faces.append(63)
            continue
        mask = 0
        for u in (x // 3, x // 3 + 1):
            for v in (y // 3, y // 3 + 1):
                if max(abs(x - 3 * u), abs(y - 3 * v), abs(x - y - 3 * u + 3 * v)) > 2:
                    continue
                if max(abs(u), abs(v), abs(u - v)) == n - 1:
                    mask |= sum(
                        1 << j
                        for j, z in enumerate((u, v, v - u, -u, -v, u - v))
                        if z == n - 1
                    )
        assert mask
        faces.append(mask)
    return faces


def prices(n, free):
    U = sides(n)
    mandatory = {
        i for i, (_, _, r, _) in enumerate(cells(n)) if r < n and not (n == 2 and free)
    }
    count = Counter({(0, 0): 1})
    for i, f in enumerate(U):
        if i not in mandatory:
            count.update(
                {(a | f, j + 1): v for (a, j), v in count.items() if not a & f}
            )
    coeff = Counter()
    for (_, j), v in count.items():
        coeff[j] += v
    alpha = max(coeff)
    if n >= 3:
        assert alpha == 6 and coeff[6] == (2 * n - 5) ** 6
        for i in range(7):
            assert coeff[i] == sum(
                z * 4**t * comb(6 - 2 * t, i - t) * (2 * n - 5) ** (i - t)
                for t, z in enumerate((1, 6, 9, 2))
                if i >= t
            )
    c = len(mandatory)
    f = len(U) - c
    return {
        "size": n,
        "free": free,
        "compulsory": c,
        "flexible": f,
        "omissions": [coeff[i] for i in range(alpha + 1)],
        "through_six_losses": [
            c * a + f * ((a + 1) // 2) - alpha * (a % 2) for a in range(1, 8)
        ],
    }


def fixed_edge(n):
    L = [p for p, _, r, _ in cells(n) if r < n]
    read = ray_reader(n, L)
    earlier = {}
    free = {}
    rank = Counter()
    for w in balanced(n):
        S = spatial(w)
        E = tuple(sorted(S))
        U = read(S)
        assert earlier.setdefault((E, U), w) == w
        K = necklace(S)
        V = conjugacy(U) if n >= 3 else ()
        assert free.setdefault((E, V), K) == K
        rank[len(set(E)) - len({x for x, y in E}) + 1] += 1
    return [len(earlier), len(free), sorted(rank.items())]


def deletion(n):
    U = list(cells(n))
    points = [p for p, *_ in U]
    read = ray_reader(n, points)
    ns = range(len(U))
    foot = sides(n)
    X = []
    for w in balanced(n):
        E = spatial(w)
        X.append((read(E), necklace(E)))
    outcomes = Counter()
    for I in [(i,) for i in ns] + list(combinations(ns, 2)):
        inner = sum(U[i][2] < n for i in I)
        overlap = len(I) == 2 and foot[I[0]] & foot[I[1]] != 0
        based = set()
        free = {}
        early = False
        late = False
        for route, target in X:
            A = reduce_word(i for i in route if abs(i) - 1 not in I)
            early |= A in based
            based.add(A)
            late |= free.setdefault(conjugacy(A), target) != target
            if early and late:
                break
        assert early == bool(inner or overlap)
        assert late == bool((inner and n >= 3) or overlap)
        outcomes[len(I), early, late] += 1
    return sorted(outcomes.items())


def run(times, inputs):
    hist = scan()
    edge = [fixed_edge(n) for n in range(1, 5)]
    for h, v in zip(hist, edge, strict=False):
        assert h[-1] == [t[1] for t in v[-1]]
    return {
        "face_hist": hist,
        "lower": [forced(n) for n in range(3, 46)],
        "counts": edge,
        "losses": [deletion(n) for n in range(1, 4)],
        "sides": [prices(n, b) for n in range(1, 13) for b in (False, True)],
    }
