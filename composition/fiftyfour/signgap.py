"""Eight matrices suffice to verify the smallest label change beating parity."""

from itertools import product

import numpy as np

from ..fiftythree.rigidboxes import evaluation
from ..fortyseven.common import get
from ._heights import compress, eliminate, equations
from ._paired import act, canonical, check, factors, groups, height
from .fourbases import adjugate
from .fourcolumns import C, form, setup


def run(times, inputs):
    S = get("foursquare", inputs)
    T = get("fourbases", inputs)
    _d, _a, j, L, K = next(w for w in S["examples"] if w[:2] == [1, 1])
    assert (j, L, K) == (169, [0] * 8 + [398], [188])
    assert T["binary"][j] == [1, 6, 10, 15] and T["binary"][L[-1]] == [2, 11, 13, 14]
    X, Y = [np.array(t) for t in T["frames"][K[0]][2:]]
    intact = []
    for b, c in product((-1, 1), repeat=2):
        N = X.copy()
        N[3, 2:] = [b, c]
        det, A = adjugate(N[None])
        intact.append([b, c, int(det[0]), int(abs(A).max())])
    E = canonical(C)
    Z = act(E, X, Y)
    _, W, B = next(u for u in setup(E, X, Y) if u[0] == 15)
    slots = groups(E)[15]
    entries = []
    for x, y, z in product((-1, 1), repeat=3):
        U = np.array([[0, 1, 1, 0], [1, -1, 0, 1], [0, 0, y, z], [0, x, -y, -z]])
        det, A = adjugate(U[None])
        assert abs(det[0]) == 1
        H = W @ U
        R = (det[0] * A[0]) @ B
        assert abs(H).max() == 1
        val = int(abs(R).max())
        F = list(Z)
        for i, k in enumerate(slots):
            F[k] = (Z[k][0], R[i], H[:, i])
        check(C, F)
        assert height(F) == val
        G = [tuple((v + 1) % 4 - 1 for v in t) for t in F]
        entries.append([x, y, z, val, int(height(G) == 1)])
        if height(G) == 1:
            worst = G
        if val == 2:
            best = F
    assert min(t[3] for t in entries) == 2 and sum(t[4] for t in entries) == 1
    assert factors(best) == factors(worst)
    gap = evaluation(worst) - evaluation(E)
    assert gap.any() and not (gap % 4).any()
    n, _cells, _, rows = equations(worst)
    _, reason = eliminate(n, rows)
    assert reason is None
    return {
        "intact": intact,
        "W": form(W),
        "B": form(B.T),
        "local": entries,
        "modular": compress(worst),
        "lift": compress(best),
        "defect": [[*map(int, p), int(gap[p])] for p in zip(*np.nonzero(gap))],
    }
