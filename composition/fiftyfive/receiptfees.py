"""When a mixed policy needs an old receipt to beat all rivals."""

from functools import cache
from itertools import product

import numpy as np
import z3

from ..fiftyfour._warmfees import types
from ..fiftyfour.common import past
from ..fortyseven.common import get

REQUIRES = ("receipts",)


def controls(k, Z):
    old = past(54, "changes")[1] if k == "full" else past(54, "partitions")[k][1]
    L = [(a, e, types(s), V) for a, e, s, V, _ in old]
    T = [(a, e, s, [v[:4] for v in V]) for a, e, s, V, _ in Z if s < 8]

    def allcovered(A, B):
        for a, e, s, U in A:
            if not any(
                m <= a
                and n <= e
                and not f & ~s
                and all(
                    any(all(x <= y for x, y in zip(p, q, strict=True)) for q in U)
                    for p in V
                )
                for m, n, f, V in B
            ):
                return False
        return True

    assert allcovered(T, L) and allcovered(L, T)
    return [len(L), len(T)]


def integers(Z):
    # The value 19 disables that exception type on every path.
    T = sorted(product(range(20), repeat=3), key=lambda p: (max(p), sum(p), p))
    V = np.array(T, dtype=np.int16).T
    M = np.array([m for m, *_ in Z])
    F = np.array([s for m, e, s, *_ in Z])
    E = np.array([e for m, e, s, *_ in Z], dtype=np.int16)
    out = []

    @cache
    def age(b, r, w, p):
        return b + V[0] * r + V[1] * w + V[2] * p

    for t in range(3):
        B = np.array(
            [
                np.maximum.reduce([age(b + t * o, r, w, p) for b, r, w, p, o in terms])
                for _, _, _, terms, _ in Z
            ]
        )
        for h in range(2):
            D = np.where(B + h <= 18, E[:, None], 999)
            for m in range(7):

                def score(c, m=m, D=D):
                    z = np.where((F & ~c == 0) & (M <= m))[0]
                    return D[z].min(0) if len(z) else np.full(len(T), 999)

                N = score(31)
                A = score(15)
                C = score(7)
                P = np.minimum.reduce([score(24 + c) for c in [1, 2, 4]])
                Q = np.minimum.reduce([score(8 + c) for c in [1, 2, 4]])
                first = []
                for U in (
                    N < A,
                    N < P,
                    (N < A) & (N < P),
                    (N < A) & (N < P) & (A == Q),
                    A < C,
                    (N < A) & (N < P) & (A < 999),
                ):
                    S = np.flatnonzero(U)
                    if len(S):
                        i = S[0]
                        bills = [int(y[i]) for y in [N, A, C, P, Q]]
                        winners = np.where((M <= m) & (D[:, i] == N[i]))[0]
                        first.append([len(S), T[i], bills, int(winners[0])])
                    else:
                        first.append(None)
                if any(first):
                    out.append([t, h, m, first])
    return out


def continuum(k, Z):
    r, w, p, t, h = z3.Reals("release waiver preload retrieval reveal")
    solver = z3.Solver()
    solver.add(*[v >= 0 for v in (r, w, p, t, h)])

    @cache
    def atom(b, i, j, l, s):
        return b + i * r + j * w + l * p + s * t + h <= 18

    @cache
    def fits(B):
        return z3.And([atom(*v) for v in B])

    rows = [(a, e, s, fits(tuple(map(tuple, L)))) for a, e, s, L, w0 in Z]
    out = []
    for m in range(7):

        def can(x, f, m=m):
            return z3.Or([z for a, e, s, z in rows if a <= m and e <= x and f(s)])

        V = []
        for i, (a, e, s, z) in enumerate(rows):
            if a > m or s < 16 or (s & 7).bit_count() < 2:
                continue
            val = z3.And(z, z3.Not(can(e, lambda q: q < 16 or (q & 7).bit_count() < 2)))
            answer = solver.check(val)
            assert answer in (z3.sat, z3.unsat)
            if answer == z3.sat:
                V.append([i, e])
        diff = z3.Or(
            [
                z3.And(
                    rows[i][3],
                    z3.Not(can(e, lambda q: q < 16 or (q & 7).bit_count() < 2)),
                )
                for i, e in V
            ]
        )
        if k == "full":
            box = z3.And(m == 2, r > 0, r <= 1, w > 6, w <= 9, h == 0, t == 0)
            assert solver.check(diff != box) == z3.unsat
            if m == 2:
                assert solver.check(diff, can(999, lambda q: q < 16)) == z3.unsat
                assert solver.check(diff, can(6, lambda q: True)) == z3.unsat
                assert solver.check(diff, z3.Not(can(7, lambda q: True))) == z3.unsat
        if k == "drop":
            box = z3.And(
                h == 0,
                r > 1,
                r + t <= 2,
                z3.Or(
                    z3.And(m == 1, z3.Or(r + w <= 2, w + p <= 2)),
                    z3.And(m == 2, w <= 2),
                    z3.And(m == 3, w > 1, w <= 4),
                ),
            )
            assert solver.check(diff != box) == z3.unsat
        if V:
            # One designated old address suffices on every qualifying plan.
            slot = {"full": 2, "drop": 1}[k]
            assert all(
                {x // 4096 for x in Z[i][-1] if x >= 4096} == {slot} for i, _ in V
            )
        if V:
            checks = []
            for q in (
                t > 0,
                h > 0,
                can(999, lambda q: q < 16),
                can(999, lambda q: (q & 7).bit_count() <= 1),
            ):
                code = solver.check(diff, q)
                assert code in (z3.sat, z3.unsat)
                checks.append(code == z3.sat)
            out.append([m, V, checks])
    return out


def run(times, inputs):
    result = {}
    for k, L in get("receipts", inputs)["rules"].items():
        Z = L["plans"]
        result[k] = {
            "control": controls(k, Z),
            "integers": integers(Z),
            "real": continuum(k, Z),
        }
    return result
