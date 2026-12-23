"""Verify the variation bank without a numerical optimizer and attain the centre bound."""

import json
from collections import Counter
from itertools import combinations

import sympy as sp

from ..fortyfive.variations import run as source
from .common import old


def centres(h, d):
    # d prescribed tight joint values on (t,2t) and h parallel copies.
    D = sp.diag(*[i for i in range(1, d + 2) for j in range(h)])
    K = sp.Matrix.vstack(*([sp.eye(h)] * (d + 1)))
    I = sp.eye(D.rows)
    V = sp.Matrix.hstack(*[(D + i * I).inv() * K for i in range(d)])
    M = V.row_join(K)
    U = M.inv()[: d * h, :]
    assert U * K == sp.zeros(d * h, h) and U * V == sp.eye(d * h)
    X = U * D * V
    ranks = []
    for i in range(d):
        Z = X + i * sp.eye(d * h)
        ranks.append(d * h - Z.col_join(2 * Z).rank())
    assert ranks == [h] * d
    return [h, d, D.rows, str(M.det()), ranks]


def run(times, inputs):
    z = old("banks")
    b = json.loads((inputs / "banks.json").read_text())
    d = json.loads((inputs / "directions.json").read_text())

    def audit(ids, cost, systems):
        assert ids == z["ids"]
        C = []
        for j, v, m in z["proof"] + b["extra"]:
            assert any(v) and m == sum(
                1 << l
                for l, i in enumerate(ids)
                if sum(x * y for x, y in zip(systems[j][i], v))
            )
            C.append(m)
        R = set(d["ids"])
        assert all(any(C[j] & m == C[j] for j in R) for m in C[: len(z["proof"])])
        # Every set of four cuts misses a ten-row witness.
        V = []
        for _, w, bad in d["history"]:
            assert w.bit_count() <= 10
            assert bad == sum(
                1 << i for i, j in enumerate(d["ids"]) if (C[j] & w).bit_count() < 3
            )
            V.append(bad)
        tested = 0
        for H in combinations(range(len(R)), 4):
            q = sum(1 << i for i in H)
            assert any(not q & v for v in V)
            tested += 1
        A = [C[i] for i in d["core"]]
        hist = Counter(
            tuple(j for j, m in enumerate(A) if m >> i & 1) for i in range(len(ids))
        )
        assert set(hist) == {(), (2,), (4,), (0, 1), (0, 3), (1, 3)}
        L = [ids[i] for i in b["chosen"]]
        assert len(set(L)) == len(L) == 11
        det = []
        for T in systems:
            for G in combinations(L, 9):
                M = sp.Matrix([T[i] for i in G])
                _, indices = M.T.rref()
                assert len(indices) == 8
                det.append(next(i for i in range(9) if i not in indices))
        return {
            "tested": tested,
            "hist": sorted(hist.items()),
            "chosen": L,
            "deleted": len(det),
            "omitted": det,
        }

    return {
        "bank": source(times, inputs, level=-1, systems_audit=audit),
        "centres": [centres(h, d) for h in (1, 2, 3) for d in range(1, 6)],
    }
