"""Label recovery for products of one pair on each axis.

Exponents in the finite obstruction checks live in Z x (Z/4).
Negating the whole exponent implements complex conjugation on the unit circle.
"""

from collections import Counter
from itertools import combinations, product
from math import factorial, lcm
from random import Random

from sympy import Matrix

GRID = tuple(product(range(-1, 2), repeat=2))
ORDER = ((1, 1), (-1, -1), (1, -1), (-1, 1))


def reasons(L):
    """Classify an arbitrary nonempty list, including repetitions."""
    for a, b in product({x for x, y in L}, {y for x, y in L}):
        if all(x == a or y == b for x, y in L):
            return "cross", (a, b)
    for u in (-1, 1):
        a, b = L[0]
        if all(x + u * y == a + u * b for x, y in L):
            return "diagonal", (u, a + u * b)
    if len(set(L)) == 3:
        for i, j in L:
            diff = {(a - i, b - j) for a, b in L}
            if all((-a, -b) in diff for a, b in diff):
                return "progression", (i, j)
    return None


def price(L):
    """Largest retained bad support determines the minimum losses."""
    H = Counter(L)
    if not H:
        return 0
    cross = max(
        sum(n for (x, y), n in H.items() if x == a or y == b)
        for a, b in product({x for x, y in H}, {y for x, y in H})
    )
    diag = max(
        max(sum(n for (x, y), n in H.items() if x + u * y == a + u * b) for a, b in H)
        for u in (1, -1)
    )
    steps = max(
        (
            H[i, j] + H[x, y] + H[2 * i - x, 2 * j - y]
            for i, j in H
            for x, y in H
            if (x, y) != (i, j)
        ),
        default=0,
    )
    return len(L) - max(cross, diag, steps)


def read(v, row):
    return sorted(
        (x + a * row[0] + b * row[1], t)
        for (a, b), (x, t) in zip(ORDER, v, strict=True)
    )


def witness(L):
    tag, (a, b) = reasons(L)

    def pair(x, y):
        return [(x, 0), (-x, 0), (y, 0), (-y, 0)]

    if tag == "cross":
        u = [(-a * x - b * y, ((x < 0) + (y < 0)) * 2 % 4) for x, y in ORDER]
        v = [(z, (t + 2) % 4) for z, t in u]
    elif tag == "diagonal":
        u, v = (
            (pair(1 - b, 0), pair(-1 - b, 0))
            if a == 1
            else (pair(0, 1 - b), pair(0, -1 - b))
        )
    else:
        s, t = next((x - a, y - b) for x, y in L if (x, y) != (a, b))
        X, Y = t - s, s + t
        u, v = [pair(j * X - a - b, j * Y - a + b) for j in (1, -1)]
    for w in [u, v]:
        assert sum(t for t, _ in w[:2]) == sum(t for t, _ in w[2:])
        assert (sum(t for _, t in w[:2]) - sum(t for _, t in w[2:])) % 4 == 0
    assert u != v and all(read(u, r) == read(v, r) for r in L)
    return tag


def lower(k, real):
    # Exponent shifts use an independent uniform integer example in each coordinate.
    shifts = [
        [2 ** (j * (k + 1) + i) for i in range(k + 1)] for j in range(k + int(real))
    ]
    a = [-shifts[j][j + 1] for j in range(k)]
    z = -shifts[-1][0] if real else 0
    for v in shifts:
        U = []
        V = []
        for eps in product((1, -1), repeat=k):
            x = (
                z
                + v[0]
                + sum(e * (b + t) for e, b, t in zip(eps, a, v[1:], strict=True))
            )
            r = (sum(eps) + int(real)) % 4
            U.append((x, r))
            V.append((x, (r + 2) % 4))

        def measure(D, real=real):
            return sorted(D + [(-x, -t % 4) for x, t in D]) if real else sorted(D)

        assert measure(U) == measure(V)
    return len(shifts)


def certificate(k, match):
    d = k + 1
    E = Matrix([[1, *eps] for eps in product((1, -1), repeat=k)])
    S = []
    for g in match:
        t = Matrix([list(E[abs(h) - 1, :] * (1 if h > 0 else -1)) for h in g]) - E
        assert t.rank() == (E.T * t).rank() > 0
        S.append(t)
    W = Matrix.vstack(*(E.row_join(-t) for t in S))
    V = Matrix.diag(*S)
    y = None
    for h in W.T.nullspace():
        u = h.T * V
        if not u.is_zero_matrix:
            y = h * lcm(*(int(v.q) for v in h))
            break
    assert y is not None and (y.T * W).is_zero_matrix
    row = list(map(int, y.T * V))
    B = factorial(2 * d + 1) * 2 ** (2 * d + 1)
    assert 0 < max(map(abs, row)) <= B
    U = [
        sum(v * (B + 1) ** i for i, v in enumerate(row) if int(i % d != 0) == j)
        for j in range(2)
    ]
    assert U != [0, 0]
    return {
        "ranks": [W.rank(), W.row_join(V).rank()],
        "relation": row,
        "norm_bits": U[0].bit_length(),
        "angle_bits": U[1].bit_length(),
    }


def sample(k, real, rng):
    N = 2**k
    M = []
    for _ in range(k + 1 + int(real)):
        while True:
            p = list(range(1, N + 1))
            rng.shuffle(p)
            if real:
                p = [v * rng.choice([-1, 1]) for v in p]
            if p != list(range(1, N + 1)):
                M.append(p)
                break
    return {"matches": M, **certificate(k, M)}


def run():
    data = []
    for n in range(1, len(GRID) + 1):
        errors = Counter()
        for L in combinations(GRID, n):
            p = price(L)
            assert bool(p) == (reasons(L) is None)
            errors["deletions-" + str(p) if p else witness(L)] += 1
        data.append({"rows": n, "counts": dict(errors)})
    assert price([(-1, 0), (0, 1), (1, -1)]) == 1
    for n in range(3, 30):
        assert price([(j, j * j) for j in range(n)]) == n - 2
    rng = Random(170922)
    return {
        "grid": data,
        "antipodal": [[k, lower(k, False), lower(k, True)] for k in range(1, 9)],
        "cofactor": [
            {"axes": k, "real": r, **sample(k, r, rng)}
            for k in range(1, 5)
            for r in (False, True)
            if k > 1 or r
        ],
    }
