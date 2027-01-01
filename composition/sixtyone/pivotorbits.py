"""Two fixed conjugate golden lists, and rational opposite products on 25 orbits."""

import numpy as np

from ..fortyseven.common import past
from ..sixty.choicesbase import emit


def vectors(k):
    src = past(59, "pentagon")
    H = np.array(
        [[(-1) ** ((i & j).bit_count()) for i in range(16)] for j in range(16)]
    )
    P = np.asarray(src["maps"])

    def flatten(a, b):
        return (a[:, None, :] * b[None, :, :]).reshape(49, 16)

    x, y = P[2 * k].transpose(2, 0, 1)
    s, t = P[2 * k + 1].transpose(2, 0, 1)
    a = (flatten(x, s) + flatten(y, t)) @ H
    b = (flatten(x, t) + flatten(y, s) + flatten(y, t)) @ H
    J = np.eye(7, dtype=int).reshape(49)
    keep = (abs(a) + abs(b)).sum(axis=1) > 0
    assert not J[~keep].any()
    A = a[keep]
    B = b[keep]
    I = J[keep]
    assert len(I) == 9
    V = src[("s", "r")[k]]
    E = [V[i] ^ V[(i + 1) % 5] for i in range(5)]
    D = [V[(i + 2) % 5] ^ V[(i + 4) % 5] for i in range(5)]
    if k:
        E, D = D, E
    U = np.einsum("ix,jy->xyij", A, A + B) - np.einsum("ix,jy->xyij", B, B)
    W = np.einsum("ix,jy->xyij", B, A) - np.einsum("ix,jy->xyij", A, B)
    slots = np.stack([U, W], -1).reshape(16, 16, -1)
    target = np.stack([np.outer(I, I), np.zeros((9, 9), int)], -1).ravel()
    # No rational answer for two copies in the same embedding.
    w = H[src[("r", "s")[k]]].sum(axis=0)
    assert (
        w[V].tolist() == [1] * 5
        and w[E].tolist() == [1] * 5
        and w[D].tolist() == [-3] * 5
        and w[0] == 5
    )
    # Trace the last two-dimensional block before division by -2a.
    f = A[5] + A[8]
    g = B[5] + B[8]
    assert np.array_equal(f, 2 * (1 - k) * w) and np.array_equal(g, -2 * w)
    return V, E, D, slots, target


def rank7(rows):
    a = rows.copy() % 7
    n = 0
    for j in range(a.shape[1]):
        pivots = np.flatnonzero(a[n:, j])
        if not len(pivots):
            continue
        i = n + pivots[0]
        a[[n, i]] = a[[i, n]]
        a[n] = a[n] * pow(int(a[n, j]), -1, 7) % 7
        a[n + 1 :] = (a[n + 1 :] - a[n + 1 :, j, None] * a[n]) % 7
        n += 1
    return n


def orbit(k, m):
    V, E, D, L, t = vectors(k)
    G = E + D + [0]

    def match(a, b, d, r=m):
        return [(a[i], b[(r * i + d) % 5]) for i in range(5)]

    def cross(a, b):
        return [(i, j) for i in a for j in b]

    def apply(ij):
        return sum(L[i, j] for i, j in ij)

    old = [(match(V, V, d, 1), -5) for d in range(5)] + [
        (cross(V, G), 1),
        (cross(G, V), 1),
    ]
    for ij, w in old:
        assert np.array_equal(w * apply(ij), 25 * t)
    assert np.array_equal(-apply(cross(G, G)), 25 * t)
    slopes = [int(np.array_equal(-apply(match(V, V, d)), 5 * t)) for d in range(5)]
    groups = [match(a, b, d) for a in [E, D] for b in [E, D] for d in range(5)]
    groups += [cross(E, [0]), cross(D, [0]), cross([0], E), cross([0], D), [(0, 0)]]
    assert len({p for g in groups for p in g}) == 121
    rows = np.asarray([apply(g) for g in groups])
    rank = rank7(rows)
    assert rank == 15
    A, B, C, F = (rows[i : i + 5] for i in range(0, 20, 5))
    assert np.all(A + F == A[0] + F[0]) and np.all(A + B + C == A[0] + B[0] + C[0])
    # Each row has target 375; the order of the singleton orbits is E0,D0,0E,0D,00.
    controls = [
        [
            90,
            0,
            0,
            0,
            0,
            30,
            0,
            0,
            0,
            0,
            30,
            0,
            0,
            0,
            0,
            -15,
            0,
            0,
            0,
            0,
            15,
            0,
            15,
            0,
            0,
        ],
        [
            15,
            0,
            0,
            0,
            0,
            -20,
            0,
            0,
            0,
            0,
            -20,
            0,
            0,
            0,
            0,
            -40,
            0,
            0,
            0,
            0,
            0,
            -5,
            0,
            -5,
            0,
        ],
        [
            30,
            0,
            0,
            0,
            0,
            -15,
            0,
            0,
            0,
            0,
            -15,
            0,
            0,
            0,
            0,
            -30,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            15,
        ],
    ]
    for row in controls:
        # A-B-F must be +15 at each d.
        row[15] += 60
        row[16:20] = [-15] * 4
        assert np.array_equal(np.array(row) @ rows, 375 * t)
    paid = [
        [0, 0, 15, 15, 15, *([0] * 10), -15, -15, 0, 0, 0, 6, -3, 6, -3, 0],
        [
            15,
            15,
            0,
            0,
            0,
            0,
            0,
            -5,
            -5,
            -5,
            0,
            0,
            -5,
            -5,
            -5,
            0,
            0,
            -10,
            -10,
            -10,
            0,
            0,
            0,
            0,
            15,
        ],
    ]
    assert not any(a * b for a, b in zip(*paid, strict=True))
    for row in paid:
        assert np.array_equal(np.array(row) @ rows, 375 * t)
    sizes = [sum(len(g) for g, x in zip(groups, w, strict=True) if x) for w in paid]
    return {
        "slope": m,
        "rank7": rank,
        "controls": controls,
        "payment": paid,
        "sizes": sizes,
        "VV": slopes,
    }


def run():
    return [
        {"orbits": vectors(k)[:3], "prices": [orbit(k, m) for m in range(1, 5)]}
        for k in range(2)
    ]


if __name__ == "__main__":
    emit(run)
