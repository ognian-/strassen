"""Common intact frames and ternary local choices for all four-block projections."""

from collections import Counter
from functools import cache
from itertools import product

import numpy as np

from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._editframes import exact, flat, groupmat
from ._editlift import block_action, frame, full_frame
from ._paired import groups, height
from .exposure import allframes


def inverse3(M):
    a, b, c = M

    def cross(a, b):
        x, y, z = a
        u, v, w = b
        return y * w - z * v, z * u - x * w, x * v - y * u

    R = np.array([cross(b, c), cross(c, a), cross(a, b)]).T
    d = (M @ R)[0, 0]
    if abs(d) == 1:
        return R * d
    return None


@cache
def signed(key):
    V = np.array(key, dtype=int).reshape(3, 3)
    sign = []
    for j in range(3):
        sign.extend((i, j) for i in np.flatnonzero(V[:, j])[1:])
    out = []
    for L in product((-1, 1), repeat=len(sign)):
        X = V.copy()
        for (i, j), e in zip(sign, L, strict=True):
            X[i, j] = e
        Y = inverse3(X)
        if Y is not None:
            out.append((X, Y))
    return out


def install(F, X, Y):
    V = np.eye(4, dtype=int)
    U = V.copy()
    V[1:, 1:], U[1:, 1:] = X, Y
    return block_action(F, V, U)


def local(F):
    """Labels can move independently. List the costs for each binary choice."""
    result = []
    for I in groups(F).values():
        if len(I) == 1:
            continue
        i, j = I
        t, n, w = F[i]
        s, b, y = F[j]
        assert np.array_equal(s, t)
        A = height([F[i], F[j]])
        values = [A]
        for r, k in ((i, j), (j, i)):
            _, n, w = F[r]
            _, b, y = F[k]
            prices = []
            for e in (-1, 1):
                D = [(s, n - e * b, w), (s, b, y + e * w)]
                assert np.array_equal(evaluation(D), evaluation([F[r], F[k]]))
                prices.append(height(D))
            values.append(min(prices))
        result.append(values)
    return result


def census(r, P):
    a, X = full_frame(P)
    F, V = frame(a, [0], X)
    assert np.array_equal(evaluation(F), exact(4, [0])) and height(F) == 1
    found = set()
    two = set()
    cnt = 0
    for A, B in signed(tuple(V.flatten())):
        G = install(F, A, B)
        if height(G) > 2:
            continue
        assert np.array_equal(evaluation(G), exact(4, [0]))
        assert flat(groupmat(G)) == flat(groupmat(P))
        cnt += int(height(G) == 1)
        H = local(G)
        for target, cap in [(found, 1), (two, 2)]:
            if height(G) > cap:
                continue
            target.update(
                product(*([i for i, c in enumerate(L) if c <= cap] for L in H))
            )
    return cnt, len(found), len(two)


def run(times, inputs):
    S = get("exposure", inputs)
    result = []
    H = Counter()
    for r, P in allframes(get("intact", inputs)["orbits"]):
        cnt, n, m = census(r, P)
        H[r["spare"], r["link"], cnt, n, m] += 1
    for a, b, T in S["by_orbit"]:
        terms = [
            (k, n, m, v) for (i, j, k, n, m), v in sorted(H.items()) if (i, j) == (a, b)
        ]
        assert sum(v for k, n, m, v in terms) == 28
        one = 6 * sum(n * v for k, n, m, v in terms)
        two = 6 * sum(m * v for k, n, m, v in terms)
        assert one <= T["one"] and two == sum(T.values())
        result.append(
            {
                "spare": a,
                "link": b,
                "one": one,
                "missed_one": T["one"] - one,
                "two": two,
                "missed_two": sum(T.values()) - two,
                "frames": terms,
            }
        )
    return result
