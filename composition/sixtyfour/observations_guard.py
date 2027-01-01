"""Both ends of the scale interpolation, prescribed even stretch and all directed rescues."""

import json
from fractions import Fraction as Q
from math import log2, sqrt

from ..sixtythree.observations_guard import check, cuts, ordinary_bound, past, rescue
from ._write import emit


def packed(T, stride):
    u = -(10**9)
    n = 0
    for v in T:
        if v - u >= stride:
            n += 1
            u = v
    return n


def run():
    old = past(63, "observations_guard")
    R = json.loads(json.dumps(rescue()))
    assert R == old["rescue"]
    W = check()
    # JSON changes tuple storage to lists.
    assert json.loads(json.dumps(W)) == old["separation"]
    for q, w, H, _, checks in past(62, "observations_joint")["finite"]:
        for n, j, _, _, v, c in checks:
            assert ordinary_bound(n, j, 36, H)[0] == v and c == n // 2 * (q + w) + q
    sizes = []
    for f in range(6, 13):
        E, d = cuts(f)
        G = sorted(E)
        j = round(f * (1 - log2((1 + sqrt(5)) / 2)))
        T = [k for k in G if not any(x % 2 for x in E[k][:j])]
        stride = 2 << j
        windows = [
            [u for u in T if -d < 160 * u < d],
            [u for u in T if -8 * d < 160 * u < -7 * d],
        ]
        s = []
        for U in windows:
            if U:
                i = U[len(U) // 2]
                for sign in (-1, 1):
                    D = (*E[i], sign)
                    t = Q(i, d)
                    for x in D[:-1]:
                        t = t * Q(3, 2) + x
                        assert abs(t) < 1
                    assert not t
                    s.append([i, D])
        sizes.append(
            [
                f,
                j,
                len(T),
                packed(T, stride),
                packed(G, stride),
                [len(r) for r in windows],
                s,
            ]
        )
    return {"ages": sizes, "actual": W, "types": R, "fees": old["controls"]}


if __name__ == "__main__":
    emit(run)
