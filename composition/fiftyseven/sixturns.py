"""A marked sixth step with adjacent permutations of the other five labels."""

from collections import Counter
from itertools import combinations, permutations, product
from math import prod

VERTICES = (2, 3, 5, 7, 11, 13)


def loops(n=6):
    V = VERTICES[:n]
    p = prod(V)
    out = []
    for row in product(*(range(1, x) for x in V)):
        points = [x * (p // q) for x, q in zip(row, V, strict=True)]
        steps = [
            (a - b) % p for a, b in zip(points, points[1:] + points[:1], strict=True)
        ]
        assert sum(steps) % p == 0
        out.append(steps)
    return p, out


def subsets(m):
    return [tuple(i for i in range(m) if k >> i & 1) for k in range(1 << m)]


def permuting(m):
    Q = subsets(m)
    return [tuple(sum(1 << p[i] for i in S) for S in Q) for p in permutations(range(m))]


def record(p, x):
    S = [x[0]]
    for y in x[1:]:
        S += [v + y for v in S]
    return bytes(a // p for a in S)


def chain(q):
    return tuple(q[(1 << k) - 1] for k in range(1, (len(q)).bit_length()))


def marginals(B, n):
    return [tuple(col.count(i) for i in range(n)) for col in zip(*B, strict=True)]


def gap(a, b):
    return max(abs(x - y) for x, y in zip(a, b, strict=True))


def ties(n, t, p):
    def one(first):
        A = [1 << first, (1 << first) + 1]
        A += [A[-1] + (1 << (3 - first))]
        return (*A, *[(1 << i) - 1 for i in range(4, n)])

    a = one(1)
    b = one(2)
    T = [tuple(row[k] for k in a) for row in t]
    U = [tuple(row[k] for k in b) for row in t]
    x, y = [marginals(B, n) for B in (T, U)]
    assert x[0] == y[0] and x[1] != y[1] and x[2:] == y[2:]
    J = [Counter((v[0], *v[2:]) for v in B) for B in (T, U)]
    return {
        "grid": p,
        "given_15": [x, y],
        "adjacent_joint": [sorted(h.items()) for h in J],
        "joint_gap": max(abs(J[0][q] - J[1][q]) for q in set(J[0]) | set(J[1])),
        "changed_single": sum(v[0] != w[0] for v, w in zip(T, U, strict=True)),
    }


def clauses(table, Q):
    """For each error budget, return the masks of distinguishers."""
    W = [[gap(a, b) for b in table] for a in table]
    A = []
    for v, w in combinations(Q, 2):
        A.append([W[i][j] for i, j in zip(v, w, strict=True)])
    delta = min(map(max, A))
    errors = sorted({0, 1, (delta - 1) // 2, delta // 2})
    out = []
    for err in errors:
        R = Counter(sum(1 << i for i, a in enumerate(row) if a > 2 * err) for row in A)
        minimal = []
        for mask in sorted(set(R) - {0}, key=lambda k: (k.bit_count(), k)):
            if not any((w & mask) == w for w in minimal):
                minimal.append(mask)
        out.append(
            [
                err,
                R[0],
                len(R),
                sorted(Counter(w.bit_count() for w in minimal).items()),
                minimal,
            ]
        )
        if not R[0] and len(out) > 1 and any(r[-1] == minimal for r in out[:-1]):
            out[-1][-1] = None
    return delta, out


def plan(n, mark):
    P, X = loops(n)
    Q = permuting(n - 1)
    B = [record(P, x) for x in X if not mark or x[0] < P // 2]
    S = marginals(B, n)
    H = [Counter(bytes(v[i] for i in C) for v in B) for C in map(chain, Q)]
    return {
        "n": n,
        "mark": mark,
        "population": len(B),
        "marginals": S,
        "tied": ties(n, B, P) if mark else None,
        "home": [
            len({tuple(S[k] for k in chain(q)) for q in Q}),
            len({tuple(sorted(h.items())) for h in H}),
        ],
        "separation": clauses(S, Q),
    }


def run(times, inputs):
    return [plan(n, mark) for n in (5, 6) for mark in range(2)]
