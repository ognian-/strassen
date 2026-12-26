"""Binary rank-one points and the matroid components of a chosen flat."""

from functools import cache
from itertools import combinations

from ..fiftythree.lift import bases, decompose, normal, span, src


def coordinates(t):
    reps = {0: 0}
    for i, (_, a, b) in enumerate(t):
        m = src.outer(a, b)
        reps.update({q ^ m: w | 1 << i for q, w in reps.items()})
    assert len(reps) == 1 << len(t)
    return reps


def components(columns, n):
    # Each nonbasis point meets just the unit directions in its support.
    blocks = [1 << i for i in range(n)]
    for m in columns:
        B = m
        for x in blocks:
            if x & m:
                B |= x
        blocks = [x for x in blocks if not x & m] + [B]
    assert sum(blocks) == (1 << n) - 1
    return sorted(blocks)


@cache
def choices(points, n):
    # Invert each independent n-subset of this direct summand, obtaining
    # coefficient masks in its original unit basis.
    out = []
    for I in combinations(range(len(points)), n):
        U = [points[j] for j in I]
        rows = [(u, 1 << i) for i, u in enumerate(U)]
        for j in range(n):
            pivot = next((k for k in range(j, n) if rows[k][0] >> j & 1), None)
            if pivot is None:
                break
            rows[pivot], rows[j] = rows[j], rows[pivot]
            u, v = rows[j]
            for k, (x, y) in enumerate(rows):
                if k != j and x >> j & 1:
                    rows[k] = (x ^ u, y ^ v)
        else:
            assert [x for x, y in rows] == [1 << i for i in range(n)]
            inverse = [
                sum(((y >> i) & 1) << k for k, (_, y) in enumerate(rows))
                for i in range(n)
            ]
            out.append((I, tuple(inverse)))
    assert out
    return tuple(out)


def blocks(coords, X):
    for B in components(coords, len(X)):
        axes = [j for j in range(len(X)) if B >> j & 1]
        labels = [X[i] for i in axes]
        keys = sorted(m for m in coords if m & B)
        assert all(m & B == m for m in keys)
        pts = tuple(sum(((m >> i) & 1) << j for j, i in enumerate(axes)) for m in keys)
        local = [0]
        for x in labels:
            local.extend(v ^ x for v in local.copy())
        yield [
            tuple(
                (keys[j], local[c], *coords[keys[j]]) for j, c in zip(I, w, strict=True)
            )
            for I, w in choices(pts, len(axes))
        ]


def flats(t, goal, v):
    # Group rank-one points by the actual quotient by A. The 8 active
    # coordinates on the last leg follow from the supports of a basis.
    terms = [src.outer(y, z) for _, y, z in t]
    assert all(0 < z < 256 for _, y, z in t)
    A = span(terms)
    R = coordinates(t)
    small = [(m ^ goal, w) for m, w in R.items() if len(decompose(m ^ goal)) == 3]
    groups = {}
    for q, w in small:
        for B in bases(q):
            key = tuple(sorted(normal(A, src.outer(*c)) for c in B))
            assert len(span(key)) == 3 and all(z < 256 for y, z in B)
            groups.setdefault(key, (w, B))
    fibres = {d: [] for key in groups for d in key}
    fibres[0] = []
    for y in range(1, 512):
        for z in range(1, 256):
            c = src.outer(y, z)
            r = normal(A, c)
            if r in fibres:
                fibres[r].append((c, y, z))
    old = {R[c]: (y, z) for c, y, z in fibres[0]}
    for key, (w, B) in groups.items():
        C = old.copy()
        for i, b in enumerate(B):
            x = src.outer(*b)
            for c, y, z in fibres[normal(A, x)]:
                C[1 << (13 + i) | R[c ^ x]] = (y, z)
        X = [x | ((w >> i & 1) * v) for i, (x, _, _) in enumerate(t)] + [v] * 3
        assert all(1 << i in C for i in range(16))
        yield C, X
