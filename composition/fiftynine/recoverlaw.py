"""An online instrument that separates laws after any two common replies."""

from functools import cache
from itertools import combinations

import numpy as np
from sympy import Matrix

from .multiply import LEFT, E, left, spun


def axis(x):
    return tuple(map(int, x[1:]))


def vec(x):
    return np.array([0, *x], np.int64)


def answer(A, qa):
    a, b = map(vec, qa)
    return axis(np.einsum("i,j,ijk->k", a, b, A))


@cache
def block(qa):
    a, b = map(vec, qa)
    return left(a) @ left(b) + int(a @ b) * E


@cache
def null(rows):
    if not rows:
        return tuple(map(tuple, E.tolist()))
    A = Matrix.vstack(*[Matrix(block(q) - h * left(vec(c))) for q, c, h in rows])
    return tuple(tuple(map(int, z)) for z in A.to_DM().nullspace().to_Matrix().tolist())


def candidates(hist):
    return [null(tuple((q, c, h) for q, c in hist)) for h in (1, -1)]


def cross(s, qa):
    # Direct Clifford expectations. Use unbounded products, also on integer null bases.
    u = np.array(s, dtype=object)
    v = (LEFT @ u) @ (block(qa) @ u)
    return u @ u, v


def plane(rows):
    return Matrix([list(r) for r in rows]).rank()


def legal(qa, hist):
    if plane(qa) != 2:
        return False
    if any(plane(q + qa) < 4 for q, c in hist):
        return False
    for v in combinations(hist, 2):
        ps = candidates(v)
        if not any(ps):
            continue
        if plane(tuple(w for q, c in v for w in (*q, c)) + qa) < 7:
            return False
        for space in ps:
            assert len(space) <= 2
            if len(space) == 2:
                s, t = space
                n, u = cross(s, qa)
                if np.array_equal(
                    n * block(qa).astype(object) @ np.array(t, dtype=object),
                    sum(int(k) * L.astype(object) for k, L in zip(u, LEFT, strict=True))
                    @ np.array(t, dtype=object),
                ):
                    return False
    return True


def choices():
    for i, j in [(1, 2), (3, 4), (5, 6)]:
        yield axis(E[i]), axis(E[j])
    yield axis(E[5]), axis(E[1] + E[6])
    from random import Random

    rng = Random(1701)
    while True:
        yield tuple(tuple(rng.randint(-2, 2) for _ in range(7)) for j in range(2))


def replay(f, e):
    A = spun(E[0], 1)
    B = spun(E[3], 1)
    stream = choices()
    hist = []
    log = []
    for j in range(3 + 2 * f + e):
        k = 0
        while True:
            qa = next(stream)
            k += 1
            if legal(qa, hist):
                break
        erasure = 2 <= j < 2 + e
        lie = 2 + e <= j < 2 + e + f
        x, y = answer(A, qa), answer(B, qa)
        if j < 2:
            assert x == y
        else:
            assert x != y
        label = None if erasure else y if lie else x
        if not erasure:
            hist.append((qa, label))
        log.append([qa, x, y, label, k])
    assert sum(label != x for qa, x, y, label, k in log if label is not None) == f
    assert sum(label != y for qa, x, y, label, k in log[:-1] if label is not None) == f
    almost = sum(
        len(v)
        for sub in combinations(hist[:-1], len(hist) - 1 - f)
        for v in candidates(sub)
    )
    ambiguous = candidates(hist[:2])
    results = []
    for keep in combinations(range(len(hist)), len(hist) - f):
        fits = candidates([hist[i] for i in keep])
        if any(fits):
            assert [len(v) for v in fits] == [1, 0] and not any(fits[0][0][1:])
            results.append(keep)
    assert len(results) == 1 and almost >= 2
    return {
        "lies": f,
        "erased": e,
        "initial": ambiguous,
        "record": log,
        "prefix_sum": almost,
        "unique": results[0],
    }


def run(times, inputs):
    return [replay(*p) for p in ((0, 0), (1, 1), (2, 1))]
