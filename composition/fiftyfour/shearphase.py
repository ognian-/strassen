"""Coincident and separated evaluations of a single signed-shear word polynomial."""

from collections import Counter, deque
from itertools import product
from math import comb

from ..fortyfive.exchange import e
from .silence import SIG, atlas


def append(s, t):
    f, x, y, z, u, v = s
    if not t:
        return s
    if t == 1:
        return ((f + 1) % 6, (x + 1) % 7, y, (z + y) % 7, 2 * u % 7, 4 * v % 7)
    assert t == 2
    return ((f + 3) % 6, x, (y + 1) % 7, z, (u + 1) % 7, (v + 1) % 7)


def project(s):
    f, x, y, z, u, v = s
    return (f, x, y, z), (f % 3, u, v)


def observe(s):
    f, x, y, z, u, v = s
    return -int(f == x == y == 0 and z != 0), int(f % 3 == 0) * ((u == 0) - (v == 0))


def literal(w):
    # Recompute exponents and the polynomial from scratch.
    a = w.count(1)
    E = [w[i + 1 :].count(1) for i, t in enumerate(w) if t == 2]
    return (
        (a + 3 * len(E)) % 6,
        a % 7,
        len(E) % 7,
        sum(E) % 7,
        sum(pow(2, k, 7) for k in E) % 7,
        sum(pow(4, k, 7) for k in E) % 7,
    )


def pair():
    M = atlas()[0]
    T = e.blocks("late2")[0]
    assert all(T == e.blocks("late" + str(j))[0] for j in (3, 4))
    return M, T


def coordinates(T):
    seen = {(0, 0): (0,) * 6}
    q = deque(seen)
    maps = [{}, {}]
    radius = Counter()
    depth = {(0, 0): 0}
    while q:
        key = q.popleft()
        s = seen[key]
        radius[depth[key]] += 1
        assert tuple(R[i][0] for R, i in zip(T, key)) == observe(s)
        for D, a, b in zip(maps, key, project(s)):
            assert D.setdefault(a, b) == b
        for t in (0, 1, 2):
            k = tuple(R[i][1 + t] for R, i in zip(T, key))
            value = append(s, t)
            if k not in seen:
                seen[k] = value
                depth[k] = 1 + depth[key]
                q.append(k)
            assert seen[k] == value
    assert len(set(seen.values())) == len(seen) == 6 * 7**5
    for R, F in zip(T, maps):
        assert len(set(F.values())) == len(F) == len(R)
    return [[F[i] for i in range(len(F))] for F in maps], radius


def minimal(V, arcs):
    ids = V
    count = [len(set(ids))]
    while True:
        cells = {}
        fresh = [
            cells.setdefault((i, *(ids[j] for j in row)), len(cells))
            for i, row in zip(ids, arcs)
        ]
        if len(cells) == count[-1]:
            return count, fresh
        count.append(len(cells))
        ids = fresh


def transport(s, t):
    _i, x, y = s
    if abs(t) == 1:
        return y, (x - t * y) % 3, y
    return x, x, (y - t // 2 * x) % 3


def refine(R):
    table = [(row[0], row[1:]) for row in R]
    raw, _ = minimal(*zip(*table))
    assert raw[-1] == len(R)
    C = [
        (i, x, y)
        for i in range(len(R))
        for x, y in product(range(3), repeat=2)
        if x or y
    ]
    arcs = []
    for s in C:
        indices = []
        for t in SIG:
            l, x, y = transport(s, t)
            indices.append(R[s[0]][l + 1] * 8 + 3 * x + y - 1)
        arcs.append(indices)
    assert all(len(set(Q)) == len(C) for Q in zip(*arcs))
    signed, ids = minimal([R[i][0] for i, x, y in C], arcs)
    todo = deque([0])
    d = {0: 0}
    while todo:
        i = todo.popleft()
        for j in arcs[i]:
            if j in d:
                continue
            d[j] = d[i] + 1
            todo.append(j)
    return (
        [raw, signed, sorted(Counter(d.values()).items()), len({ids[k] for k in d})],
        ids,
        arcs,
    )


def joint_orbit(T, F, U):
    # Test the abstract product under one actual nonzero initial label.
    # This keeps only the two indices and the physical label in the queue.
    q = deque([(0, 0)])
    seen = {(0, 0)}
    depth = {(0, 0): 0}
    counts = Counter()
    classes = set()
    while q:
        key = q.popleft()
        i, j = key
        assert i % 8 == j % 8
        classes.add((F[0][i], F[1][j]))
        counts[depth[key]] += 1
        for u, v in zip(U[0][i], U[1][j]):
            if (u, v) in seen:
                continue
            seen.add((u, v))
            q.append((u, v))
            depth[u, v] = depth[key] + 1
    assert len(seen) <= len(T[0]) * len(T[1]) * 8
    return [len(seen), len(classes), sorted(counts.items())]


def joint_prices():
    # Raw words with the same counts, only one of which has nonzero first jet.
    first = None
    examples = {}
    for n in range(1, 13):
        for w in product((1, 2), repeat=n):
            s = literal(w)
            h = s[0], s[1], s[2], s[4], s[5]
            v = examples.setdefault(h, (s, w))
            if first is None and s[3] != v[0][3]:
                first = [list(v[1]), list(w), list(v[0]), list(s)]
                break
        if first is not None:
            break
    P = {(0, 0): 1}
    for r in range(28):
        D = Counter()
        for (b, z), p in P.items():
            a = r - b
            if a < 21:
                D[b, (z + b) % 7] += p
            if b < 7:
                D[b + 1, z] += p
        P = D
    mass = [P[7, z] for z in range(7)]
    assert sum(mass) == comb(28, 7)
    return [first, mass]


def run(times, inputs):
    T = pair()
    maps, radius = coordinates(T)
    A, B = [refine(R) for R in T]
    reach = joint_orbit(T, [A[1], B[1]], [A[2], B[2]])
    for n in range(9):
        for w in product((0, 1, 2), repeat=n):
            s = (0,) * 6
            for t in w:
                s = append(s, t)
            assert literal(w) == s
    return {
        "coordinates": maps,
        "raw": sorted(radius.items()),
        "components": [A[0], B[0]],
        "reachable": reach,
        "inputs": joint_prices(),
    }
