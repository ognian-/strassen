"""Price all early changes, including every installed direction and scalar."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np
from sympy import Matrix

from ..fortyseven.common import get
from .closing import compile_solver
from .wirecycle import reduced, rows, text

REQUIRES = ("wirecycle",)


def determinants(M):
    D = np.array(6 * Matrix(M[:14]).inv(), int)
    T = (M @ D).tolist()
    assert np.array_equal(M[:14] @ D, 6 * np.eye(14, dtype=int))

    @cache
    def det(A, B):
        if not A:
            return 6
        v = sum(
            (-1) ** i * T[A[0]][b] * det(A[1:], B[:i] + B[i + 1 :])
            for i, b in enumerate(B)
        )
        assert not v % 6
        return v // 6

    @cache
    def basis(A, B):
        # C is the old list with row B[j] replaced by A[j].
        assert len(A) == len(B)
        sign = det(A, B)
        if abs(sign) != 1:
            return None
        H = np.array(
            [
                [
                    (-1) ** (i + j) * det(A[:j] + A[j + 1 :], B[:i] + B[i + 1 :]) * sign
                    for j in range(len(B))
                ]
                for i in range(len(B))
            ],
            int,
        )
        # 6 I_C = D + D_B * inv(T_AB) * (6 I_B - T_A).
        J = 6 * np.eye(14, dtype=int)[list(B)] - np.array([T[i] for i in A])
        I = (D * 6 + D[:, B] @ H @ J) // 36
        P = list(range(14))
        for a, b in zip(A, B, strict=True):
            P[b] = a
        assert np.array_equal(M[P] @ I, np.eye(14, dtype=int))
        return P, I

    return det, basis


def policy(C, F):
    # All singly supplied columns must use a single spare. Minimize its
    # cap, then minimize the downstream bill without raising that cap.
    n = len(F)
    assert np.gcd.reduce(F, axis=0).min() == 1 and (np.gcd.reduce(F, axis=0) == 1).all()
    unit = abs(F) == 1
    count = int((~unit.any(0)).sum())
    if count:
        return count, None, None, None
    G = np.hstack([F, -np.eye(n, dtype=int)])
    cap = abs(G).max(1)
    price = max(min(cap[w]) for w in unit.T)
    L = np.hstack([C, np.zeros((14, n), int)])
    options = []
    for j in range(14):
        v = []
        for i in np.flatnonzero(unit[:, j] & (cap <= price)):
            v.append((int(abs(L - L[:, j, None] * G[i] * G[i, j]).max()), int(i)))
        options.append(min(v))
    return 0, int(price), max(int(abs(C).max()), max(q for q, _ in options)), options


def proof(p, q, U, W):
    P = [U[k] for k in p] + [8, 7]
    S = [U[k] for k in q] + [53, 52]
    I = np.array(Matrix(W[P]).inv(), int)
    F = W[S] @ I
    R = policy(I[:14, :14], F[:-2, :14])
    assert not R[0]
    assert (np.gcd.reduce(F, axis=0) == 1).all()
    G = np.hstack([F, -np.eye(len(S), dtype=int)])
    V = W[P + S]
    cap = max(abs(I).max(), 1)
    L = np.hstack([I, np.zeros((16, len(S)), int)])
    assert np.array_equal(L @ (49 * V), 49 * np.eye(16, dtype=int))
    choices = [i for _, i in R[-1]] + [len(S) - 2, len(S) - 1]
    Z = []
    for j, i in enumerate(choices):
        assert abs(G[i, j]) == 1
        H = L - L[:, j, None] * G[i] * G[i, j]
        assert not H[:, j].any()
        assert np.array_equal(H @ (49 * V), 49 * np.eye(16, dtype=int))
        cap = max(cap, abs(H).max())
        Z.append(int(abs(H).max()))
    assert cap == R[2]
    return {
        "primary": P,
        "spares": S,
        "suppliers": choices,
        "relations": G.tolist(),
        "caps": Z,
        "intact": int(abs(I).max()),
    }


def exact(group, basis, M, U, W):
    missing = Counter()
    profiles = Counter()
    direct = []
    winners = {}
    portfolio = []
    for mask in group:
        A = rows(mask)
        B = tuple(sorted(set(range(14)) - set(A)))
        V = tuple(k for k in A if k >= 14)
        found = False
        for P in combinations(V, len(B)):
            rec = basis(P, B)
            if rec is None:
                continue
            p, I = rec
            q = sorted(set(A) - set(p))
            F = M[q] @ I
            j = int(np.gcd.reduce(F, axis=0).max())
            if j != 1:
                missing[j] += 1
                continue
            found = True
            count, a, r, _rule = policy(I, F)
            profiles[count, a, r] += 1
            portfolio.append([mask, sum(1 << j for j in p), count, a, r])
            if count:
                continue
            v = (r, int(abs(I).max()), p, q)
            if a not in winners or v < winners[a]:
                winners[a] = v
        if found:
            direct.append(mask)
    return {
        "lost_gcd": sorted(missing.items()),
        "sets": len(direct),
        "portfolio": portfolio if group and (group[0] >> 14).bit_count() == 5 else [],
        "profiles": [
            [i, a, r, h] for (i, a, r), h in sorted(profiles.items(), key=str)
        ],
        "winners": [
            [a, r, b, proof(p, q, U, W)] for a, (r, b, p, q) in sorted(winners.items())
        ],
    }


def all_erasures(M, ids):
    # Gcd of all maximal minors omitting each row, direct integer control.
    V = M[rows(ids)].tolist()
    from sympy.matrices.normalforms import hermite_normal_form

    return [
        abs(int(hermite_normal_form(Matrix(V[:i] + V[i + 1 :]).T).det()))
        for i in range(len(V))
    ]


def survey(M, U, W, data):
    _, B = determinants(M)
    result = []
    group = []
    for line in data.splitlines():
        terms = line.split()
        if terms[0] == "menu":
            group.append(int(terms[1]))
            continue
        t, s, *counts = map(int, terms[1:])
        assert len(group) == len(set(group)) == counts[-1] and counts[0] == comb(25, t)
        assert all(
            w.bit_count() == 14 + s and (w >> 14).bit_count() == t for w in group
        )
        body = exact(group, B, M, U, W)
        if t == 4:
            g = [all_erasures(M, i) for i in group]
            body["direct_control"] = [[v, i] for v, i in zip(group, g, strict=True)]
        result.append({"spares": s + 2, "omitted": t - s, "counts": counts, **body})
        group = []
    return result


def run(times, inputs):
    W, U, M = reduced()
    assert get("wirecycle", inputs)["projected"] == U
    with TemporaryDirectory() as d:
        solver = compile_solver(d, "_wirechanges")
        data = check_output(
            [solver],
            input=text(M)
            + "".join(
                f"{t} {s} 1\n" for t in range(2, 6) for s in range(2, min(t, 4) + 1)
            ),
            text=True,
        )
    return survey(M, U, W, data)
