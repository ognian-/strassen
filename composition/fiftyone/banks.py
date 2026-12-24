"""Minimize the price of an eleven-row bank after two erasures."""

from itertools import combinations
from math import gcd

from ..fortyfive.variations import run as source


def audit(ids, cost, systems):
    from .common import past

    z = past(49, "banks")
    assert ids == z["ids"]
    proof = z["proof"][:]
    n = len(ids)

    # Require each direction to hit at least three purchased rows.
    prices = [cost[i] for i in ids]

    def select(masks):
        import numpy as np
        from scipy.optimize import Bounds, LinearConstraint, milp

        A = np.array(
            [[m >> i & 1 for i in range(n)] for m in sorted(masks)] + [[1] * n]
        )
        result = milp(
            prices,
            bounds=Bounds(0, 1),
            integrality=1,
            constraints=LinearConstraint(
                A, [3] * len(masks) + [11], [np.inf] * len(masks) + [11]
            ),
            options={"mip_rel_gap": 0},
        )
        assert result.success
        L = [i for i, v in enumerate(result.x) if v > 0.5]
        assert (
            len(L) == 11
            and all((sum(1 << j for j in L) & m).bit_count() >= 3 for m in masks)
            and round(result.mip_dual_bound) == sum(prices[j] for j in L)
        )
        return L

    def normal(A):
        B = {}
        for v in A:
            while any(v):
                j = next(i for i, t in enumerate(v) if t)
                if j not in B:
                    B[j] = v
                    break
                v = [a * B[j][j] - v[j] * b for a, b in zip(v, B[j])]
                if any(v):
                    d = gcd(*v)
                    v = [a // d for a in v]
        if len(B) == 8:
            return
        z = [0] * 8
        z[next(i for i in range(8) if i not in B)] = 1
        for i, v in sorted(B.items(), reverse=True):
            c = -sum(a * b for a, b in zip(z, v))
            z = [a * v[i] for a in z]
            z[i] = c
            d = gcd(*z)
            z = [a // d for a in z]
        return z

    rows = []
    masks = {x[2] for x in proof}
    for _ in range(500):
        L = select(masks)
        prev = len(masks)
        for j, T in enumerate(systems):
            for q in combinations(L, len(L) - 2):
                v = normal([T[ids[i]] for i in q])
                if v:
                    m = sum(
                        1 << i
                        for i, k in enumerate(ids)
                        if sum(a * b for a, b in zip(T[k], v))
                    )
                    assert m not in {r[2] for r in proof[:prev]}
                    if m not in masks:
                        proof.append([j, v, m])
                        masks.add(m)
        rows.append([len(L), L, len(masks)])
        if len(masks) == prev:
            for j, v, m in proof:
                assert any(v) and m == sum(
                    1 << k
                    for k, i in enumerate(ids)
                    if sum(x * y for x, y in zip(systems[j][i], v, strict=True))
                )
            return {
                "widths": rows,
                "extra": proof[len(z["proof"]) :],
                "chosen": L,
                "prices": prices,
                "price": sum(prices[i] for i in L),
                "proof": proof,
            }
    raise AssertionError(rows[-1])


def run(times, inputs):
    return source(times, inputs, level=-1, systems_audit=audit)
