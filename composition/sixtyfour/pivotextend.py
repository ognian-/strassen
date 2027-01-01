"""Use five opposite readings to build a disjoint reserve on board two."""

from fractions import Fraction as Q
from itertools import combinations
from math import lcm

import numpy as np

from ._write import emit
from .pivotloss import contact, independent, past, walsh


def run():
    p = past(60, "batchdistance")["partial"][1]
    P, B = [[[(i, Q(x)), (k, Q(y))] for i, k, x, y in p[z]] for z in ("P", "Q")]
    H = walsh(16)
    L, R = [
        sorted(set(range(16)) - {i for line in side for i, x in line})
        for side in (P, B)
    ]
    rows = sorted(independent(L, B, H), key=lambda q: (len(q), q))
    X = list(combinations(R, 5))
    Y = [tuple(sorted(set(R) - set(i))) for i in X]
    rev = [X.index(i) for i in Y]
    hits = []
    for f, g in combinations(rows, 2):
        if set(dict(f)) & set(dict(g)):
            continue
        old = P + [f, g]
        m = [lcm(*(x.denominator for j, x in line)) for line in old]
        C = np.array(
            [
                [sum(int(v * x) * int(H[i, j]) for j, x in line) for i in range(16)]
                for v, line in zip(m, old)
            ]
        )
        ds = np.rint(np.linalg.det(C[:, X].transpose((1, 0, 2)))).astype(int)
        for a, b in enumerate(rev):
            if a >= b or not ds[a] or not ds[b]:
                continue
            menu = []
            for j in (a, b):
                M = C[:, X[j]]
                z = np.rint(np.linalg.solve(M, m) * ds[j]).astype(int)
                assert np.array_equal(M @ z, np.asarray(m) * ds[j])
                menu.append([(i, Q(int(x), int(ds[j]))) for i, x in zip(X[j], z) if x])
            assert all(contact(u, v) == 1 for u in old for v in menu + B)
            lines = [f, g, *menu]
            denom = lcm(*(x.denominator for line in lines for h, x in line))
            hits.append(
                [
                    denom,
                    sum(map(len, lines)),
                    [[[h, str(x)] for h, x in line] for line in lines],
                ]
            )
        if hits:
            break
    return min(hits)


if __name__ == "__main__":
    emit(run)
