"""A nonrectangular colour assignment on the twice-used residual alphabet."""

from collections import Counter
from itertools import combinations, product

from ..fiftyfive.turnboard import certificates
from .aheadsplit import full, table

RETRACT = [(69, 58), (57, 46), (58, 47), (5, 22)]
INDEX = [28, 47, 1, 65, 11, 27, 46, 80, 73, 7, 25, 36, 83, 9, 17, 84, 22, 44, 67]
CODE = [
    "8 8 37 6 5 18 34 4 27 31 31 34 33 23 31 31 30 30 28",
    "8 8 37 6 24 18 34 4 27 31 30 34 33 30 23 23 23 30 28",
    "0 2 3 46 2 35 43 2 3 4 4 33 18 27 4 40 28 28 30",
    "46 7 6 37 4 34 18 33 3 41 36 2 40 0 33 43 28 28 30",
    "20 20 21 24 22 22 22 22 1 1 40 35 36 36 36 23 42 42 42",
    "25 25 21 20 22 22 22 22 1 33 26 26 26 36 36 36 42 42 42",
    "20 20 21 32 25 25 25 25 26 33 33 22 22 36 36 36 42 42 42",
    "15 15 20 20 21 21 21 21 22 24 23 23 23 36 36 36 42 42 42",
    "17 2 27 29 18 4 4 18 24 3 40 0 0 1 35 35 43 41 41",
    "43 19 32 16 12 12 12 12 15 14 14 18 9 11 38 0 44 44 44",
    "10 10 11 14 12 12 12 12 15 16 16 16 16 38 38 38 44 44 44",
    "25 25 19 19 16 16 16 16 5 33 26 26 26 38 38 38 44 44 44",
    "16 19 13 5 15 15 15 15 21 45 22 19 16 38 38 38 44 44 44",
    "10 10 16 29 17 17 35 17 41 26 39 9 4 39 39 38 38 45 14",
    "12 12 10 21 11 11 11 11 13 15 15 15 15 13 39 39 45 45 45",
    "12 12 5 13 11 11 11 11 1 10 31 45 45 22 39 39 35 31 31",
    "7 5 29 21 15 13 17 5 11 9 9 19 39 40 40 13 45 14 45",
    "7 7 6 37 9 9 14 9 10 26 38 43 9 40 40 17 39 29 14",
    "7 46 14 14 9 9 32 9 10 26 33 40 9 40 43 17 39 29 32",
]


def kernel(J, G, R):
    def adj(i, j):
        return bool(G[J[i]] >> J[j] & 1)

    support = set(R)
    f = {x: x for x in R}
    for i, j in RETRACT:
        assert i != j and {i, j} <= support
        assert all(not adj(i, y) or adj(j, y) for y in support)
        support.remove(i)
        f = {x: (j if y == i else y) for x, y in f.items()}
    assert support == set(INDEX) and len(INDEX) == 19
    assert all(not adj(x, y) or adj(f[x], f[y]) for x, y in combinations(R, 2))
    names = {x: i for i, x in enumerate(INDEX)}
    M = [list(map(int, s.split())) for s in CODE]
    assert len(M) == 19 and all(len(t) == 19 for t in M)
    A = {(x, y): M[names[f[x]]][names[f[y]]] for x, y in product(R, repeat=2)}
    assert set(A.values()) == set(range(47))
    return A


def book():
    J, G, _, S, F, Q = full()
    k = len(F)
    n = {x: i for i, row in enumerate(F) for x in row}
    R = [x for q in Q for x in q]
    rem = [a for a in S if a not in F]
    core = kernel(J, G, R)
    F0 = {(x, y): k * n[x] + n[y] for x, y in product(n, repeat=2)}
    F1, c = table(R, n, Q, rem, k, k**2, False)
    F2, e = table(R, n, Q, rem, k, k**2 + c, True)
    offset = k**2 + c + e
    assert (k**2, c, e) == (961, 211, 211)
    U = F0 | F1 | F2 | {a: v + offset for a, v in core.items()}
    return J, G, U, offset


def audit(J, G, U):
    T = range(len(J))
    assert set(U) == set(product(T, repeat=2))
    classes = [[] for _ in range(max(U.values()) + 1)]
    for w, c in sorted(U.items()):
        classes[c].append(w)

    def hit(a, b):
        return a == b or G[J[a]] >> J[b] & 1

    rows = []
    for group in classes:
        assert group
        fwd, rev = [], []
        for (x, y), (a, b) in combinations(group, 2):
            assert not hit(x, a) or not hit(y, b)
            if x != a and hit(x, a):
                fwd.append([[x, y], [a, b]])
            if y != b and hit(y, b):
                rev.append([[x, y], [a, b]])
        rows.append((fwd[:1], rev[:1]))
    return classes, rows


def run(times, inputs):
    J, G, U, offset = book()
    classes, rows = audit(J, G, U)
    assert len(classes) == 1430
    d = certificates()["dual"]

    def part(i, j):
        block = classes[i:j]
        weights = [sum(d[x] * d[y] for x, y in group) for group in block]
        return {
            "sizes": dict(sorted(Counter(map(len, block)).items())),
            "mass": dict(sorted(Counter(weights).items())),
            "deficit": len(block) * 25 - sum(weights),
            "words": sum(map(len, block)),
            "orientation": dict(
                sorted(
                    Counter(
                        ("late" if a else "early") + ("-late" if b else "-early")
                        for a, b in rows[i:j]
                    ).items()
                )
            ),
        }

    first = next(([v, a[0], b[0]] for v, (a, b) in enumerate(rows) if a and b), None)
    return {
        "parts": [
            part(0, 961),
            part(961, 1172),
            part(1172, offset),
            part(offset, len(classes)),
        ],
        "price": len(classes),
        "joint": first,
        "decoded": len(U),
        "ceiling": (189**2 + 24) // 25,
    }
