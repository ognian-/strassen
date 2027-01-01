"""Shared polar constraints with two legal planes, then full vertical sign costs."""

from ..sixtyfour.observations_halves import (
    inspect,
    past,
    signvec,
    transfers,
    vertical,
    walsh,
)
from ._write import emit


def swap(g, q, u, v):
    a = vertical(g)[q][0]
    D = {a: v, a ^ u: v ^ u, v: a, v ^ u: a ^ u}
    return [(x & 64) | D.get(x % 64, x % 64) for x in g]


def run():
    old = past(64, "observations_halves")[0]
    base = old["audit"]["g"]
    assert [a + b for *_, a, b in old["readings"]][3:5] == [40, 42]
    H = transfers()["labels"]
    rows = []
    for q, r in ((0, 6), (1, 9)):
        for v, u in ((52, 1), (60, 1), (52, 2), (60, 2)):
            g = swap(swap(base, q, 1, 44), r, u, v)
            R = inspect(g)
            P = R["planes"]
            V, W = ({x ^ p[0] for x in p} for p in (P[q], P[r]))
            U = {0, 1, 2, 3}
            checks = []
            for i, t, e, d, a, b in R["readings"]:
                S, T = (V, W) if e not in (q, r) else (U, W if e == q else V)
                J = S & T
                K = signvec(H[i], t, 64)
                F = [0] * 128
                for x, y in zip(g, K + [-x for x in K], strict=True):
                    F[x] = y
                B = []
                for eps in (1, -1):
                    C = walsh(
                        [
                            (x + eps * y) // 2
                            for x, y in zip(F[:64], F[64:], strict=True)
                        ]
                    )
                    assert {x % 4 for x in C} == {0}
                    h = sum(x % 8 == 4 for x in C)
                    assert (
                        h in {1: {24, 32, 40}, 2: {16, 32, 48}, 4: {0, 32, 64}}[len(J)]
                    )
                    B.append(h)
                if len(J) == 1:
                    assert a + b >= 48
                if len(J) == 2 and len(U & V & W) > 1:
                    assert a + b >= 42
                checks.append(B)
            rows.append(
                {"pair": [q, r], "angles": [sorted(V), sorted(W)], "polar": checks, **R}
            )
    return rows


if __name__ == "__main__":
    emit(run)
