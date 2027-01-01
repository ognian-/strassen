"""A signed normal derivative measured at the intermediate installed products."""

from functools import reduce
from itertools import combinations, combinations_with_replacement
from math import gcd
from operator import matmul

import numpy as np

from ..sixty.choicesbase import emit
from .spinorgames import bank, words
from .spinorplanes import E, L, T

X = words()
G = E.copy()
G[4:, 4:] = L[3, 4:, 4:]
Y = G @ X @ G.T
assert np.array_equal(X.T @ Y, -Y.T @ X)
assert not (X * Y).any()


def angles():
    data = []
    for c, s, d in ((1, 0, 1), (0, 1, 1), (3, 4, 5), (3, -4, 5), (5, 12, 13)):
        U = c * E + s * G
        U[:4, :4] = d * np.eye(4, dtype=int)
        assert np.array_equal(U @ U.T, d**2 * E)
        assert np.array_equal(U @ X @ U.T, d * (c * X + s * Y))
        product = np.einsum("ia,jb,kc,abc->ijk", U, U, U, T)
        P = product.transpose(0, 2, 1)
        v, w = c * c - s * s, 2 * c * s
        # The unknown multiplication changes by the recovered phase.
        assert np.array_equal(P[1, 4:, 4:], d * (v * L[1, 4:, 4:] - w * L[2, 4:, 4:]))
        assert np.array_equal(P[2, 4:, 4:], d * (v * L[2, 4:, 4:] + w * L[1, 4:, 4:]))
        # Acting on the actual transported labels.
        matrices = np.einsum("ia,ijk->ajk", U, P)
        assert np.array_equal(matrices, d**2 * (U @ L @ U.T))
        actual = matrices // (d * d)
        assert np.array_equal(actual * d * d, matrices)
        left = reduce(matmul, [actual[j] for j in (1, 2, 4)])
        right = reduce(matmul, [actual[j] for j in (3, 5, 6, 7)])
        assert np.array_equal(left, d**5 * (c * X + s * Y))
        assert np.array_equal(left @ right, d**14 * E)
        # One independent ordered product tests L_1 on the opposite input.
        r = product[1, 4]
        assert np.array_equal(r, d * (v * E[5] - w * E[6]))
        data.append([c, s, d, v, w, r.tolist()])
    return data


def coefficients(A, B, C):
    def f(U, V):
        return (U * V).sum((1, 2))

    p, q = f(A, X), f(A, Y)
    r, s = f(B, X.T), f(B, Y.T)
    a, b, u = p * r, q * s, p * s + q * r
    result = np.stack((a + b, a - b, u), axis=1)
    target = result.T @ C.reshape(len(C), 64)
    assert np.array_equal(target[0], 2 * E.ravel()) and not target[1:].any()
    return result


def shared(P, sign):
    # The output is d(k+u*cos(2t)+v*sin(2t)). The two axis columns
    # must span a plane. If the constant is in it, opposite orientations
    # intersect exactly when the preimage centre has norm at most one.
    for (a, b, c), (r, s, t) in combinations(P, 2):
        D = b * t - c * s
        if not D:
            continue
        if not sign:
            return True
        x, y = a * t - r * c, r * b - a * s
        if x * x + y * y > D * D:
            return True
        return any(k * D != u * x + v * y for k, u, v in P)
    return False


def record(result):
    by = {}
    for i, (a, b, c) in enumerate(result.tolist()):
        if a == b == c == 0:
            continue
        g = gcd(a, b, c)
        if (a, b, c) < (0, 0, 0):
            g = -g
        by.setdefault((a // g, b // g, c // g), []).append(i)
    checks = []
    for signed in (False, True):
        for loss in (0, 1):
            receipts = None
            counts = []
            if shared(list(by), signed):
                for size in range(1, 7):
                    tested = 0
                    generator = combinations_with_replacement if loss else combinations
                    for selection in generator(list(by), size):
                        if any(len(by[x]) < selection.count(x) for x in set(selection)):
                            continue
                        tested += 1
                        if not all(
                            shared(q, signed)
                            for q in combinations(selection, size - loss)
                        ):
                            continue
                        receipts = [
                            by[x][selection[:i].count(x)]
                            for i, x in enumerate(selection)
                        ]
                        break
                    counts.append(tested)
                    if receipts is not None:
                        break
                assert receipts is not None
            checks.append([signed, loss, receipts, counts])
    return {
        "types": [[k, v] for k, v in by.items()],
        "active": [[i, z] for i, z in enumerate(result.tolist()) if any(z)],
        "prices": checks,
    }


def anonymous(table):
    # Unknown arrival order. The sum determines orientation if it keeps
    # a strict sign; the difference must distinguish reflected phases.
    actual = {}
    for i, x in enumerate(table.tolist()):
        if any(x):
            actual.setdefault(tuple(x), []).append(i)
    examined = []
    for x, y in combinations(actual, 2):
        if not shared([x, y], True):
            continue
        a, b, c = (v + w for v, w in zip(x, y, strict=True))
        d, e, f = (v - w for v, w in zip(x, y, strict=True))
        first = a * a - b * b - c * c
        second = d * d * (b * b + c * c) - (b * e + c * f) ** 2
        success = first > 0 and d != 0 and second >= 0
        examined.append([actual[x][0], actual[y][0], first, second, success])
    return examined


def run():
    data = angles()
    out = {}
    for name in ("classical", "recursive"):
        A, B, C = bank(name)
        table = coefficients(A, B, C)
        for c, s, d, v, w, _ in data:
            D = c * X + s * Y
            assert np.array_equal(
                table @ [d * d, v, w], 2 * (A * D).sum((1, 2)) * (B * D.T).sum((1, 2))
            )
        allowed = np.trace(C, axis1=1, axis2=2) != 0
        field = table * allowed[:, None]
        out[name] = dict(
            record(table),
            trace=record(field),
            anonymous=anonymous(table),
            anonymous_trace=anonymous(field),
        )
    return {"direct": data, "banks": out}


if __name__ == "__main__":
    emit(run)
