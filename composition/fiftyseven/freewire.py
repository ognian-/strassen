"""Price each erasure and response at the installed list, independently of scalar repair."""

from functools import cache
from itertools import product

import numpy as np

from .nestedwire import groups, rows
from .wirebills import determinants
from .wirecycle import reduced

REQUIRES = ("wirecycle", "wirebills")


@cache
def multipliers(s, t):
    return np.array(list(product(range(-t, t + 1), repeat=s)), int)


def obstruction(G, L):
    # Forbid a pair of proportional readings using both columns of the
    # relation basis. Losing one fixes the other coefficient exactly.
    n = G.shape[1]
    result = (1, None)
    for j in range(n):
        k = np.flatnonzero(G[:, j])[0]
        A = np.flatnonzero((G * G[k, j] == G[:, j, None] * G[k]).all(0))
        M = L[:, A] - L[:, j, None] * G[k, A] // G[k, j]
        assert np.array_equal((L[:, A] - M) * G[k, j], L[:, j, None] * G[k, A])
        u = int(abs(M).max())
        if u > result[0]:
            r, h = map(int, np.unravel_index(abs(M).argmax(), M.shape))
            result = (u, [j, int(A[h]), r, int(M[r, h])])
    return result


def decide(G, L, t):
    n = G.shape[1]
    z = multipliers(len(G), t) @ G
    records = [None] * 14
    for i in sorted(range(14), key=lambda j: -abs(L[j]).max()):
        options = L[i] + z
        solutions = options[(abs(options[:, :14]) <= t).all(1)]
        legal = solutions == 0
        if not len(solutions):
            return False, [i, -1]
        if not legal.any(0).all():
            return False, [i, int(np.flatnonzero(~legal.any(0))[0])]
        records[i] = solutions[legal.argmax(0)]
    R = np.array(records).transpose((1, 0, 2))
    assert R.shape == (n, 14, n) and not np.diagonal(R, axis1=0, axis2=2).any()
    return True, R


def run(times, inputs):
    U, V = groups(inputs)
    W, T, M = reduced()
    assert U == T
    _, basis = determinants(M)
    result = []
    for s, group in enumerate(V[1:], 2):
        picked = {}
        for mask, p, count, a, r in group:
            picked.setdefault(mask, p)
        systems = []
        for mask, p in sorted(picked.items()):
            A = tuple(k for k in rows(p) if k >= 14)
            B = tuple(k for k in range(14) if not p >> k & 1)
            P, I = basis(A, B)
            S = rows(mask ^ p)
            G = np.hstack([M[S] @ I, -np.eye(s, dtype=int)])
            L = np.hstack([I, np.zeros((14, s), int)])
            lo, fail = obstruction(G, L)
            systems.append((lo, mask, fail, G, L, P + S))
        tests = []
        for t in range(min(r[0] for r in systems), 13):
            successes = []
            misses = []
            for lo, mask, fail, G, L, D in systems:
                if lo > t:
                    misses.append([mask, lo, fail])
                    continue
                ok, H = decide(G, L, t)
                if not ok:
                    misses.append([mask, 0, H])
                    continue
                assert (H @ (49 * M[D]) == 49 * np.eye(14, dtype=int)).all()
                successes.append(mask)
                if len(successes) == 1:
                    labels = [U[i] for i in D] + [8, 7, 53, 52]
                    n = len(labels)
                    Y = np.zeros((n, 16, n), int)
                    Y[: n - 4, :14, : n - 4] = H
                    Y[n - 4 :, :14, : n - 4] = H[0]
                    for j in range(n):
                        for i in (0, 1):
                            v = n - 4 + i
                            if j == v:
                                v += 2
                            Y[j, 14 + i, v] = 1
                            Y[j, 0, v] = -1
                    assert not np.diagonal(Y, axis1=0, axis2=2).any()
                    assert (
                        int(abs(Y).max()) == t
                        and (Y @ (49 * W[labels]) == 49 * np.eye(16, dtype=int)).all()
                    )
                    witness = {
                        "order": labels,
                        "caps": abs(Y).max((1, 2)).tolist(),
                        "first": Y[0].tolist(),
                    }
            tests.append([t, len(misses), len(successes)])
            if successes:
                break
        assert successes
        result.append(
            {
                "spares": s + 2,
                "lower": min(r[0] for r in systems),
                "tests": tests,
                "menus": successes,
                "sample": witness,
            }
        )
    return result
